"""Inventário de uma árvore de páginas do portal (pacote de conteúdo do AEM).

Uso:
  uv run --no-project python -I -X utf8 inventario.py <pacote.zip | jcr_root/content/insper-portal/...>
      [--sob /content/insper-portal/pt/...] [--template NOME]
      [--blocks DIR --map mapa-componentes.json [--inventario inventario-componentes.md]]
      [--relatorio arquivo.md]

O zip é lido direto, sem extrair (páginas de curso passam de 260 caracteres de caminho no
Windows); --sob restringe a árvore lida do zip.

Lê todos os .content.xml de páginas (cq:Page) abaixo da pasta e imprime:
  1. páginas por template;
  2. para o template escolhido (ou o mais comum): componentes, quantas páginas usam cada um
     e quantas instâncias há;
  3. para cada componente e propriedade: em quantas instâncias aparece e quantos valores
     distintos tem. 1 valor distinto = constante no template (candidato a fixo no bloco).
  4. com --blocks <insper-eds/blocks>: componentes sem pasta de bloco correspondente pelo
     mapa passado em --map (json resourceType -> bloco), para achar o que falta portar;
     com --inventario, só contam os blocos com ✅ em docs/migracao/inventario-componentes.md
     (--aprovados dá a lista à mão).
  5. com --relatorio <arquivo.md>: o relatório de páginas não portadas e o motivo de cada uma.

Não imprime valores, só contagens, para não levar dado pessoal do backup para a saída.
"""
import argparse
import collections
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

NS = {
    'http://www.jcp.org/jcr/1.0': 'jcr:',
    'http://sling.apache.org/jcr/sling/1.0': 'sling:',
    'http://www.day.com/jcr/cq/1.0': 'cq:',
    'http://www.adobe.com/jcr/granite/1.0': 'granite:',
    'http://www.jcp.org/jcr/nt/1.0': 'nt:',
    'http://www.jcp.org/jcr/mix/1.0': 'mix:',
}
# Metadados de sistema e de pessoas: fora do inventário.
SKIP_PREFIXES = ('jcr:created', 'jcr:lastModified', 'cq:lastModified', 'cq:lastReplicat',
                 'cq:lastRolledout', 'jcr:uuid', 'jcr:mixinTypes', 'jcr:primaryType',
                 'jcr:isCheckedOut', 'cq:isDelivered')
COMPONENT_PREFIX = 'insper-portal/components/'
# Componentes de fora do portal que aparecem nas páginas (imagem do Core, responsivegrid):
# entram no inventário com o resourceType inteiro, para terem casa no mapa.
FOREIGN_PREFIXES = ('core/wcm/components/', 'wcm/foundation/components/')


def is_component(rt):
    return rt.startswith((COMPONENT_PREFIX,) + FOREIGN_PREFIXES)


def name(key):
    for uri, prefix in NS.items():
        key = key.replace('{%s}' % uri, prefix)
    return key


def attrs(el):
    return {name(k): v for k, v in el.attrib.items() if not name(k).startswith(SKIP_PREFIXES)}


def pages(root_dir, under=None):
    if zipfile.is_zipfile(root_dir):
        yield from zip_pages(root_dir, under)
        return
    if os.name == 'nt':
        # Páginas de curso passam de 260 caracteres de caminho no Windows, e o os.walk
        # pula essas pastas em silêncio sem o prefixo de caminho longo.
        root_dir = '\\\\?\\' + os.path.abspath(root_dir)
    for dirpath, _, files in os.walk(root_dir):
        if '.content.xml' not in files:
            continue
        path = os.path.join(dirpath, '.content.xml')
        try:
            tree = ET.parse(path).getroot()
        except ET.ParseError as err:
            print(f'! XML inválido: {path}: {err}', file=sys.stderr)
            continue
        if attrs(tree).get('jcr:primaryType') == 'cq:Page' or tree.get('{http://www.jcp.org/jcr/1.0}primaryType') == 'cq:Page':
            content = next((c for c in tree if name(c.tag) == 'jcr:content'), None)
            if content is not None:
                yield os.path.relpath(dirpath, root_dir), content


def zip_pages(source, under):
    base = (under or '/content').rstrip('/')
    with zipfile.ZipFile(source) as z:
        for n in sorted(z.namelist()):
            if not (n.startswith('jcr_root/') and n.endswith('/.content.xml')):
                continue
            jcr = '/' + n[len('jcr_root/'):-len('/.content.xml')]
            if jcr != base and not jcr.startswith(base + '/'):
                continue
            try:
                tree = ET.fromstring(z.read(n))
            except ET.ParseError as err:
                print(f'! XML inválido: {n}: {err}', file=sys.stderr)
                continue
            if tree.get('{http://www.jcp.org/jcr/1.0}primaryType') != 'cq:Page':
                continue
            content = next((c for c in tree if name(c.tag) == 'jcr:content'), None)
            if content is not None:
                yield os.path.relpath(jcr, base).replace('\\', '/'), content


def approved_from_inventory(path):
    """Blocos com ✅ na coluna Status das tabelas de blocos do inventário."""
    done = set()
    for line in open(path, encoding='utf-8'):
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) < 3 or not cells[0].isdigit():
            continue
        block = re.search(r'`([^`]+)`', cells[1])
        if block and cells[-1].startswith('✅'):
            done.add(block.group(1))
    return done


def components(el, owner=None):
    """Percorre a árvore; cada nó com resourceType do portal é uma instância. Nós sem
    resourceType abaixo dela (multifields: items/item0) entram como props aninhadas."""
    a = attrs(el)
    rt = a.pop('sling:resourceType', '')
    if is_component(rt) or (owner is None and rt):
        kind = rt.replace(COMPONENT_PREFIX, '')
        props = collections.defaultdict(list)
        collect(el, props, '')
        yield kind, props
        for child in el:
            yield from components(child, kind)
    else:
        for child in el:
            yield from components(child, owner)


def collect(el, props, prefix):
    for k, v in attrs(el).items():
        if k == 'sling:resourceType':
            continue
        props[prefix + k].append(v)
    for child in el:
        if is_component(child.attrib.get('{http://sling.apache.org/jcr/sling/1.0}resourceType', '')):
            continue
        tag = name(child.tag)
        # item0, item1... colapsam em item*
        key = 'item*' if tag.startswith('item') and tag[4:].isdigit() else tag
        collect(child, props, f'{prefix}{key}/')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('root', help='pacote .zip ou pasta jcr_root/... extraída')
    ap.add_argument('--sob', help='no zip, só a árvore abaixo deste caminho JCR')
    ap.add_argument('--template')
    ap.add_argument('--blocks', help='pasta blocks/ do insper-eds')
    ap.add_argument('--map', help='json {resourceType: bloco} para checar --blocks')
    ap.add_argument('--inventario', help='docs/migracao/inventario-componentes.md: só contam '
                    'os blocos com ✅')
    ap.add_argument('--aprovados', help='blocos aprovados, separados por vírgula (no lugar de '
                    '--inventario); sem os dois, basta a pasta existir')
    ap.add_argument('--relatorio', help='grava o relatório de páginas não portadas (.md)')
    args = ap.parse_args()

    by_template = collections.defaultdict(list)
    for rel, content in pages(args.root, args.sob):
        tpl = attrs(content).get('cq:template', '?').rsplit('/', 1)[-1]
        by_template[tpl].append((rel, content))

    print('# Páginas por template')
    for tpl, items in sorted(by_template.items(), key=lambda kv: -len(kv[1])):
        print(f'{len(items):5}  {tpl}')

    # '?' = sem cq:template: nó ancestral que o pacote carrega fora do filtro, não é página do porte.
    tpl = args.template or max((t for t in by_template if t != '?'), key=lambda t: len(by_template[t]))
    chosen = by_template.get(tpl, [])
    print(f'\n# Template {tpl}: {len(chosen)} páginas')

    usage = collections.Counter()
    pages_with = collections.Counter()
    values = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    for _, content in chosen:
        seen = set()
        for kind, props in components(content):
            usage[kind] += 1
            seen.add(kind)
            for k, vs in props.items():
                for v in vs:
                    values[kind][k][v] += 1
        for kind in seen:
            pages_with[kind] += 1

    print('\n# Componentes (páginas com / instâncias)')
    for kind, n in usage.most_common():
        print(f'{pages_with[kind]:5} {n:6}  {kind}')

    print('\n# Propriedades (instâncias com a prop / valores distintos)')
    for kind, _ in usage.most_common():
        print(f'\n## {kind}')
        for k, counter in sorted(values[kind].items()):
            total = sum(counter.values())
            flag = '  constante' if len(counter) == 1 else ''
            print(f'{total:6} {len(counter):5}  {k}{flag}')

    if args.blocks and args.map:
        mapping = json.load(open(args.map, encoding='utf-8'))
        existing = set(os.listdir(args.blocks))
        if args.inventario:
            approved = approved_from_inventory(args.inventario)
        elif args.aprovados:
            approved = set(args.aprovados.split(','))
        else:
            approved = None
        print('\n# Cobertura de blocos')
        for kind in usage:
            status = coverage(kind, mapping, existing, approved)
            print(f'{status:24} {kind}')
        if args.relatorio:
            write_report(args, by_template, tpl, mapping, existing, approved)
            print(f'\nRelatório: {args.relatorio}')


STRUCTURE = ('', 'section', 'default-content', 'drop')


def coverage(kind, mapping, existing, approved):
    block = mapping.get(kind)
    if block is None:
        return 'SEM MAPA'
    if block in STRUCTURE:
        return f'estrutura ({block or "-"})'
    if block not in existing:
        return f'FALTA blocks/{block}'
    if approved is not None and block not in approved:
        return f'FALTA aprovar {block}'
    return 'ok'


def write_report(args, by_template, tpl, mapping, existing, approved):
    """Relatório anterior à conversão: cada página da árvore, com o motivo de não poder ser
    portada ainda. O conversor reescreve o mesmo arquivo depois de converter e verificar."""
    rows = []
    ready = 0
    for page_tpl, items in sorted(by_template.items()):
        for rel, content in sorted(items):
            path = rel.replace('\\', '/')
            if path == '.':
                path = (args.sob or os.path.basename(os.path.abspath(args.root))) + ' (raiz)'
            if page_tpl == '?':
                rows.append((path, '—', 'fora-do-escopo', 'sem `cq:template`: nó ancestral, fora do filtro do pacote',
                             'nada; se for página real, incluí-la no filtro do pacote'))
                continue
            if page_tpl != tpl:
                rows.append((path, page_tpl, 'template-nao-portado',
                             f'template {page_tpl} fora deste porte', f'portar o template {page_tpl}'))
                continue
            missing = sorted({
                f'{kind} → {mapping.get(kind) or "?"}'
                for kind, _ in components(content)
                if not coverage(kind, mapping, existing, approved).startswith(('ok', 'estrutura'))
            })
            if missing:
                rows.append((path, page_tpl, 'bloco-nao-portado', '; '.join(missing),
                             'portar os blocos com a insper-aem-to-eds'))
            else:
                ready += 1
    total = sum(len(v) for v in by_template.values())
    by_reason = collections.Counter(r[2] for r in rows)
    missing_blocks = collections.Counter(
        part for r in rows if r[2] == 'bloco-nao-portado' for part in r[3].split('; '))
    with open(args.relatorio, 'w', encoding='utf-8') as out:
        out.write(f'# Relatório do porte de páginas: {tpl}\n\n')
        origin = os.path.basename(os.path.abspath(args.root)) + (f' {args.sob}' if args.sob else '')
        out.write(f'Origem: `{origin}`. Etapa: '
                  'antes da conversão (inventário).\n\n')
        out.write('| Situação | Páginas |\n|---|---|\n')
        out.write(f'| Pronta para converter | {ready} |\n')
        for reason, n in by_reason.most_common():
            out.write(f'| Não portada: `{reason}` | {n} |\n')
        out.write(f'| **Total** | **{total}** |\n\n')
        if missing_blocks:
            out.write('## Blocos que destravam mais páginas\n\n| Componente → bloco | Páginas |\n|---|---|\n')
            for block, n in missing_blocks.most_common():
                out.write(f'| {block} | {n} |\n')
            out.write('\n')
        out.write('## Páginas não portadas\n\n| Página | Template | Motivo | Detalhe | O que destrava |\n|---|---|---|---|---|\n')
        for row in rows:
            out.write('| `' + row[0] + '` | ' + ' | '.join(row[1:]) + ' |\n')


if __name__ == '__main__':
    main()
