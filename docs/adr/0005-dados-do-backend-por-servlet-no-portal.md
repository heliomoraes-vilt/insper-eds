---
status: accepted
---

# Dados do backend por servlet no publish do portal

Decidido pelo dev em 04/12/2026. No EDS, todo dado do backend chega ao bloco por um
servlet GET no publish do AEM do portal. O AEM do portal continua no ar e serve os dois
sites: o atual e o EDS. Isso vale para o que o React lia por persisted query GraphQL
(curso, preço, disciplinas, notícia, knowledge, webinar, gênio) e para o que o Sling Model
resolvia no servidor (Content Fragments, docentes). O padrão é o do `instagram-timeline`:
um servlet fino que repassa a consulta ou o service que já existe, com o idioma como
seletor e `Cache-Control` na resposta. O bloco lê `${source}.${lang}.json`. Detalhes em
`.claude/skills/insper-aem-to-eds/references/dados-do-servidor.md`.

## Considered Options

- **Persisted query lida no browser**: põe o GraphQL do publish e o modelo dos CFs diretamente
  na frente do site público, prende o bloco à forma do modelo do CF e não tem cache hoje
  (nenhuma das 14 queries tem `Cache-Control`). Opção descartada.
- **Levar os valores para campos do bloco**, pelo conversor: duplica o dado no conteúdo do
  site EDS, e a fonte (CF, Lyceum) deixa de atualizar a página. Continua possível quando o
  valor é conteúdo da própria página, como o corpo da notícia, e a escolha é feita na
  entrevista do bloco.

## Consequences

- Servlet novo é código do `new-portal`, entregue pelo fluxo de lá (MR para develop e
  release, deploy pelo Cloud Manager), fora do PR do bloco no `insper-eds`. A estimativa
  conta o tempo dele à parte.
- Um bloco que depende de servlet novo só fecha a verificação no dev depois do deploy do
  servlet no ambiente que o site EDS usa.
- Antes de desenhar um servlet, procurar no portal um que já sirva os dados:
  `/bin/events`, `/bin/search*` e o servlet do Instagram já existem.
- Regra de negócio que hoje roda no browser sobre a resposta GraphQL pode ir para o servlet
  quando o servidor já tiver o código dela, como a caixa do curso (decisão 8).
- A decisão 4 da arquitetura fica resolvida. A decisão 7 continua aberta só na rota até o
  publish e no `Cache-Control`, agora dos servlets.
