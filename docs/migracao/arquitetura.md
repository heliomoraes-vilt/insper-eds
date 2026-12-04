# Migração do portal AEM SPA (React) para EDS xwalk

Arquitetura da migração do portal Insper, hoje um SPA React no AEM as a Cloud Service, para
Edge Delivery Services com autoria no AEM pela Universal Editor. Este documento diz o que
muda em cada camada, em que ordem a migração anda e qual ferramenta entra em cada etapa. A
instalação e o uso das ferramentas estão em [tooling-ia.md](tooling-ia.md). O que o portal
faz por baixo das páginas (templates, modelo de CF, dados, integrações e entrega) está em
[fluxos-e-estruturas.md](fluxos-e-estruturas.md). O tamanho do site inteiro (5.024 páginas
em 26 templates visuais, 29 famílias de bloco) está em [escopo-do-site.md](escopo-do-site.md).

## Origem e destino

| Camada | Hoje: AEM SPA (`new-portal`) | Destino: EDS xwalk (este repo) |
| --- | --- | --- |
| Renderização | React 16 no SPA Editor (`aem-react-editable-components`, `model.json`, `react-router`) | HTML do servidor, decorado por blocos em JS puro (`scripts/aem.js`), sem build |
| Componente | Componente React + `.style.tsx` + Sling Model + `_cq_dialog` (≈60 componentes, ≈107 Sling Models) | Bloco `blocks/<bloco>/` com `.js`, `.css` e `_<bloco>.json` |
| Autoria | SPA Editor e diálogos | Universal Editor; models agregados em `component-*.json` por `npm run build:json` |
| Dados do servidor | Sling Model resolve CF, GraphQL e árvore de páginas | Campo autorado, servlet GET no publish do portal lido no browser, ou valor fixo no bloco ([ADR 0003](../adr/0003-reescrever-componentes-react-como-blocos.md), [ADR 0005](../adr/0005-dados-do-backend-por-servlet-no-portal.md)) |
| Header e footer | Experience Fragments | Fragmentos `/nav` e `/footer`, blocos `header` e `footer` |
| Estilo | `styled-components`, tema por contexto | CSS escopado em `.<bloco>`, tokens em `styles/tokens.css`, tema claro/escuro por variáveis |
| Textos fixos | No código React | Tabela de placeholders por idioma (`/<lang>/placeholders.json`), com o texto do portal como fallback |
| Entrega | Publish + Dispatcher + CDN da Adobe | CDN do `aem.live` (`*.aem.page` / `*.aem.live`), domínio por CDN próprio |
| Código | GitLab (Artemis) → Cloud Manager | GitHub + AEM Code Sync: merge na `main` publica o código |
| Conteúdo | `/content/insper-portal` | Árvore do site EDS no mesmo AEM, carregada por pacote gerado pelo conversor |

A decisão de manter a autoria no AEM está no [ADR 0002](../adr/0002-autoria-no-aem-com-universal-editor.md).

## Fluxo

```mermaid
flowchart LR
  subgraph Origem
    SPA[new-portal<br/>React + Sling Models]
    PKG[(Pacote de conteúdo<br/>/content/insper-portal)]
    PROD[PROD<br/>www.insper.edu.br]
  end
  subgraph Destino
    REPO[Repo EDS xwalk<br/>blocks/ models/]
    AUTHOR[AEM author<br/>Universal Editor]
    EDS[aem.page / aem.live]
  end
  SPA -- leitura + grafo --> REPO
  PROD -- referência visual --> REPO
  PKG -- conversor tools/page-port --> AUTHOR
  REPO -- Code Sync --> EDS
  AUTHOR -- franklin.delivery --> EDS
```

O código do bloco vem do repo; o conteúdo vem do author. As duas metades só se encontram
no preview (`https://{branch}--{repo}--{owner}.aem.page/{path}`), e é lá que um bloco é dado
como pronto.

## Unidades e ordem

A migração anda em duas unidades, cada uma com a sua skill Insper:

- **Bloco**: um componente do portal vira um bloco (`insper-aem-to-eds`, versionada em
  `.claude/skills/` deste repo). Fase 1 é visual, sem autoria; Fase 2 traz os campos do
  diálogo quando uma página precisa deles. Cada porte parte do bloco já portado mais
  parecido.
- **Template**: as páginas de um template são convertidas em lote a partir do pacote de
  conteúdo (`insper-aem-page-to-eds`, também versionada aqui), só com blocos já
  portados.

Ondas:

1. **Onda 0, fundação.** A base xwalk já está neste repo: `models/`, `component-*.json`,
   `scripts/editor-support.js`, `eslint-plugin-xwalk`, `merge-json-cli` e o hook de
   `build:json`, a conexão ao author, Playwright com `test/serve.mjs`,
   `scripts/block-fields.js` e `scripts/placeholders.js` (`docs/porte-aem-eds.md`). A grade
   e os tokens do portal também ([design system](../design-system/README.md)). Faltam
   aplicá-los à base do site, os ícones (`Icon()` e `colors` estão entre os nós mais
   ligados do grafo da origem) e o `header` e o `footer` do portal.
2. **Ondas por template.** O inventário do pacote (`inventario.py`) diz quais blocos cada
   template usa. A ordem é a de páginas destravadas por bloco portado. O plano vivo é o
   [inventário de componentes](inventario-componentes.md): os 60 componentes do portal em
   32 blocos, com o tamanho e o status de cada um.
3. **Corte.** Redirects, `sitemap`, `robots`, metadados de SEO, analytics (hoje
   AppMeasurement, carregado no `delayed.js`), congelamento de conteúdo e carga do delta.

Um bloco ou template está pronto quando renderiza no preview igual a PROD, a 1440px e a
375px, e quando `npm run lint` e `npm test` passam.

## Ferramentas por etapa

| Etapa | O que sai | Ferramenta |
| --- | --- | --- |
| Entender a origem | Dependências do componente, quem usa o Sling Model, de onde vem o dado | Graphify sobre o código do `new-portal`; MCP do AEM para ler páginas, CF e modelos |
| Medir a referência | `referencia.md` com medidas e estados | Claude in Chrome contra PROD; Figma MCP quando houver design (`get_design_context`, `get_variable_defs`) |
| Requisitos | Entendimento confirmado, termos no `GLOSSARY.md`, decisões em `docs/adr/` | `grilling`, `domain-modeling`; `/wayfinder` quando há neblina |
| Spec e tickets | `.scratch/<esforço>/spec.md` e `issues/NN-*.md` | `/to-spec`, `/to-tickets` (só o dev dispara) |
| Contrato de autoria | `_<bloco>.json` com definição, model e filtro | Adobe `ue-component-model`, `content-modeling` |
| Testes do original | Catálogo de cenários com origem e esperado | `insper-aem-to-eds` (`references/testes-portados.md`) sobre os testes Playwright, Jest e JUnit do `new-portal`; nas páginas, `insper-aem-page-to-eds` (`references/testes-de-pagina.md`) sobre os specs que abrem páginas do template |
| Implementação | Bloco e teste no mesmo commit | `/implement` → agente `porte-executor` (Sonnet) com `tdd`; revisão e commit no Opus; Adobe `building-blocks`, `testing-blocks` |
| Header e marca | `header` 1:1 com PROD, tokens de marca | Adobe `migrate-header`, `brand-setup` |
| Revisão | Relatório de revisão | `code-review` (Matt Pocock) e `code-review` da Adobe |
| PR | Corpo com antes/depois e link do preview | `pr` |
| Páginas | Conversor, pacote de conteúdo, relatório de páginas | `insper-aem-page-to-eds`; conversor pelo `porte-executor` (Sonnet) com `tdd`; instalação pelo dev |

As skills de importação da Adobe (`page-import`, `scrape-webpage`, `generate-import-html`)
geram HTML para Document Authoring. Aqui elas servem para analisar uma página de PROD quando
não há pacote de conteúdo; o conteúdo que vai ao author sai do conversor.

## Guardrails

- **Escrita no author** é ambiente compartilhado: o MCP do AEM lê livre, pede confirmação
  para escrever e não exclui ([ADR 0004](../adr/0004-mcp-do-aem-le-livre-escreve-com-confirmacao.md)).
  Pacote só é instalado pelo dev.
- **Dado pessoal**: pacotes de conteúdo e backups ficam numa pasta do scratchpad, nunca no
  repo, e não entram no Graphify. O grafo é só de código.
- **Tudo que é commitado é servido** no `aem.live`. Arquivos de apoio vão para o
  `.hlxignore` (dotfiles, `*.md`, `docs/` menos a vitrine do design system, `test/` e
  `graphify-out/` já estão).
- `scripts/aem.js` é do fornecedor e não é editado.

## Decisões em aberto

| # | Decisão | Recomendação |
| --- | --- | --- |
| 1 | **Repo de destino.** Decidido em 03/12/2026: a migração segue neste repo, e o `novo-eds-demo` fica como demo. As duas skills de porte, `insper-aem-to-eds` e `insper-aem-page-to-eds`, e o agente `porte-executor` estão versionados aqui (04/12/2026). | Resolvida |
| 2 | **Convivência.** Corte único ou por caminho, com a CDN mandando as rotas migradas ao EDS e o resto ao AEM. | Por caminho, template a template |
| 3 | **Configuração do site.** `fstab.yaml` (o que este repo usa hoje) ou serviço de configuração em `tools.aem.live` (o `AGENTS.md` do boilerplate de documentos dá o `fstab.yaml` como aposentado). | Serviço de configuração |
| 4 | **Content Fragments e dados do backend.** Decidido em 04/12/2026: o bloco lê de um servlet GET no publish do portal, que continua no ar servindo o site atual e o EDS. Persisted query no browser fica descartada ([ADR 0005](../adr/0005-dados-do-backend-por-servlet-no-portal.md)). Servlet novo é código do `new-portal`, entregue pelo fluxo de lá. | Resolvida |
| 5 | **Busca.** O portal tem servlet de busca e motor externo; o EDS não tem servidor. | Wayfinder dedicado |
| 6 | **AEM do site EDS.** O `fstab.yaml` aponta para o author `p34812`, mas DAM, CFs, a integração com o Lyceum e o indexador do Turing estão no AEM do portal (`p120653`). | Site final autorado no AEM do portal, como o ADR 0002 supõe; `p34812` fica como sandbox |
| 7 | **Rota até o publish.** Os servlets que o EDS chama estão no publish do portal: `/bin/search*`, `/bin/events`, o do Instagram e os novos da decisão 4. | Rota no mesmo domínio pela CDN própria, sem CORS, com `Cache-Control` em cada servlet |
| 8 | **Caixa do curso.** Concurso vigente, vouchers e campanhas são calculados no servidor, e o código do voucher não pode ir para JSON público. | Servlet GET no publish que devolve a caixa pronta, reaproveitando o código atual; o bloco só renderiza |
| 9 | **Tema.** Cada instância de componente aponta para um CF de cores. | Lista fechada de variantes no CSS; o conversor troca o caminho do CF pelo nome da variante. Contar os CFs de tema antes |
| 10 | **Indexação da busca.** O Turing é alimentado por eventos de replicação do AEM. | Publicar uma página pela UE e verificar o evento antes de portar páginas indexadas; plano B: alimentar o Turing pelo índice do EDS |
| 11 | **Hosts e redirects.** `insper.edu.br` e `ee.insper.edu.br` no mesmo farm; 257 redirects presos ao host `ee`, que só repassam os `utm_*`. | Regras de borda na CDN própria; os redirects por caminho vão para `redirects` |

Fluxos, estruturas e o que motiva as decisões 6 a 11: [fluxos-e-estruturas.md](fluxos-e-estruturas.md).
