# Formato de uma página EDS xwalk no JCR

Medido no pacote da `index` do insper-eds (`pagina_eds.zip`, 16/11/2026) e nos nós lidos
no author de dev. É o formato que o conversor gera. Sempre conferir contra um pacote novo
exportado do dev antes do primeiro ticket: o formato vem do author, não deste arquivo.

## Árvore

```text
<pagina> (cq:Page)
  jcr:content (cq:PageContent)
      cq:template="/libs/core/franklin/templates/page"
      sling:resourceType="core/franklin/components/page/v1/page"
      jcr:title, jcr:description, keywords...      ← model page-metadata (models/_page.json)
    root          core/franklin/components/root/v1/root
      section     core/franklin/components/section/v1/section   (model="section")
        <conteúdo padrão>                                         (texto, título, imagem, botão)
        <bloco>   core/franklin/components/block/v1/block
          <item>  core/franklin/components/block/v1/block/item
```

- **Seção**: `section`, `section_0`, `section_<n>`… com `model="section"`,
  `modelFields="[name@text,style@multiselect]"` e, quando houver, `name` e `style`
  (classes da seção).
- **Conteúdo padrão** (sem bloco):
  - `core/franklin/components/text/v1/text` com `text` (HTML escapado no XML);
  - `core/franklin/components/title/v1/title` com `title` e `titleType` (`h1`…`h6`);
  - imagem e botão: conferir no pacote do dev antes de usar.
- **Bloco**:
  - `name` = `template.name` da definição (vira a classe do bloco: `"Topics"` → `topics`);
  - `model` = id do model, quando o bloco tem;
  - `filter` = id do filtro, quando o bloco tem itens;
  - `modelFields` = lista `campo@tipo` do model **atual**, na ordem dele (ex.:
    `[title@text,alternativeTitleColor@boolean,style@select,...]`). O author gera uma
    célula por entrada dessa lista, então ela tem de bater com o `component-models.json`
    da `main`;
  - `aueComponentId` = id da definição (os nós inseridos pela UE têm; gravar igual);
  - um atributo por campo preenchido. Campo vazio não vira atributo.
- **Item**: mesmo esquema (`name="Item"` ou o `template.name` do item, `model`,
  `modelFields`, `aueComponentId`, campos).
- **Tipos no XML**: boolean `{Boolean}true`; richtext e text como string (HTML escapado);
  `aem-content` como caminho `/content/insper-eds/...` (o author acrescenta `.html` ao
  renderizar); `select` como o `value` da opção; `multi` como `[a,b]`.

## Nomes de nó

Únicos entre irmãos e estáveis entre execuções: derivar do nó de origem (`topics_13` →
`topics_13`), não de contadores globais nem de aleatórios. Nome estável é o que torna a
reconversão comparável por diff.

## O que o formato não diz

O pacote só mostra o que foi gravado. Valores padrão do model (`value`) **não** são
gravados pelo author, e o bloco aplica o padrão no código: o conversor grava só os valores
que diferem do padrão do bloco, ou todos os que vieram do portal. Decidir no mapa e manter
a decisão igual para o template inteiro.
