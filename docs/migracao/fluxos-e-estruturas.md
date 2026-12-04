# Fluxos e estruturas do portal

O que o portal AEM SPA faz por baixo das páginas, e o que a arquitetura inicial do EDS
precisa reproduzir, trocar ou deixar no AEM. Complementa a [arquitetura](arquitetura.md)
(camadas, ondas e ferramentas) e o [inventário de componentes](inventario-componentes.md)
(componente → bloco).

Fontes, medidas em 04/12/2026:

- **Pacote de referência** `Referencia_Porte_EDS_031226`, no Package Manager do author de
  PROD (grupo `my_packages`). Tem dado pessoal, então fica fora do repo. Traz a home, as
  duas subhomes de cursos, uma página de curso de graduação e uma de educação executiva,
  os CFs desses cursos, os docentes que elas citam, os vouchers e os modelos de CF. Este
  documento só traz estrutura e contagens.
- **Código do `new-portal`** em `63820d65b` (branch de feature sobre `release`) e o repo do
  dispatcher.

## Árvore e templates

```text
/content/insper-portal/pt
├── home                                      spa-page-template
└── cursos                                    sub-home-de-cursos-com-busca (raiz do sitemap)
    ├── graduacao/administracao               cursos
    └── educacao-executiva                    subhome-educacao-executiva
        └── financas/financas-para-executivos educacao-executiva
```

Toda página tem a mesma casca: um `responsivegrid` raiz com a coluna principal dentro. Nos
dois templates de curso há um segundo `structure/container`, irmão da coluna, só com o
banner do curso (`banner-v2` ou `banner-ee`), que é renderizado no topo. Header e footer
não estão no conteúdo da página.

| Template | Página do pacote | Corpo, na ordem visual | O que vem de fora da página |
| --- | --- | --- | --- |
| `spa-page-template` | home | `genericbanner` (7 itens, autoplay) → `courseSearchBar` + `shortcutCards` → `eventCarousel` → `featuredBanner` + 2 × `featuredCardContainer` (4 cards) → `newsList` | CF de tema em cada item do banner; eventos; notícias |
| `sub-home-de-cursos-com-busca` | `/pt/cursos` | `genericbanner` (1 item) → `specificTabSearch` | CF de tema; busca |
| `subhome-educacao-executiva` | `/pt/cursos/educacao-executiva` | `genericbanner` (3 itens) → `specificTabSearch` → 4 grupos de título + `genericCardContainer` (18, 3 e 4 cards), `timelineInstagram`, `newsList` → `shareComponent` → XF; `whatsapp-button` fora da coluna | CF de tema; busca filtrada por tag; Instagram; notícias filtradas por tag; XF |
| `cursos` | `graduacao/administracao` | `banner-v2` → `genericTabV2` com 10 abas (texto, imagem, `featuredBanner`; uma aba com 6 `carouselinstructors`) → coluna lateral com 2 `bannersidebar`, `embedCore` e imagem → `shareComponent` | CF `curso` (página e banner); 97 CFs de docente; CF de tema |
| `educacao-executiva` | `financas-para-executivos` | `banner-ee` → `anchorNavigation` envolvendo o corpo inteiro (textos com `id`, `embed` do YouTube, cards, abas com `topics`, `carouselinstructors`, `topics`) → `carousel-ee` | CF `curso` (página e banner); CF de campanha; 4 docentes; CF de tema; cursos por tag |

**Propriedades de página em uso:** `jcr:title`, `pageTitle`, `navTitle`,
`jcr:description`, `cq:robotsTags`, `cq:tags`, `fragmentPath`, `subtitle` (home),
`sling:sitemapRoot` (`/pt/cursos`) e `pwa*`, que não tem efeito e sai.

- **`fragmentPath` na página de curso** aponta para o CF `curso`. O banner repete a
  ligação em `item*/fragmentPath`. Na subhome de EE, a mesma propriedade aponta para a
  pasta `/content/dam/insper-portal/cursos`, não para um CF.
- **`cq:tags` nas páginas de curso** usam os namespaces `programas`,
  `area-de-conhecimento`, `formato-de-aula`, `perfil-de-aluno` e `temas`. São esses
  namespaces que alimentam a busca e o `carousel-ee`.

**Componentes sem casa no conversor:** 13 dos 37 tipos usados nessas cinco páginas ainda
não estão no `mapa-componentes.json` da `insper-aem-page-to-eds`: `banner-v2`,
`bannersidebar`, `courseSearchBar`, `embedCore`, `eventCarousel`, `featuredBanner`,
`featuredCard`, `featuredCardContainer/*`, `newsList`, `shortcutCards`, a imagem do Core
Components e o `responsivegrid`. O inventário já diz o bloco de cada um. Falta levar isso
ao mapa.

## Modelo de conteúdo

Os CFs de curso **não se referenciam**: eles se ligam pelo ID de negócio e pela pasta.
Cada curso tem uma pasta `/content/dam/insper-portal/cursos/<PROGRAMA>/<código>/`
(`EDEXEC`, `GRADUACAO`, `PGLS`, `PGSS`) com o `curso`, os seus `concurso`, `preco` e
`disciplina`. Os vouchers ficam juntos em `/content/dam/insper-portal/vouchers`.

```mermaid
erDiagram
  PAGINA_DE_CURSO }o--|| CURSO : "fragmentPath"
  PAGINA_DE_CURSO }o--o{ DOCENTE : "carouselinstructors fragmentPathTeacher"
  PAGINA_DE_CURSO }o--o| TEMA_BOX_CURSO : "banner-ee campanhaBoxCurso"
  CURSO ||--o{ CONCURSO : "cursoId"
  CURSO ||--o{ DISCIPLINA : "cursoId"
  CURSO ||--o{ PRECO : "curso"
  CONCURSO ||--o{ VOUCHER : "cursoId + concursoId"
  DOCENTE }o--o{ PAGINA_DE_CURSO : "listaDeCursos (caminho da página)"
  DOCENTE ||--o{ TRABALHO : "listaDeTrabalhos"
  COMPONENTE }o--o| TEMA : "fragmentPath / themeReference"
```

| Modelo | No pacote | Onde fica | Campos que importam para a arquitetura |
| --- | --- | --- | --- |
| `curso` | 3 | pasta do curso | `cursoId`, `programa`, `modalidade`, `ativo`, `exibirPortal`, `cargaHoraria`, 6 textos longos (`conteudoPrincipal`, `estruturaDoPrograma`…), dados do INEP, `crmid`, `lockIntegrationUpdate` |
| `concurso` | 4 | pasta do curso | `cursoId`, `concursoId`, `inscricaoAberta`, `status`, 11 datas do processo seletivo e das aulas, preços (`precoValue1/2`, `precoEarlyBird`, `precoEarlyBird2`, `precoAlumni`) e validade, `lockIntegrationUpdate` |
| `preco` | 2 | pasta do curso | `curso`, `tipo`, `qtd_parcelas`, `valor_parcela`, `valor_calculado`, `desconto`, `status` |
| `disciplina` | 70 | pasta do curso | `cursoId`, `disciplinaId`, `nomeDisciplina`, `serie`, `cargaHoraria` |
| `voucher` | 13 | `/vouchers` | `cursoId`, `concursoId`, `codigoVoucher`, vigência, `statusVoucher`, `precoCampanha`, `lockIntegrationUpdate` |
| `docente` | 97 | `/content/dam/pt/insper-portal/fragments` | `docenteId`, nome, `foto`, `titulacao`, `biografia`, `listaDeCursos` (caminhos de página), `listaDeTrabalhos`, tags acadêmicas. Tem **dado pessoal** (`eMailPessoal`, `linkedin`, `lattes`, `sitePessoal`) |
| `tema-box-curso` | 0 | `/campanhas` | `nome`, `tooltip`, `tagBgColor`, `voucherCodes` |
| `temas` | 0 | `/temas` | 13 cores: título, fundo, gradiente, link, botão, tag |
| `temas-navegacao` | 0 | — | cores do header e do menu, desktop e mobile |
| `tipodesconto` | 0 | — | `programa`, `valor`, `tipoValor`, `ativo` |

Os 21 modelos incluem também `news`, `insperconhecimento`, `webinarmigracao`, os dois do
Gênio, `participantes`, `trabalhoacademico`, `trabalhodocente`, `scripts` e dois modelos de
teste (`sucess123`, `newcontentframet123tstsucess`).

O que isso diz para a arquitetura:

- **A integração escreve nos CFs.** `curso`, `concurso` e `voucher` têm
  `lockIntegrationUpdate`, a trava que o autor liga para a integração não sobrescrever uma
  edição manual. Os CFs de curso são dado mantido por sistema, não conteúdo autorado.
- **Um curso só se monta com uma junção.** A caixa do curso precisa do `curso`, do
  concurso vigente, do `preco` e do `voucher` válido. Hoje o Sling Model faz a junção e o
  browser escolhe o voucher ([O que o servidor calcula](#o-que-o-servidor-calcula)).
- **O docente expõe mais do que a página mostra.** Um endpoint público de docentes tem de
  devolver só os campos que a página usa, sem e-mail pessoal.
- **O tema é um CF de cores** escolhido por instância de componente. No EDS ele vira
  variante de seção ou de bloco com os tokens (decisão 9). Os CFs de tema não estão no
  pacote ([O que falta puxar](#o-que-falta-puxar-do-aem)).

## Como uma página é servida

```mermaid
sequenceDiagram
  participant B as Browser
  participant D as CDN + Dispatcher
  participant P as AEM publish
  participant X as Terceiros
  B->>D: /pt/cursos/...
  D->>P: /content/insper-portal/pt/cursos/....html
  P-->>B: casca HTML + head (SEO, analytics, scripts dos CFs)
  B->>P: .model.json (página + XFs de header e footer + dados de Sling Models)
  Note over B: React monta a página
  B->>P: /graphql/execute.json/insper-portal/... (curso, preço, disciplinas…)
  B->>P: /bin/search/proxy, /bin/events, /bin/search/suggestions
  B->>X: Launch, GTM, pixel, DSpace, Calendly, YouTube
```

O conteúdo autorado e os XFs chegam juntos no `model.json`. Header, Instagram e as cores
do header já vêm resolvidos pelos Sling Models. O resto chega depois: os dados de curso,
a busca, os eventos e as notícias são buscados pelo browser, sem cache.

No EDS, a casca e o conteúdo autorado viram HTML servido pelo `aem.live`. Os XFs passam a
ser fragmentos e os blocos decoram o HTML. Os dados que hoje o browser busca no publish
continuam vindo do publish, e para isso o EDS precisa de uma rota até ele.

## Dados que o browser busca

| Endpoint no publish | Quem chama | O que vira no EDS |
| --- | --- | --- |
| `getCourseByPath` (persisted query) | `banner-v2`, `banner-ee`, `banner` (até 3 vezes por página; o `banner` manda um parâmetro aleatório que derruba qualquer cache) | um servlet (decisões 4 e 8), com uma busca por página compartilhada pelos blocos de curso |
| `getValidPricesByCourseId`, `getDisciplinesByCourseId` | `pricetable`, `disciplineAccordion` | idem, pelo `cursoId` |
| `getNewsByPath`, `getKnowledgeByPath`, `getWebinarByPath` | `news`, `knowledge`, `webinar` | servlet no publish (decisão 4), ou o conteúdo vira página |
| `allGeniosByExpertisePath` | `genio`, ao escolher a especialidade | servlet no publish (decisão 4) |
| `/bin/search/proxy`, `/bin/search/list/proxy`, `/bin/search/suggestions` | busca do header, `specificTabSearch`, `courseSearchBar`, `newsList`, `carousel-ee` | proxy do motor de busca continua no publish (decisão 5) |
| `/bin/events` | `events`, `eventCarousel` | idem |
| `/api/assets/…json`, `jcr:content.json`, `.tags.json` | `teacher` | campos autorados ou servlet de docente (decisão 4) |
| DSpace (`repositorio-api.insper.edu.br`) | abas de pesquisa da busca | chamada direta do bloco, como hoje |

O publish tem 14 persisted queries, nenhuma com `Cache-Control`. O dispatcher também não
as guarda (`CACHE_GRAPHQL_PERSISTED_QUERIES` não está definido). Sete delas não são
chamadas pelo código do portal (`all*`, `getAllPricesByCourseId`, `getCoursesByName`,
`getValidContestsByCourseId`): ou têm consumidor de fora, ou sobraram.

**Estado compartilhado na página de curso.** O `selectedContestContext` liga a caixa do
curso, a tabela de preço e o container da página, que reserva a altura da caixa
flutuante: quem escolhe a turma avisa os outros. O
`fragmentPath` da página chega aos banners por contexto. No EDS, isso vira um evento
(`CustomEvent`) e uma busca memorizada do curso, num módulo de `/scripts/`.

## Peças globais, fora dos blocos

| Peça | Hoje | No EDS |
| --- | --- | --- |
| Header e footer | XFs fixos na estrutura do template: `master`, `headeree`, `header-educacao-executiva`, `footeredex`, e um XF de WhatsApp na EE | fragmentos `/nav` e `/footer` e variantes de EE escolhidas por metadado da página |
| Analytics | `head` do publish: pré-ocultação do Target (até 3 s), AppMeasurement síncrono, Launch, GTM + `dataLayer`, pixel do Facebook; IDs na config OSGi `integrationTokens~insper-portal` | `delayed.js`, IDs em configuração; o evento `conversion_click` vira um helper para os blocos |
| Scripts por CF | `head` e `body` dos CFs `scripts` em `/content/dam/scripts` injetados em toda página, inclusive o widget de Libras | `head.html` e `delayed.js`; os CFs saem do caminho de render |
| UTM | decorador que soma os `utm_*` a todo link do `insper.edu.br` depois de 3 s; `courseCtaUrl.ts` troca `{ID_CURSO}` nos CTAs | helper em `/scripts/` |
| Cookies | banner próprio que guarda a escolha e não bloqueia nenhuma tag | bloco ou script global; decidir se passa a bloquear as tags |
| Idioma | `pt` e `en` pelo caminho; cookie `language`; seletor volta para a home | igual, pelo caminho; `hreflang` por metadado |
| Elementos flutuantes | WhatsApp desvia do banner de cookies, do CTA fixo e da caixa flutuante do curso | coordenação por classes e variáveis CSS |
| 404 | `Filter404` manda para `/pt/404?referrer=` e o React escolhe a seção por 16 prefixos | `404.html` com o mesmo mapa |

## Entrega

| Regra | Hoje | No EDS |
| --- | --- | --- |
| URL | `/<idioma>/caminho`, minúsculas, sem `.html`, sem barra final; sem idioma → `/pt` (301); `/content/insper-portal/*.html` → caminho curto (301) | caminhos do site EDS já são curtos; as normalizações vão para a CDN própria |
| Hosts | `insper.edu.br` e `ee.insper.edu.br` no mesmo farm | dois hosts na CDN própria apontando para o mesmo site, ou dois sites |
| Redirects | 389 institucionais (169 são arquivos `/pt/noticias/AAAA/MM`), 257 da EE, presos ao host `ee` e repassando só os `utm_*`; `/wp-content/uploads/*` → DAM; vanity URLs | os por caminho vão para `redirects`; os presos ao host e os por prefixo, para a CDN |
| Cache | tudo cacheável, invalidado por ativação; qualquer query string fura o cache; queries GraphQL sem cache | o `aem.live` cuida do HTML; os servlets precisam de `Cache-Control` no publish |
| SEO | título, descrição e canonical do Core (`cq:canonicalUrl` sobrepõe); `noindex` para `curso-customizado-ee`; `hreflang` pt/en + `x-default`; JSON para LLM em `<noscript>`; nenhuma tag `og:` | metadados da página; `og:` passa a existir; `hreflang` e o `noindex` por template são código nosso |
| Sitemap e robots | sitemap do Sling sob demanda; `robots.txt` e `sitemap-misc.xml` no DAM | configuração de sitemap do EDS; `robots.txt` do site |
| Cabeçalhos | `X-Frame-Options`; sem CSP, sem HSTS, sem CORS no publish; imagens forçadas a `image/jpeg` e JSON a `text/plain` | decidir CSP e HSTS; CORS ou rota no mesmo domínio para o EDS chamar o publish |

## O que o servidor calcula

Os Sling Models não só repassam campos: eles montam dados. No EDS não há servidor no
caminho da página, então cada cálculo vai para o bloco, para um endpoint no publish ou
para o author na hora de publicar.

| Cálculo | Onde está hoje | Páginas | No EDS |
| --- | --- | --- | --- |
| **Concurso vigente:** `inscricaoAberta`, início do processo seletivo ≤ hoje ≤ fim (fim = `fimProcessoSeletivo` na graduação, `fimMatriculas` nos outros programas), data em UTC. Sem vigente, mostra o último encerrado com a inscrição fechada. Concurso `inativo` sai | `ConcursoContentFragmentRepository`, `ConcursoServiceImpl` | toda página de curso | endpoint que devolve a caixa pronta (decisão 8) |
| **Vouchers e campanhas** (só EE): vouchers do curso por `cursoId`, agrupados por concurso; a campanha é o `tema-box-curso` cujo `voucherCodes` contém o código; o código sai da resposta se nenhum texto o usa. No browser, vence o voucher ativo mais barato dentro da vigência | `ConcursoServiceImpl`, `CampaignThemeResolver`, `BannerTextEnrichment`, `PriceDisplay.ts` | cursos de EE | idem: a junção precisa do código, que não pode ir para JSON público |
| **Padrões da caixa:** textos por idioma, botão de ajuda (`eeHelpButtonDefaults` na estrutura do template), links de inscrição e mensagens de WhatsApp em `/etc/insper-course-default-links` (lido por usuário de serviço) | `CourseBoxEEModel`, `CourseDefaultLinksServiceImpl` | páginas de curso | placeholders e configuração do site |
| **Busca reversa CF → página:** o `carousel` acha a página cujo `fragmentPath` é o curso, para pegar a URL e a área | `CarouselCardModel` (QueryBuilder) | home e subhomes | índice de páginas do EDS com uma coluna do curso |
| **Tema:** caminho do CF `temas` ou `temas-navegacao` → cores | vários models | banners, listas, header, footer | variante de seção ou de bloco (decisão 9) |
| **Tags:** títulos localizados e IDs do Turing | `TagsService` | banners, busca, listas | gravado pelo conversor ou resolvido no bloco |
| **Docentes do carrossel:** ordem alfabética pt-BR, item inválido sai; aceita docente ou participante | `CarouselInstructorsModel` | páginas de curso | bloco sobre uma query de docentes só com campos públicos |
| **Instagram:** token no servidor, 4 posts em cache | `InstagramTimelineServiceImpl` | subhome de EE | servlet GET no publish, como no porte do `instagram-timeline` |

## Integrações e processos no author

O Lyceum, pelo Data Lake, empurra dados para o author do portal por servlets POST. Não há
agendador nem workflow no código.

| Entrada | O que grava | Efeito |
| --- | --- | --- |
| `/bin/curso` | CF `curso` | auto-publicação pelas regras de `/etc/insper-cf-auto-publish`; respeita `lockIntegrationUpdate` e o nome autorado |
| `/bin/concurso` | CF `concurso` na pasta `concursos/` do curso | auto-publicação; o GET devolve os vigentes ao widget `cursoSelector` do author |
| `/bin/disciplina`, `/bin/tipoDesconto` | CFs, pela Assets API com a credencial de quem chama | — |
| `/bin/preco`, `/bin/trabalho-academico` | job Sling | o de trabalhos guarda no máximo 3 por docente e reescreve `listaDeTrabalhos` em pt e en |
| `/bin/docente` | foto no DAM, CFs pt e en **e as páginas `detalhe-de-docente` pt e en**, com tags | a integração cria páginas no site |
| `/bin/docente-status` | campo `action` do docente | — |
| `/bin/voucher` | CF `voucher`; 423 se travado | — |

**Indexação da busca.** O conector Dumont, dentro do bundle, escuta a replicação e manda
ao Turing as páginas publicadas e despublicadas e os CFs de docente, curso e concurso. É
isso que mantém atualizados a busca, as listas de notícias, o `carousel-ee` e os eventos.

O que isso diz:

- **Integração, jobs e auto-publicação são do author** e ficam onde estão, desde que o
  site EDS seja autorado no mesmo AEM dos CFs (decisão 6).
- **A integração cria páginas de docente.** Quando o template `detalhe-de-docente` for
  portado, ela tem de criar a página no site EDS com a estrutura de blocos, ou a página de
  docente vira um bloco que lê o CF.
- **A busca depende de um evento de replicação.** Publicar pela Universal Editor para o
  EDS pode não disparar o mesmo evento, e a URL e o HTML que o Turing indexa mudam. Se isso
  não for resolvido antes, a busca para de ver páginas novas (decisão 10).

## O que falta puxar do AEM

O pacote de referência e os repos não bastam para portar estes templates. Um segundo
pacote, sem dado pessoal, deveria trazer:

- os CFs `temas`, `temas-navegacao` e de campanha (`tema-box-curso`);
- os XFs de header e footer em pt e en, com as variantes de EE, e o XF de WhatsApp da EE;
- o template `subhome-educacao-executiva` e as políticas que só existem em Stage e PROD.
  Os templates do repo também divergem dos de Stage: o `educacao-executiva` usa os XFs
  `master` no repo e os de EE em Stage;
- o modelo `trabalhoacademico`, que não está no repo;
- os CFs `scripts`, as configurações `/etc/insper-course-default-links` e
  `/etc/insper-cf-auto-publish`;
- os namespaces de tag usados pelas páginas (`programas`, `area-de-conhecimento`,
  `formato-de-aula`, `perfil-de-aluno`, `temas`, `tipos-de-conteudo`).

## O que entra na arquitetura inicial

Seis decisões novas, de 6 a 11, entram na tabela de decisões da
[arquitetura](arquitetura.md#decisões-em-aberto). A primeira condiciona as outras.

A fundação ganha três peças além dos tokens:

- a casca global: header e footer por variante, analytics, scripts, UTM e idioma;
- um módulo de curso em `/scripts/`: uma busca da caixa pronta por página (decisão 8) e o
  evento de turma escolhida;
- a rota da CDN até o publish.

Com elas, os blocos de curso param de depender de contexto React.
