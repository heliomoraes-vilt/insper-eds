# Estimativa viva do porte

Quanto falta para portar o site inteiro, com **1 dev e 1 QA**, por bloco, por template e no
total. A estimativa é viva: as skills de porte registram o tempo real de cada entrega e
recalibram as faixas pelo que foi medido e pelo que os testes portados revelam. Os totais
saem do script, nunca de edição à mão.

O que cada bloco é e em que pé está fica no
[inventário de componentes](inventario-componentes.md). O volume de páginas e as variantes
vêm do [escopo do site](escopo-do-site.md), e as decisões citadas são as da
[arquitetura](arquitetura.md#decisões-em-aberto).

## Como ler

- **Dev (d):** dias úteis do dev conduzindo o agente: entrevista, portões, revisão do diff,
  conferência no author e correções. Num bloco, inclui as fases 1 (visual) e 2 (autoria).
- **QA (d):** esforço do QA: plano a partir do catálogo de testes portados, comparação com
  PROD a 1440 e 375px, autoria na UE, regressão do que já foi entregue e amostragem de
  páginas. Não inclui a fila nem o QA do cliente.
- **Faixa:** o que **falta**. Num item entregue fica `0`, ou só o resíduo combinado.
- **Real (dev / QA):** o medido na entrega, com `—` no que não foi medido.
- **Premissa:** o site EDS é autorado no AEM do portal (decisão 6 como recomendada), então
  DAM, CFs e tags não migram.

## Como reavaliar

Cada gatilho abaixo muda as linhas que ele toca. Depois de qualquer mudança, rodar o script
e commitar o documento junto com o PR da entrega:

```bash
uv run --no-project python -I -X utf8 .claude/skills/insper-aem-to-eds/scripts/estimativa.py docs/migracao/estimativa.md
```

| Gatilho | Quando, nas skills | O que muda |
| --- | --- | --- |
| **Catálogo de testes e uso nas páginas prontos** | etapas 2 e 4 da `insper-aem-to-eds`; 4 da `insper-aem-page-to-eds` | a faixa do bloco ou template, antes da spec, se o catálogo tiver mais que o dobro de cenários do caso-modelo, ou uma forma de aplicação, fonte de dados ou família de variantes que a linha não previa. Dizer ao dev a faixa nova na entrevista |
| **Entrega** | etapa 11 da `insper-aem-to-eds`; 13 da `insper-aem-page-to-eds` | o Real da linha e a faixa zerada (ou o resíduo), mais uma linha em Medições |
| **Bug num item entregue** | `diagnosing-bugs` | o tempo da correção soma no Real da linha |
| **Decisão em aberto resolvida** | entrevista ou ADR | as linhas cuja coluna "O que pesa" cita a decisão |
| **Inventário de templates do AEM** | etapa 1 da `insper-aem-page-to-eds` (`inventario.py` num pacote da árvore) | as linhas de Páginas: grupos que viram um template, ou que se dividem |

**Medir o real:**

- **Dev:** dias úteis com trabalho no item, em meios dias. A base são os dias distintos com
  commit na branch (`git log --format=%ad --date=short main..feat/<branch> | sort -u`) e com
  sessão do porte. O dev confirma o número antes de entrar na tabela.
- **QA:** o QA informa.

**Recalibrar:** com 2 ou mais medições no mesmo tier (simples, médio, complexo ou template),
o fator do tier é a mediana de `real ÷ ponto médio da faixa original`. Fator fora de
0,8–1,25: multiplicar as faixas restantes do tier por ele, arredondando para 0,25, e
registrar em Fatores. Dentro dessa faixa, não mexer: é ruído.

## Medições

Uma linha por entrega. Desvio = real de dev ÷ ponto médio da faixa original.

| Data | Item | Tier | Faixa original (dev / QA) | Real (dev / QA) | Desvio | Causa |
| --- | --- | --- | --- | --- | --- | --- |
| 13/11/2026 | `share`, `instagram-timeline`, `accordion` | simples | — | 1 tarde para os 3 / — | — | antes do fluxo das skills e desta estimativa |
| 16/11/2026 | `topics`, fases 1 e 2 | simples | 0,75–1,5 / — | 0,5 / — | 0,44 | 2h04 de relógio e ~30 min de dev; caso mais favorável (sem CF nem endpoint) e sem review humano do diff |

## Fatores

| Tier | Fator | Medições | Desde |
| --- | --- | --- | --- |
| Simples | 1 | 1 | 04/12/2026 |
| Médio | 1 | 0 | 04/12/2026 |
| Complexo | 1 | 0 | 04/12/2026 |
| Template | 1 | 0 | 04/12/2026 |

A faixa simples, 0,75–1,5, já soma ao `topics` o que ele não teve: review humano, leitura
das decisões, testes manuais na UE e uma rodada de correção. As faixas de médio e complexo
são extrapolação até a primeira medição de cada tier. Os melhores candidatos são
`discipline-accordion` ou `price-table` (médio com servlet novo no portal) e `instructors` ou `header`
(complexo sem contrato de dados).

## Por bloco

### Simples

| # | Bloco | Variantes na análise da Adobe | Dev (d) | QA (d) | Real (dev / QA) | O que pesa |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `share` | Social Share (2) | 0–0,25 | 0,25 | — | pronto; conferir a variante escura |
| 2 | `instagram-timeline` | Embed Social (1) | 0,5–1 | 0,5 | — | pronto; falta subir o servlet GET no AEM do portal e a regra do dispatcher |
| 3 | `accordion` | — | 0 | 0 | — | pronto |
| 4 | `breadcrumb` | Breadcrumb (1) | 0,5–1 | 0,25–0,5 | — | em andamento; derivado da árvore |
| 5 | `generic-list` | — | 0,75–1,5 | 0,25–0,5 | — | caso accordion |
| 6 | `knowledge` | — | 2–3,5 | 0,75–1,25 | — | servlet novo no portal (decisão 4); rota até o publish (decisão 7) |
| 7 | `embed` | Embed Iframe (2), Columns Video (1) | 1–1,5 | 0,5 | — | dois componentes num bloco |
| 8 | `topics` | — | 0 | 0 | 0,5 / — | pronto, com autoria |
| 9 | `columns / seção` | Columns Sidebar (7), Columns Logos (2), Columns Profile (1) | 2–3 | 1–1,5 | — | grade do portal na seção; 10 variantes de layout |
| 10 | `search-link` | — | 1–1,5 | 0,25–0,5 | — |  |
| 11 | `fragment` | — | 0,25–0,5 | 0,25 | — | nativo do EDS |
|  | **Subtotal** |  | **8–13,75** | **4–5,75** | **0,5 / 0** |  |

### Médios

| # | Bloco | Variantes na análise da Adobe | Dev (d) | QA (d) | Real (dev / QA) | O que pesa |
| --- | --- | --- | --- | --- | --- | --- |
| 12 | `discipline-accordion` | — | 2,5–4 | 1–1,25 | — | servlet novo no portal (decisão 4) |
| 13 | `banner-sidebar` | (dentro de Columns Sidebar) | 1,5–2,5 | 0,5–1 | — |  |
| 14 | `anchor-nav` | Anchor Nav (1) | 2–3 | 1 | — | envolve o corpo da página de curso de EE |
| 15 | `tabs` | Tabs Filter (3) | 2–3 | 1 | — |  |
| 16 | `price-table` | — | 3–5 | 1,25–1,75 | — | servlet novo no portal (decisão 4) + turma escolhida (estado compartilhado) |
| 17 | `cookie-consent` | — | 2–3 | 1 | — | decidir se passa a bloquear tags |
| 18 | `webinar` | — | 2,5–4 | 1–1,25 | — | servlet novo no portal (decisão 4) |
| 19 | `course-search` | Columns Course Search (1) | 2–3,5 | 1 | — | busca |
| 20 | `teacher` | Hero Profile (4), Social Links (1), Article Byline Alt | 4–7 | 1,5–2 | — | CF resolvido no servidor; só campos públicos; 349 páginas de docente |
| 21 | `whatsapp-button` | — | 1,5–2,5 | 0,75–1 | — | coordenação com cookies, CTA fixo e caixa flutuante |
| 22 | `carousel` | Cards Course (26) | 4–6 | 1,5–2 | — | busca reversa CF → página; tags; 26 variantes |
| 23 | `footer` | — (fora da análise) | 2–3 | 1 | — | variantes de EE |
| 24 | `cards` | Cards Feature (11), Path Selector (1) | 4–6 | 1,5–2 | — | 5 componentes num bloco |
| 25 | `hero` | Hero Banner (56), Carousel Hero (11) | 4–7 | 2–3 | — | 67 variantes, quase todas de cor (decisão 9) |
|  | **Subtotal** |  | **37–59,5** | **16–20,25** | **0 / 0** |  |

### Complexos

| # | Bloco | Variantes na análise da Adobe | Dev (d) | QA (d) | Real (dev / QA) | O que pesa |
| --- | --- | --- | --- | --- | --- | --- |
| 26 | `genio` | — | 5,5–9 | 1,75–2,25 | — | servlet novo no portal (decisão 4) + wizard |
| 27 | `instructors` | Cards Faculty (4) | 6–10 | 1,5–2,5 | — | sem contrato de dados: servlet de docentes só com campos públicos (decisão 4) |
| 28 | `news` | Article Byline (2, ~4 mil páginas), Cards News (2) | 8,5–14 | 2,75–3,75 | — | protótipo a refazer; servlet novo no portal (decisão 4); corpo da notícia: servlet ou levado para a página |
| 29 | `events` | Columns Event Details (1), Cards Event (2) | 8–13 | 2,5–3,5 | — | /bin/events; 1.396 páginas |
| 30 | `header` | — (fora da análise) | 8–13 | 2,5–3 | — | sem contrato de dados; variantes de EE; busca no header |
| 31 | `search` | Course Finder (5), Search Site (1), Listing Toolbar (1), Faculty Directory (1) | 12–20 | 3,5–5 | — | proxy do Turing no publish (decisão 5) |
| 32 | `course-banner` | Hero Course (17) | 12–20 | 4–6 | — | caixa do curso por servlet (decisão 8), caixa flutuante, 17 variantes |
|  | **Subtotal** |  | **60–99** | **18,5–26** | **0 / 0** |  |

## Fora dos blocos

### Fundação (Onda 0)

| Item | Dev (d) | QA (d) | Real (dev / QA) |
| --- | --- | --- | --- |
| Base do site com tokens e grade aplicados | 2–3 | 0,5–1 | — |
| Ícones (SVG sob demanda) | 1–2 | 0,25–0,5 | — |
| Primitivas compartilhadas (botões, títulos, skeleton, tag de campanha) | 2–4 | 0,5–1 | — |
| Placeholders no author e idioma pt/en | 0,5–1 | 0,25–0,5 | — |
| Casca global: Target, Launch, GTM, pixel e `conversion_click`, scripts dos CFs (Libras), UTM, 404 | 5–9 | 2–3 | — |
| Módulo de curso em `/scripts/` (caixa memorizada, evento de turma) | 1–2 | 0,5 | — |
| Base dos servlets de dados no portal: consulta no servidor, seletores, `Cache-Control`, filtro do dispatcher, primeira entrega pelo fluxo do `new-portal` (decisão 4) | 2–4 | 0,5–1 | — |
| Rota da CDN até o publish, `Cache-Control` nos servlets, hosts (decisões 7 e 11) | 3–5 | 1–1,5 | — |
| Indexação da busca (decisão 10) | 2–5 | 0,5–1 | — |
| **Subtotal** | **18,5–35** | **6–10** | **0 / 0** |

### Páginas (conversor e templates)

| Template (grupos do escopo do site) | Páginas | Dev (d) | QA (d) | Real (dev / QA) |
| --- | --- | --- | --- | --- |
| Fundação do conversor `tools/page-port/` | — | 3–5 | 0,5–1 | — |
| Notícias (news-article, photo-lead, press, breadcrumb) | 2.870 | 5–9 | 2–3 | — |
| Eventos e institucionais agrupados como event-detail | 1.396 | 3–6 | 1,5–2,5 | — |
| Docentes (profile, profile-sidebar, directory) | 349 | 3–5 | 1–2 | — |
| Cursos (course-detail, custom-program, program-landing) | 208 | 4–7 | 2–3 | — |
| Landings (hero-landing, com a home) | 125 | 3–6 | 1,5–2,5 | — |
| Catálogos e subhomes (course-catalog, course-category, program-hub, program-overview) | 47 | 2–4 | 1–1,5 | — |
| Guias e artigos (6 templates pequenos) | 24 | 1,5–3 | 0,5–1 | — |
| Unidades acadêmicas e busca | 5 | 1–2 | 0,5–1 | — |
| Verificação em lote e amostragem visual (~5% das páginas) | — | 2–3 | 3–5 | — |
| **Subtotal** |  | **27,5–50** | **13,5–22,5** | **0 / 0** |

### Conteúdo e ambiente

| Item | Dev (d) | QA (d) | Real (dev / QA) |
| --- | --- | --- | --- |
| Tags, configurações e árvore do site no AEM do portal (decisão 6 como recomendada) | 2–4 | 0,5–1 | — |
| Congelamento e carga do delta | 1–2 | 0,5–1 | — |
| **Subtotal** | **3–6** | **1–2** | **0 / 0** |

### Corte

| Item | Dev (d) | QA (d) | Real (dev / QA) |
| --- | --- | --- | --- |
| Redirects: 389 + 257 da EE, vanity e caminho longo `/content/insper-portal/*.html` | 2–4 | 1–2 | — |
| SEO: metadados, canonical, `og:`, `hreflang`, `noindex`, sitemap, robots | 2–3 | 1–1,5 | — |
| Performance e acessibilidade nos templates | 2–4 | 1–2 | — |
| Go-live, smoke e hypercare | 4–8 | 2–3 | — |
| **Subtotal** | **10–19** | **5–8,5** | **0 / 0** |

## Total

<!-- marco: Primeiro marco, notícias no EDS (2.870 páginas, 57% do site, com convivência por caminho) :: Fundação (Onda 0) | header | footer | share | breadcrumb | news | embed | fragment | cookie-consent | Fundação do conversor | Notícias | Redirects -->
<!-- totais:inicio -->
| Frente | Dev (d) | QA (d) | Realizado (dev / QA) |
| --- | --- | --- | --- |
| Blocos | 105–172,25 | 38,5–52 | 0,5 / 0 |
| Fundação (Onda 0) | 18,5–35 | 6–10 | 0 / 0 |
| Páginas (conversor e templates) | 27,5–50 | 13,5–22,5 | 0 / 0 |
| Conteúdo e ambiente | 3–6 | 1–2 | 0 / 0 |
| Corte | 10–19 | 5–8,5 | 0 / 0 |
| **Restante** | **164–282,25** | **64–95** | **0,5 / 0** |

- **Dev restante:** 164–282,25 dias úteis, ou 7,8–13,4 meses com 1 dev; centro em 223 dias, ~10,6 meses.
- **QA restante:** 64–95 dias, 33,7–39,0% da carga do dev, em esteira: só pesa no fim, +1 semana.
- **Até a aprovação**, com 2,5–5,0 semanas de QA do cliente depois da última entrega: 8,6–14,9 meses.
- **Primeiro marco, notícias no EDS (2.870 páginas, 57% do site, com convivência por caminho):** 50,75–89,25 dias de dev, 2,4–4,2 meses.
<!-- totais:fim -->

O dev é o caminho crítico. O QA testa o item anterior enquanto o dev faz o próximo. O que
pode encurtar, e não está na conta: o dev conduzir 2 ou 3 sessões de agente em paralelo nos
blocos simples e nos templates pequenos.

## O que mexe na faixa

1. **De onde vem o corpo da notícia.** Lido no browser, mesmo por servlet, ele deixa o texto
   de 2.870 páginas fora do HTML, o que pesa no SEO e depende da rota até o publish. Levado
   para a página, o conversor precisa ler os CFs. A diferença é de ±5 dias, e a decisão vem antes do bloco
   `news`.
2. **Template visual não é template do AEM.** O inventário de um pacote da árvore `pt`
   inteira fecha a parte de páginas.
3. **Decisão 6.** Instalar as páginas noutro author que não o do portal exige migrar o DAM:
   +10–20 dias de dev.
4. **Fora das sitemaps:** as páginas em inglês e as que não estão nas sitemaps não foram
   contadas.
5. **Busca e indexação** (decisões 5 e 10).
6. **Corte das notícias sem conferência visual** na análise da Adobe.
7. **Vazão do QA do cliente:** é ela que define a data de aprovação.
8. **Decisões do dev:** 400–600 no projeto, e todas passam por ele.
9. **Fluxo de entrega do `new-portal`:** cada servlet novo passa por MR, release e Cloud
   Manager. A fila de lá pode atrasar a verificação do bloco no dev, e não está na conta.

## Origem dos números

- A base é o `topics`, medido de ponta a ponta. As faixas por tier vêm daí, somado o que ele
  não teve; os portes de 13/11/2026 e os protótipos de `news-list` e `course-banner` deram as
  razões de linhas.
- Reavaliação de 04/12/2026, com:
  - as variantes e o volume de páginas do [escopo do site](escopo-do-site.md);
  - as decisões 6 a 11 do [mapa de fluxos](fluxos-e-estruturas.md) como itens da fundação;
  - o custo de planejamento do catálogo de testes portados.
- Decisão de 04/12/2026 ([ADR 0005](../adr/0005-dados-do-backend-por-servlet-no-portal.md)):
  dados do backend por servlet no publish do portal. Somou a base dos servlets na fundação e
  0,5–1 dia de dev (0,25 de QA) a cada bloco que troca persisted query por servlet novo. O
  `course-banner` já contava com o servlet da decisão 8, e `events` e `search` reaproveitam
  servlets que já existem.
- O QA do cliente usa a mediana medida no board do projeto: ~12 dias úteis por entrega.
