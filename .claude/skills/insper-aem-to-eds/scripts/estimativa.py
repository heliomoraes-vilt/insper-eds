"""Recalcula a estimativa viva do porte a partir das tabelas do próprio documento.

Uso:
  uv run --no-project python -I -X utf8 .claude/skills/insper-aem-to-eds/scripts/estimativa.py docs/migracao/estimativa.md [--check]

Lê as tabelas com colunas `Dev (d)` e `QA (d)` das seções `## Por bloco` e
`## Fora dos blocos` e reescreve:
  1. a linha `**Subtotal**` de cada tabela (soma das faixas e do realizado);
  2. o trecho entre `<!-- totais:inicio -->` e `<!-- totais:fim -->`: a tabela por frente,
     os meses com 1 dev + 1 QA, a data de aprovação e o primeiro marco, definido no
     comentário `<!-- marco: Nome :: termo | termo | ... -->` (um termo é o nome de uma
     seção de `## Fora dos blocos` ou o rótulo de uma linha: o bloco, sem crases, ou o
     começo do texto do item).

Faixa: `a–b`, `a` ou `—`. Realizado (coluna `Real`): `dev / QA`, com `—` no que não foi
medido. Com --check, só diz se o documento está desatualizado (saída 1) e não grava.
"""
import re
import sys

NUM = re.compile(r'\d+(?:,\d+)?')
DAYS_PER_MONTH = 21
QA_TAIL_WEEKS = 1
CLIENT_QA_WEEKS = (2.5, 5)
WEEKS_PER_MONTH = 21 / 5


def num(s):
    return float(s.replace(',', '.'))


def rng(cell):
    found = NUM.findall(cell)
    if not found:
        return (0.0, 0.0)
    if len(found) == 1:
        return (num(found[0]),) * 2
    return (num(found[0]), num(found[1]))


def real(cell):
    if '/' not in cell:
        return (0.0, 0.0)
    out = []
    for side in cell.split('/', 1):
        found = NUM.findall(side)
        out.append(num(found[0]) if found else 0.0)
    return tuple(out)


def f(x):
    s = f'{round(x * 4) / 4:.2f}'.rstrip('0').rstrip('.')
    return s.replace('.', ',')


def m(x):
    return f'{x:.1f}'.replace('.', ',')


def r(p):
    return f(p[0]) if abs(p[0] - p[1]) < 1e-9 else f'{f(p[0])}–{f(p[1])}'


def cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]


def join(cs):
    return '| ' + ' | '.join(cs) + ' |'


def label(cs, i):
    return re.sub(r'[`*]', '', cs[i]).strip()


def main(path, check):
    lines = open(path, encoding='utf-8').read().split('\n')
    h2 = h3 = ''
    groups = {}          # frente -> [dev_min, dev_max, qa_min, qa_max, real_dev, real_qa]
    order = []
    rows_by_label = {}   # rótulo -> (dev, qa)
    sections = {}        # seção de "Fora dos blocos" -> (dev, qa)
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith('## '):
            h2, h3 = line[3:].strip(), ''
        elif line.startswith('### '):
            h3 = line[4:].strip()
        if line.startswith('|') and 'Dev (d)' in line and 'QA (d)' in line and h2 in ('Por bloco', 'Fora dos blocos'):
            head = cells(line)
            di, qi = head.index('Dev (d)'), head.index('QA (d)')
            ri = next((k for k, h in enumerate(head) if h.startswith('Real')), None)
            li = next(k for k, h in enumerate(head) if h not in ('#', ''))
            front = 'Blocos' if h2 == 'Por bloco' else h3
            if front not in groups:
                groups[front] = [0.0] * 6
                order.append(front)
            j = i + 2
            acc = [0.0] * 6
            sub = None
            while j < len(lines) and lines[j].startswith('|'):
                cs = cells(lines[j])
                if '**Subtotal**' in lines[j]:
                    sub = j
                else:
                    d, q = rng(cs[di]), rng(cs[qi])
                    rd = real(cs[ri]) if ri is not None else (0.0, 0.0)
                    for k, v in enumerate((*d, *q, *rd)):
                        acc[k] += v
                    rows_by_label[label(cs, li)] = (d, q)
                j += 1
            if sub is not None:
                cs = cells(lines[sub])
                cs[di] = f'**{r(acc[0:2])}**'
                cs[qi] = f'**{r(acc[2:4])}**'
                if ri is not None:
                    cs[ri] = f'**{f(acc[4])} / {f(acc[5])}**'
                lines[sub] = join(cs)
            for k in range(6):
                groups[front][k] += acc[k]
            if h2 == 'Fora dos blocos':
                sections[h3] = ((acc[0], acc[1]), (acc[2], acc[3]))
            i = j
            continue
        i += 1

    tot = [sum(groups[g][k] for g in order) for k in range(6)]
    out = ['| Frente | Dev (d) | QA (d) | Realizado (dev / QA) |', '| --- | --- | --- | --- |']
    for g in order:
        v = groups[g]
        out.append(f'| {g} | {r(v[0:2])} | {r(v[2:4])} | {f(v[4])} / {f(v[5])} |')
    out.append(f'| **Restante** | **{r(tot[0:2])}** | **{r(tot[2:4])}** | **{f(tot[4])} / {f(tot[5])}** |')
    mid = (tot[0] + tot[1]) / 2
    qa_pct = [tot[2] / tot[0] * 100 if tot[0] else 0, tot[3] / tot[1] * 100 if tot[1] else 0]
    out.append('')
    out.append(f'- **Dev restante:** {r(tot[0:2])} dias úteis, ou {m(tot[0] / DAYS_PER_MONTH)}–'
               f'{m(tot[1] / DAYS_PER_MONTH)} meses com 1 dev; centro em {f(mid)} dias, ~{m(mid / DAYS_PER_MONTH)} meses.')
    out.append(f'- **QA restante:** {r(tot[2:4])} dias, {m(min(qa_pct))}–{m(max(qa_pct))}% da carga do dev, '
               f'em esteira: só pesa no fim, +{QA_TAIL_WEEKS} semana.')
    lo = tot[0] / DAYS_PER_MONTH + (QA_TAIL_WEEKS + CLIENT_QA_WEEKS[0]) / WEEKS_PER_MONTH
    hi = tot[1] / DAYS_PER_MONTH + (QA_TAIL_WEEKS + CLIENT_QA_WEEKS[1]) / WEEKS_PER_MONTH
    out.append(f'- **Até a aprovação**, com {m(CLIENT_QA_WEEKS[0])}–{m(CLIENT_QA_WEEKS[1])} semanas de QA do '
               f'cliente depois da última entrega: {m(lo)}–{m(hi)} meses.')

    text = '\n'.join(lines)
    mk = re.search(r'<!-- marco: (.+?) :: (.+?) -->', text)
    if mk:
        name, terms = mk.group(1).strip(), [t.strip() for t in mk.group(2).split('|')]
        d, missing = [0.0, 0.0], []
        for t in terms:
            hit = sections.get(t)
            if hit is None:
                hit = next((v for k, v in rows_by_label.items() if k.lower() == t.lower()), None)
            if hit is None:
                hit = next((v for k, v in rows_by_label.items() if k.lower().startswith(t.lower())), None)
            if hit is None:
                missing.append(t)
                continue
            d[0] += hit[0][0]
            d[1] += hit[0][1]
        note = f' Termos sem linha: {", ".join(missing)}.' if missing else ''
        out.append(f'- **{name}:** {r(d)} dias de dev, {m(d[0] / DAYS_PER_MONTH)}–{m(d[1] / DAYS_PER_MONTH)} meses.{note}')

    new, hits = re.subn(r'(<!-- totais:inicio -->\n).*?(<!-- totais:fim -->)',
                        lambda x: x.group(1) + '\n'.join(out) + '\n' + x.group(2), text, flags=re.S)
    if hits != 1:
        sys.exit('o documento precisa de um par <!-- totais:inicio --> e <!-- totais:fim -->, cada um na sua linha')
    old = open(path, encoding='utf-8').read()
    if check:
        print('desatualizado' if new != old else 'em dia')
        sys.exit(1 if new != old else 0)
    open(path, 'w', encoding='utf-8', newline='\n').write(new)
    print('\n'.join(out))


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--check']
    main(args[0], '--check' in sys.argv)
