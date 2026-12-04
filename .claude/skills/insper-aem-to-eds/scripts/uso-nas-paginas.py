"""Onde e como um componente do portal é usado nas páginas de um pacote de conteúdo do AEM.

Uso:
  uv run --no-project python -I -X utf8 uso-nas-paginas.py <pacote.zip | jcr_root/...> <resourceType>

<resourceType> sem o prefixo `insper-portal/components/` (ex.: carouselinstructors,
genericTabV2/genericTabItem). Lê o zip direto, sem extrair (páginas de curso passam de 260
caracteres de caminho no Windows).

Imprime, para o componente:
  1. páginas e instâncias por template;
  2. onde ele fica na árvore: a cadeia de containers acima dele, com contagem;
  3. componentes dentro dele;
  4. cada propriedade (multifields colapsados em item*): instâncias com a prop, valores
     distintos e, quando todos os valores são identificadores (booleano, número, cor,
     palavra minúscula), os próprios valores. 1 distinto = constante (candidato a fixo);
  5. referências para fora da página: raiz do caminho e o que há lá (modelo do CF quando
     o CF está no pacote, namespace de tag, DAM, página).

Não imprime textos nem caminhos inteiros: o pacote tem dado pessoal (docentes, autores).
"""
import collections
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
SKIP = ('jcr:created', 'jcr:lastModified', 'cq:lastModified', 'cq:lastReplicat',
        'cq:lastRolledout', 'jcr:uuid', 'jcr:mixinTypes', 'jcr:primaryType',
        'jcr:isCheckedOut', 'cq:isDelivered', 'sling:resourceType')
PREFIX = 'insper-portal/components/'
TYPED = re.compile(r'^\{[A-Za-z]+\}')
IDENT = re.compile(r'^(true|false|-?\d+(\.\d+)?|#[0-9a-fA-F]{3,8}|[a-z][a-zA-Z0-9_\-]{0,39})$')
PATH = re.compile(r'^/content/\S+$')
TAG = re.compile(r'^[a-z0-9\-]+:[^\s/]+')


def name(key):
    for uri, prefix in NS.items():
        key = key.replace('{%s}' % uri, prefix)
    return key


def attrs(el):
    return {name(k): TYPED.sub('', v) for k, v in el.attrib.items()}


def short(rt):
    return rt.replace(PREFIX, '').replace('wcm/foundation/components/', '')


def values_of(raw):
    if raw.startswith('[') and raw.endswith(']'):
        return [v.strip() for v in raw[1:-1].split(',') if v.strip()]
    return [raw]


def documents(source):
    """(caminho JCR, bytes) de cada .content.xml do pacote."""
    if zipfile.is_zipfile(source):
        with zipfile.ZipFile(source) as z:
            for n in z.namelist():
                if n.endswith('/.content.xml') and n.startswith('jcr_root/'):
                    yield '/' + n[len('jcr_root/'):-len('/.content.xml')], z.read(n)
        return
    root = os.path.abspath(source)
    base = root[:root.find('jcr_root') + len('jcr_root')] if 'jcr_root' in root else root
    walk_root = '\\\\?\\' + root if os.name == 'nt' else root
    for dirpath, _, files in os.walk(walk_root):
        if '.content.xml' in files:
            real = dirpath.replace('\\\\?\\', '')
            with open(os.path.join(dirpath, '.content.xml'), 'rb') as f:
                yield real[len(base):].replace('\\', '/'), f.read()


def collect(el, props, prefix):
    for k, v in attrs(el).items():
        if not k.startswith(SKIP):
            props[prefix + k].extend(values_of(v))
    for child in el:
        if attrs(child).get('sling:resourceType', '').startswith(PREFIX):
            continue
        tag = name(child.tag)
        key = 'item*' if tag.startswith('item') and tag[4:].isdigit() else tag
        collect(child, props, f'{prefix}{key}/')


def main(source, target):
    docs = {}
    cf_model = {}
    for path, data in documents(source):
        try:
            docs[path] = ET.fromstring(data)
        except ET.ParseError:
            continue
        m = re.search(rb'cq:model="([^"]+)"', data)
        if m:
            cf_model[path] = m.group(1).decode().rsplit('/', 1)[-1]

    pages_by_tpl = collections.Counter()
    inst_by_tpl = collections.Counter()
    chains = collections.Counter()
    children = collections.Counter()
    props = collections.defaultdict(list)
    per_instance = collections.Counter()
    total = 0

    for path, root in docs.items():
        if attrs(root).get('jcr:primaryType') != 'cq:Page':
            continue
        content = next((c for c in root if name(c.tag) == 'jcr:content'), None)
        if content is None:
            continue
        tpl = attrs(content).get('cq:template', '?').rsplit('/', 1)[-1]
        found = 0

        def walk(el, stack):
            nonlocal found, total
            rt = short(attrs(el).get('sling:resourceType', ''))
            here = stack + [rt] if rt else stack
            if rt == target:
                found += 1
                total += 1
                chains[' > '.join(s for s in stack if s and s != 'structure/page')] += 1
                local = collections.defaultdict(list)
                collect(el, local, '')
                for k, vs in local.items():
                    props[k].extend(vs)
                    per_instance[k] += 1
                for d in el.iter():
                    drt = short(attrs(d).get('sling:resourceType', ''))
                    if d is not el and drt:
                        children[drt] += 1
            for child in el:
                walk(child, here)

        walk(content, [])
        if found:
            pages_by_tpl[tpl] += 1
            inst_by_tpl[tpl] += found

    print(f'# {target}: {total} instâncias em {sum(pages_by_tpl.values())} páginas\n')
    if not total:
        print('Nenhuma instância neste pacote.')
        return
    print('## Por template (páginas / instâncias)')
    for tpl, n in pages_by_tpl.most_common():
        print(f'{n:5} {inst_by_tpl[tpl]:6}  {tpl}')
    print('\n## Onde fica (containers acima, a partir da raiz da página)')
    for chain, n in chains.most_common():
        print(f'{n:6}  {chain or "(raiz)"}')
    if children:
        print('\n## Componentes dentro dele')
        for rt, n in children.most_common():
            print(f'{n:6}  {rt}')

    print('\n## Propriedades (instâncias com a prop / valores distintos)')
    refs = collections.Counter()
    for k in sorted(props):
        vs = props[k]
        distinct = collections.Counter(vs)
        note = '  constante' if len(distinct) == 1 else ''
        shown = ''
        if all(IDENT.match(v) for v in distinct) and len(distinct) <= 8:
            shown = '  = ' + ', '.join(f'{v} ({c})' for v, c in distinct.most_common())
        print(f'{per_instance[k]:6} {len(distinct):5}  {k}{note}{shown}')
        for v in vs:
            if PATH.match(v):
                parts = [p for p in v.split('/') if p][:4]
                kind = cf_model.get(v) or ('página' if v.startswith('/content/insper-portal/') else
                                           'asset' if re.search(r'\.\w{2,4}$', v) else 'fora do pacote')
                refs[(k, '/' + '/'.join(parts) + '/…', kind)] += 1
            elif TAG.match(v) and not v.startswith(('http:', 'https:', 'mailto:', 'tel:')):
                refs[(k, 'tag ' + v.split(':')[0] + ':', 'tag')] += 1

    if refs:
        print('\n## Referências para fora da página')
        for (k, root, kind), n in sorted(refs.items()):
            print(f'{n:6}  {k} -> {root}  [{kind}]')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2].replace(PREFIX, ''))
