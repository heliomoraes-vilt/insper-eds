# Escopo do site: a análise da Adobe

O tamanho do site inteiro, visto de fora: quantas páginas, em que templates visuais, com que
famílias de bloco e quantas variantes. Veio da análise de escopo do Experience Modernization
Agent da Adobe (aemcoder), feita em 04/12/2026 sobre `www.insper.edu.br`. O relatório HTML
fica fora do repo, porque tem screenshots das páginas. Aqui só entram contagens e nomes.

O [inventário de componentes](inventario-componentes.md) diz o que existe no código, e o
`inventario.py` diz o que existe no pacote de conteúdo. Esta análise acrescenta o volume de
páginas e as variantes visuais de cada bloco.

## Números

| O quê | Quantidade |
| --- | --- |
| URLs analisadas | 5.024, todas em `pt`, nenhuma com falha |
| Origem das URLs | sitemaps de cursos, eventos, notícias, docentes e quem somos |
| Templates visuais | 26 (10 com uma página só) |
| Famílias de bloco | 29 |
| Variantes | 170 no relatório (141 no resumo do chat da Adobe) |
| A conferir | 79 variantes (52 de baixa confiança, 27 talvez cortadas errado) e 4.345 páginas sem screenshot de uma área lado a lado, quase sempre o corpo da notícia |
| 404 e redirects | nenhum achado; a análise não olha o dispatcher, e o [mapa de fluxos](fluxos-e-estruturas.md#entrega) conta 389 + 257 |

**Onde estão as páginas:**

| Seção | URLs |
| --- | --- |
| `/pt/noticias` | 3.213 |
| `/pt/agenda-de-eventos` | 1.041 |
| `/pt/cursos` | 392 (243 de educação executiva, 88 de pós, 26 de graduação) |
| `/pt/docentes` | 344 |
| `/pt/quem-somos` | 32 |
| home e busca | 2 |

**5.022 das 5.024 URLs das sitemaps estão no caminho longo**
(`/content/insper-portal/pt/....html`). São as URLs que os buscadores conhecem. O redirect
do caminho longo para o curto fica no corte (decisão 11), e o sitemap do EDS publica o
caminho curto.

## Templates visuais

Um template visual agrupa páginas que se parecem. Não é um template do AEM: o porte de
páginas usa os templates do AEM que o `inventario.py` lê do pacote.

| Grupo | Templates visuais (páginas) | Páginas |
| --- | --- | --- |
| Notícias | `news-article-photo-lead` (1.443), `news-article` (1.198), `press-article` (228), `news-article-breadcrumb` (1) | 2.870 |
| Eventos e afins | `event-detail` (1.396): eventos e páginas institucionais de layout parecido | 1.396 |
| Docentes | `faculty-profile` (343), `faculty-directory` (5), `faculty-profile-sidebar` (1) | 349 |
| Cursos | `course-detail` (206), `custom-program` (1), `program-landing` (1) | 208 |
| Landings | `hero-landing` (125), com a home | 125 |
| Catálogos e subhomes | `course-catalog` (36), `course-category` (9), `program-hub` (1), `program-overview` (1) | 47 |
| Guias e artigos | `guide-article` (6), `guide-article-share-first` (5), `anchor-content-page` (5), `guide-article-list` (4), `text-first-landing` (3), `comparison-article` (1) | 24 |
| Unidades acadêmicas e busca | `academic-unit`, `academic-unit-carousel`, `academic-unit-anchor` (1 cada), `search-results` (2) | 5 |

Notícias, eventos e docentes somam 92% das páginas. O `event-detail` passa das 1.041 URLs de
eventos porque junta páginas institucionais com o mesmo layout: 22 das variantes de hero
banner foram vistas nele.

## Famílias de bloco → blocos do inventário

O nome da família é visual. A coluna Bloco diz em que bloco do inventário ela cai, e "a
confirmar" marca o que só o pacote resolve.

| Família (variantes) | Vista em | Bloco |
| --- | --- | --- |
| Hero Banner (56) | event-detail, hero-landing, course-catalog e mais 8 | `hero`; as variantes são quase todas de cor (decisão 9) |
| Cards Course (26) | course-catalog, course-detail, search-results | `carousel` (`carousel`, `carousel-ee`) |
| Hero Course (17) | course-detail, event-detail | `course-banner` |
| Cards Feature (11) | event-detail, course-detail, course-catalog, hero-landing | `cards` |
| Carousel Hero (11) | hero-landing, event-detail, program-landing, course-catalog, program-hub | `hero` (`genericbanner` com vários itens) |
| Columns Sidebar (7) | faculty-profile, course-category, guide-article, program-hub, academic-unit-carousel | `teacher` no perfil de docente; `columns` + `banner-sidebar` nos outros |
| Course Finder (5) | course-catalog, faculty-profile, text-first-landing | `search` ou `course-search`, a confirmar |
| Hero Profile (4) | faculty-profile, course-category, search-results | `teacher` no docente; `hero` nos outros |
| Cards Faculty (4) | faculty-profile, course-catalog, course-detail, search-results | `instructors`; na busca, `search` |
| Tabs Filter (3) | event-detail, course-catalog, hero-landing | `tabs`, ou as abas do `search` |
| Social Share (2) | event-detail | `share` ✅ |
| Article Byline (2) | event-detail, faculty-profile | corpo da notícia e do evento (`news`, `events`); no docente, `teacher`. Cobre a maior parte de 3.995 páginas |
| Embed Iframe (2), Columns Video (1) | event-detail | `embed` |
| Cards News (2) | course-category, search-results | `news` (`newsList`); na busca, `search` |
| Table Agenda (2) | faculty-profile, hero-landing | tabela no conteúdo padrão |
| Columns Logos (2), Columns Profile (1) | course-detail, hero-landing | `columns` ou `cards`, a confirmar |
| Cards Event (2), Columns Event Details (1) | event-detail, faculty-profile, hero-landing | `events` (`eventCarousel`, `eventDetails`) |
| Breadcrumb (1) | faculty-profile | `breadcrumb` 🔵 |
| Anchor Nav (1) | event-detail | `anchor-nav` |
| Search Site (1), Listing Toolbar (1) | course-catalog | `search` |
| Faculty Directory (1) | faculty-directory | lista de docentes, a confirmar |
| Embed Social (1) | course-catalog | `instagram-timeline` ✅ |
| Path Selector (1) | hero-landing | `cards` |
| Columns Course Search (1) | hero-landing | `course-search` |
| Social Links (1) | faculty-profile-sidebar | `teacher` |

Ficam fora da análise, sem sair do escopo: `header` e `footer` (globais), `cookie-consent` e
`whatsapp-button` (flutuantes), e os que a análise juntou numa família maior ou não viu sem
interação (`topics`, `accordion`, `discipline-accordion`, `price-table`, `genio`, `webinar`,
`knowledge`, `search-link`, `generic-list`, `fragment`).

## Como usar no porte

- **Escolher o próximo bloco ou template:** a fila vem do relatório do inventário (blocos que
  destravam mais páginas). Esta análise desempata pelo volume: notícias, depois eventos,
  depois docentes.
- **Variantes:** antes da entrevista de um bloco, contar as variantes da família dele. As
  que só mudam a cor de fundo são um bloco só, com a cor na variante da seção ou do bloco
  (decisão 9). As outras entram no catálogo de testes como cenários.
- **Notícias:** o corte de blocos do maior template não teve conferência visual (4.345
  páginas sem screenshot da área do corpo). Conferir em PROD antes de decidir os blocos da
  notícia e de onde vem o corpo dela.
- **Templates:** antes de portar um grupo, rodar o `inventario.py` num pacote com a árvore
  dele para achar os templates do AEM. Dois templates visuais podem ser o mesmo template do
  AEM, e o contrário também acontece.
- **O que a análise não cobre:** as páginas em inglês e as que não estão nas sitemaps.
- **Importação da Adobe:** a análise também deixou, no workspace do aemcoder, uma lista de
  templates para scripts de importação e um arquivo de estrutura de páginas. O conteúdo
  deste porte sai do conversor da `insper-aem-page-to-eds`, não desses scripts.
