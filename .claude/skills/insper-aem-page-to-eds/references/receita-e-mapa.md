# Receita e mapa de um template

`.scratch/paginas-<template>/mapa.md` (versionado no insper-eds: **só contagens, caminhos
de estrutura e nomes de campo, nunca valores de conteúdo pessoal**). Ele é a fonte de
verdade dos testes do conversor, como a `referencia.md` é dos blocos. Seções: receita,
mapa de propriedades, Fluxo e metadados ([fluxo-da-pagina.md](fluxo-da-pagina.md)) e
pré-requisitos de ambiente.

## Receita: a árvore do portal vira seções

A página do portal é uma árvore de containers (`responsivegrid`, `structure/container`,
`containergrid/*`, `anchorNavigation`, abas). A página EDS é **plana**: uma lista de
seções, cada uma com conteúdo padrão e blocos. A receita diz, para o template, como
achatar:

| Origem no portal | Destino EDS (decidir na entrevista) |
|---|---|
| `containergrid/wrapper` + `container` | uma seção; colunas viram o bloco `columns` quando houver mais de uma |
| `structure/container` | quebra de seção, ou nada se só agrupa |
| `spacer` (alturas por breakpoint) | estilo da seção (`style`) com o espaçamento, nunca um bloco por espaçador |
| `anchorNavigation` + `linkList` | bloco `anchor-nav` com os itens; os `id` dos textos viram `name` da seção alvo |
| `genericTabV2/genericTabItem` | uma seção por aba, ou o bloco `tabs` |
| `text-v2` | conteúdo padrão `text` (o pipeline do EDS remove `style` inline: títulos com fonte inline viram `title` com `titleType`) |
| componente com bloco portado | o bloco, com o mapa de propriedades abaixo |
| `structure/page` | propriedades da página, pela tabela do [fluxo-da-pagina.md](fluxo-da-pagina.md) |
| `wcm/foundation/components/responsivegrid` | estrutura, como o `structure/container`: é a raiz e a coluna de toda página, e os filhos seguem a receita |
| imagem do Core (`core/wcm/components/image/v2/image`) | imagem no conteúdo padrão, com o `fileReference` reescrito pela regra de DAM |

A receita fecha quando cada nó do inventário tem destino, e a página piloto convertida
mantém a ordem visual da página de PROD.

## Mapa de propriedades

Uma tabela por componente, com uma linha por propriedade do inventário:

| Propriedade (portal) | Instâncias / distintos | Campo EDS | Casa | Observação |
|---|---|---|---|---|
| `topics/automaticIndex` | 419 / 2 | `automaticIndex` | Campo | |
| `topics/style` | 419 / 1 | `style` | Fixo no bloco | `full` = padrão do bloco |
| `topics/topics/item*/title` | 2197 / 1323 | item `title` | Campo | um item por `item<n>` do multifield |
| `topics/textIsRich` | 215 / 22 | — | Descartada | metadado do diálogo, sem efeito visual |

(Números do template `educacao-executiva`, backup de 09/11/2026. Em props de multifield,
`item*` soma todos os itens de todas as instâncias.)

Casas:

- **Campo**: o `component-models.json` da `main` tem o campo. Conferir o tipo
  (`boolean`, `select` com as mesmas opções, `richtext`). Conversão de valor (opção com
  outro nome, caminho, HTML) fica escrita na Observação.
- **Fixo no bloco**: 1 valor distinto no template e igual ao que o bloco renderiza sem
  nada preenchido. Confirmar o "igual" no código do bloco, não pelo nome.
- **Falta campo**: mais de 1 valor distinto, ou 1 valor diferente do que o bloco
  renderiza, e nenhum campo. Bloqueia o template até a Fase 2 do bloco
  (`insper-aem-to-eds`), ou até o dev decidir fixar o valor no bloco quando ele for
  constante.
- **Descartada**: propriedade sem efeito no render do original (ex.: `textIsRich`,
  `jcr:title` de container, `pwa*`). Dizer por quê.

## Pré-requisitos de ambiente

Listar no mapa, com contagem, o que a página referencia fora dela e precisa existir no
author do EDS antes da instalação:

- **DAM**: `fileReference`, `mediaRef`, `image`… em `/content/dam/insper-portal/...`.
  Enquanto as páginas forem instaladas num author que não é o do portal (decisão 6), os
  assets precisam ser migrados, e o caminho reescrito se mudar.
- **Content Fragments**: `fragmentPath`, `fragmentPathTeacher`, `themeReference`… O
  bloco que lê CF precisa do fragmento no author do EDS (ou de um endpoint que alcance o
  do portal).
- **Links internos** `/content/insper-portal/pt/...` → `/content/insper-eds/pt/...`
  quando a página de destino também for portada; senão, URL pública de PROD. A regra vai
  no mapa.
- **Tags** (`cq:tags`) usadas por blocos de listagem (`carousel-ee`): o namespace tem de
  existir no author do EDS.
