# Fluxo e metadados do template

O que existe em volta dos blocos de uma página e o conversor ou a página EDS precisa
reproduzir: propriedades da página, a casca escolhida pelo template, SEO, redirects, os
dados que os blocos dela buscam, e as integrações que criam ou indexam páginas desse
template. A fonte é o mapa `docs/migracao/fluxos-e-estruturas.md`. O produto é a seção
**Fluxo e metadados** do `.scratch/paginas-<template>/mapa.md`.

## O que ler no mapa

Procurar o template em cada seção do mapa:

| Seção do mapa | O que tirar para o template | Onde vai |
| --- | --- | --- |
| Árvore e templates | o corpo na ordem visual; o slot do banner (o `structure/container` irmão da coluna, que renderiza no topo); o que vem de fora da página | receita e ordem das seções no `mapa.md`; cenários de conversor |
| Propriedades de página | as props em uso no template (tabela abaixo) | metadados da página EDS |
| Peças globais | o XF de header e o de footer que o template usa (`master`, `headeree`, `header-educacao-executiva`, `footeredex`), o XF de WhatsApp da EE, elementos flutuantes | metadado de variante; a peça em si é da fundação |
| Entrega | canonical (`cq:canonicalUrl`), `noindex` por template (`curso-customizado-ee`), `hreflang`, redirects e vanity que apontam para o template, host `ee` | metadados; páginas `fora-do-escopo` no relatório; `redirects` ou CDN (decisão 11) |
| Dados que o browser busca, O que o servidor calcula | do que os blocos da página dependem: caixa do curso (decisão 8), tema (decisão 9), busca reversa CF → página pelo `fragmentPath` | pré-requisitos do `mapa.md`; decisão em aberto vira pergunta |
| Integrações e processos no author | se a integração cria páginas do template (`/bin/docente` cria `detalhe-de-docente`); se as páginas são indexadas pelo Turing (decisão 10) | entrevista: quem cria as páginas novas depois da carga, e se a indexação já foi verificada |
| O que falta puxar do AEM | XFs, CFs de tema, namespaces de tag, a versão de Stage do template | pré-requisitos; pedir o pacote ao dev |

Uma decisão em aberto na tabela da `docs/migracao/arquitetura.md` que toca o template
bloqueia a spec até o dev decidir ou aceitar a recomendação. As que mais pesam em
páginas: 6 (em que AEM as páginas são instaladas), 8 (páginas de curso), 10 (páginas
indexadas) e 11 (redirects e host).

## Propriedades de página

Ponto de partida para a entrevista. A decisão de cada linha vai para o `mapa.md` e vale
para o template inteiro. O formato de destino está no [formato-eds.md](formato-eds.md).

| Portal (`structure/page`) | Página EDS | A decidir |
| --- | --- | --- |
| `jcr:title`, `pageTitle` | título da página | o portal segue o Core: `pageTitle` no `<title>`, `jcr:title` como reserva |
| `navTitle` | — | só fica se o header, o breadcrumb ou uma listagem ler |
| `jcr:description` | descrição | — |
| `cq:robotsTags` | `robots` | `noindex` do `curso-customizado-ee` vem do template, não da página |
| `cq:canonicalUrl` | canonical | o host de destino (`insper.edu.br` ou `ee.insper.edu.br`) |
| `cq:tags` | tags da página | o namespace tem de existir no author de destino; como chegam ao HTML (`keywords`, metadado próprio) e ao Turing |
| `fragmentPath` | metadado do curso | é o que o módulo de curso em `/scripts/` lê (decisão 8) e o que a busca reversa CF → página indexa. Na subhome de EE aponta para uma pasta, não para um CF |
| `subtitle` | — | só na home; confirmar quem lê |
| `sling:sitemapRoot` | configuração de sitemap | não vira metadado |
| `pwa*` | sai | sem efeito |
| `cq:template` | metadado `template`, variantes de `nav` e `footer` | a variante de casca de cada template |

`hreflang` é código da fundação. O conversor só garante que a página `pt` e a `en` ficam
no mesmo caminho relativo, e o relatório marca a página sem par.

## Pronto quando

A seção Fluxo e metadados do `mapa.md` tem:

- o destino de cada propriedade de página em uso no template;
- a variante de header e de footer;
- as regras de SEO do template;
- os redirects e vanity que apontam para ele, com contagem e destino (`redirects` ou CDN);
- as dependências de dados dos blocos da página;
- se a integração cria páginas do template e se a indexação foi verificada;
- as decisões em aberto que o tocam, cada uma decidida ou aceita.
