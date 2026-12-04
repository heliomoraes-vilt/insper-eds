# O conversor (`tools/page-port/` no insper-eds)

Código Node sem dependências novas, testado com `node:test`, como as regras puras dos
blocos (`docs/porte-aem-eds.md`).

## Módulos

```text
tools/page-port/
  read-package.mjs     # lê jcr_root/.../.content.xml -> árvore de nós {name, props, children}
  recipes/<template>.mjs   # receita: árvore do portal -> [{section, content: [...] }]
  blocks/<bloco>.mjs   # um mapper por bloco: instância do portal -> nó EDS (props + itens)
  models.mjs           # lê component-models.json / component-definition.json da main:
                       #   name, model, filter, modelFields de cada bloco
  write-package.mjs    # árvore EDS -> .content.xml + META-INF (filter, properties)
  report.mjs           # resultados por página (conversão + verificação) -> relatorio.md
                       #   (motivos e formato em references/relatorio.md da skill)
  cli.mjs              # node tools/page-port/cli.mjs <jcr_root> --template T --out <zip>
  *.test.mjs
```

- **O mapper de bloco é puro**: recebe as props do portal e devolve as props EDS. Cada
  linha `Campo` do mapa vira uma asserção; cada `Falta campo` tira a página do pacote e a
  registra no relatório como `falta-campo` (`bloco.propriedade`), em vez de descartar o
  valor. Uma exceção numa página vira `erro-conversao` dela, e as outras seguem.
- **`modelFields`, `name`, `model`, `filter` saem de `models.mjs`**, lidos do
  `component-models.json` e do `component-definition.json` do próprio repo, nunca
  escritos à mão: quando o model do bloco muda, a reconversão acompanha.
- **XML**: escapar `& < > "`; gravar boolean como `{Boolean}true`; UTF-8 sem BOM.

## Testes

- **Fixtures**: 1 ou 2 páginas do template copiadas do backup para
  `tools/page-port/fixtures/`, **sanitizadas**: sem `jcr:*By`, `cq:lastReplicatedBy` e
  datas, sem nomes de pessoas nem caminhos de CF de docentes (trocar por
  `/content/dam/.../docente-exemplo`), texto de corpo trocado por exemplo quando trouxer
  dado pessoal. Títulos públicos de curso podem ficar.
- **Seam principal**: `convert(fixture) → árvore EDS`, comparada com a esperada escrita
  a partir do mapa (seções na ordem, blocos com `name`/`model`/`modelFields`, valores,
  metadados da página).
- **Catálogo**: cada cenário com seam `conversor` em `testes-portados.md` vira um teste
  aqui, com o ID e a origem num comentário. Os de página instalada e de borda ficam em
  `test/e2e/paginas-<template>.spec.js` ([testes-de-pagina.md](testes-de-pagina.md)).
- **Round trip**: o `.content.xml` gerado é XML válido e reabre com `read-package.mjs`
  na mesma árvore.
- **Contrato com a main**: para cada bloco gerado, `modelFields` é igual ao model atual.

## Pacote

- `META-INF/vault/filter.xml` com **um `<filter root>` por página gerada** (ou pela pasta
  do template), nunca `/content/insper-eds` nem `/content/insper-eds/pt`: no modo padrão
  (`replace`), o Package Manager apaga tudo sob o root que não está no pacote.
- `META-INF/vault/properties.xml` com `name` = `paginas-<template>-<data>` e `group` =
  `insper-eds`.
- Zipar com `jcr_root/` e `META-INF/` na raiz do zip.

## Verificação em lote

Depois da instalação, um script no Chrome, no author de dev (mesma origem), percorre a
lista de páginas geradas: `fetch('<pagina>.html')` deve dar 200, e cada bloco
(`class` do primeiro filho das seções) precisa ter `/blocks/<bloco>/<bloco>.js` com 200.
O resultado de cada página (`ok`, ou o motivo `falha-verificacao` com a causa) volta
para o `report.mjs`, que reescreve o relatório; as falhas viram tickets. O visual é
conferido nas páginas da referência, com o roteiro do `teste-visual.md` da skill irmã.
