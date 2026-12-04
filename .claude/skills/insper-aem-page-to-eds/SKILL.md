---
name: insper-aem-page-to-eds
description: Conduz o porte das páginas de um template do portal Insper (AEM SPA) para páginas EDS xwalk no insper-eds, montadas só com blocos já portados, a partir do pacote de conteúdo do AEM, na ordem combinada das skills do Matt Pocock (grilling e domain-modeling → /to-spec → /to-tickets → /implement com tdd → code-review → pr), com os testes de página do portal portados como contrato, o fluxo e os metadados do template tirados do mapa de fluxos, e a referência medida em PROD. Planeja no Opus e executa no Sonnet. Usar quando o dev pedir para portar, migrar ou recriar páginas, uma árvore de páginas ou um template do portal no EDS, ou converter um backup de conteúdo do AEM em páginas EDS.
model: opus
---

# insper-aem-page-to-eds

Porta **páginas**, um template por vez, do `/content/insper-portal` para o site EDS. A
irmã [insper-aem-to-eds](../insper-aem-to-eds/SKILL.md) porta os **blocos**; esta skill
só monta páginas com blocos que já existem. O produto é um **conversor** versionado no
insper-eds (`tools/page-port/`) que lê o pacote de conteúdo do portal e gera um pacote de
conteúdo EDS. Nos **portões** (`/to-spec`, `/to-tickets`, `/implement`) ela para e indica o
comando, porque só o dev dispara essas skills.

O **inventário** `docs/migracao/inventario-componentes.md` diz quais blocos estão
portados (✅). O **mapa** `docs/migracao/fluxos-e-estruturas.md` diz o que o portal faz em
volta das páginas. O **escopo do site** `docs/migracao/escopo-do-site.md` agrupa as 5.024
páginas em 26 templates visuais: serve para escolher o template e conferir a contagem do
relatório, não como template do AEM.

## Ordem de execução e modelos

Combinada com o dev em 04/12/2026. Cada etapa só começa quando a anterior fechou.

| # | Etapa | Skill ou comando | Quem dispara | Modelo | Produto |
|---|---|---|---|---|---|
| 1 | Insumos e inventário | `scripts/inventario.py` | agente | Opus | páginas, componentes e propriedades do template; faixa do template |
| 2 | Cobertura de blocos | `inventario.py --inventario` | agente | Opus | todos ✅, ou relatório e parada |
| 3 | Fluxo e metadados | `references/fluxo-da-pagina.md` | agente | Opus | seção Fluxo e metadados do `mapa.md` |
| 4 | Catálogo de testes de página | `references/testes-de-pagina.md` | agente | Opus | `testes-portados.md`, faixa revista |
| 5 | Referência medida | Claude in Chrome | agente | Opus | screenshots 1440 e 375px, cenários `R` |
| 6 | Mapa e receita | `references/receita-e-mapa.md` | agente | Opus | `mapa.md` completo |
| 7 | Entrevista | `grilling` + `domain-modeling`; `/wayfinder` se houver neblina | agente; `/wayfinder` é do dev | Opus | decisões, `GLOSSARY.md`, ADR da receita |
| 8 | Spec | `/to-spec` | dev (portão) | Opus | `spec.md` |
| 9 | Tickets | `/to-tickets` | dev (portão) | Opus | `issues/NN-*.md` |
| 10 | Implementação | `/implement` → agente `porte-executor`, com `tdd` | dev (portão), um ticket por vez | **Sonnet** | conversor com os cenários do ticket green |
| 11 | Revisão e commit | `code-review` | agente | Opus | commit na branch |
| 12 | Pacote, instalação e verificação | `references/conversor.md` | agente; instalar é do dev | Opus | páginas verificadas no dev |
| 13 | PR e entrega | `pr`; push com o ok do dev | agente | Opus | PR com evidência, estimativa |
| — | Relatório final | `inventario.py --relatorio`, depois `report.mjs` | agente | Opus | `relatorio.md` |
| — | Bug numa página convertida | `diagnosing-bugs` | agente | Opus | teste red que reproduz o bug |

**Planejar e especificar é do Opus 5.5; executar é do Sonnet 5.5.** O `model: opus` desta
skill vale no turno em que o dev a dispara com `/insper-aem-page-to-eds`. Se a sessão
estiver em outro modelo, avisar o dev antes da etapa 1. A etapa 10 roda no agente
`.claude/agents/porte-executor.md` (`model: sonnet`): a sessão do porte não escreve o
código do conversor, só confere, revisa e commita.

## Regra de preenchimento

Cada valor de uma página do portal cai em uma casa, decidida por componente e propriedade
no **mapa** do template ([references/receita-e-mapa.md](references/receita-e-mapa.md)):

- **Campo:** o model do bloco tem campo para ele → o conversor grava o valor no nó.
- **Fixo no bloco (hardcoded):** o bloco não tem campo, e o valor é o mesmo em todas as
  páginas do template e igual ao que o bloco já renderiza → nada a gravar.
- **Falta campo:** o bloco não tem campo e o valor muda de página para página, ou difere
  do que o bloco renderiza. Isto bloqueia o template: pedir ao dev a Fase 2 (autoria) do
  bloco na skill irmã, ou, se o valor for igual em todas as páginas, fixá-lo no bloco.

Prioridade, como nos blocos: visual → lógica e Content Fragments → imagens →
placeholders. Uma página está portada quando renderiza no dev igual a PROD.

## Antes de tudo

1. **Sessão no insper-eds**, com uma worktree no `origin/main` atualizado (o checkout
   principal pode estar numa branch antiga e esconder blocos já mergeados).
2. **Insumos**, numa pasta nova e vazia do scratchpad, nunca no repo:
   - o pacote de conteúdo do portal com a árvore a portar (ex.: `Backup_EE_<data>.zip`,
     filtro `/content/insper-portal/pt/cursos/educacao-executiva`). O pacote de
     referência `Referencia_Porte_EDS_031226` (descrito no mapa) tem uma página de cada um
     de cinco templates: serve para a receita e a piloto, não para o lote;
   - um pacote de uma página do site EDS autorada na UE, como referência do formato de
     destino ([references/formato-eds.md](references/formato-eds.md)).
3. **Inventário** com [scripts/inventario.py](scripts/inventario.py), direto no zip:

   ```bash
   MSYS_NO_PATHCONV=1 uv run --no-project python -I -X utf8 .claude/skills/insper-aem-page-to-eds/scripts/inventario.py <pacote.zip> --sob /content/insper-portal/pt/<árvore> --template <T> --blocks blocks --map .claude/skills/insper-aem-page-to-eds/scripts/mapa-componentes.json --inventario docs/migracao/inventario-componentes.md
   ```

   No Git Bash, o `MSYS_NO_PATHCONV=1` impede que `--sob` vire um caminho do Windows, e o
   zip vai com caminho do Windows. Dá páginas por template, componentes por template e,
   por propriedade, quantos valores distintos existem (`constante` = candidato a fixo no
   bloco). Só imprime contagens. Conferir a linha do template em Páginas na
   [estimativa viva](../../../docs/migracao/estimativa.md): se os templates do AEM não
   batem com o grupo visual da linha (um grupo que é vários templates, ou o contrário),
   dividir ou juntar as linhas e rodar o script de lá. Dizer ao dev a faixa do template.
4. **Todos os blocos do template portados.** Na cobertura, `FALTA blocks/<bloco>` ou
   `FALTA aprovar <bloco>` (pasta sem ✅ no inventário, como o `cards` do boilerplate) →
   gerar o **relatório** (abaixo) e parar, indicando a skill irmã para cada bloco, na
   ordem de páginas que ele destrava. `SEM MAPA` → acrescentar o tipo ao
   `mapa-componentes.json` com o bloco que o inventário dá a ele; fora do inventário,
   perguntar ao dev.
5. **Fase do template**, por `.scratch/paginas-<template>/`: sem pasta → 1; `mapa.md` ou
   `testes-portados.md` sem `spec.md` → 1 (retomar); `spec.md` sem `issues/` → 2; tickets
   abertos → 3; tudo resolvido → 4. Dizer ao dev a fase antes de agir.

## 1. Requisitos

Etapas 3 a 7, no Opus.

**a. Fluxo e metadados.** Ler o template no mapa de fluxos: propriedades de página,
variante de header e footer, SEO, redirects, dependências de dados dos blocos, se a
integração cria páginas dele, se ele é indexado e as decisões em aberto que o tocam.
Receita em [references/fluxo-da-pagina.md](references/fluxo-da-pagina.md).

**b. Catalogar os testes de página.** Achar os specs do portal que abrem páginas do
template ou testam regras de toda página dele, e transformar cada um num cenário, com
origem, esperado literal e seam, em `.scratch/paginas-<template>/testes-portados.md`. O que
é de um bloco vai para o catálogo do bloco; o que é de todo o site vai para a fundação.
Receita em [references/testes-de-pagina.md](references/testes-de-pagina.md). Pronto
quando todo teste virou cenário, encaminhamento ou descarte com motivo. Com o catálogo
pronto, rever a faixa do template pelo gatilho da estimativa e dizer ao dev a faixa nova,
se mudou.

**c. Referência.** Escolher 2 ou 3 páginas do template em PROD, de seções diferentes e sem
dado pessoal no corpo, e tirar screenshots de página inteira a 1440px e 375px no Claude in
Chrome, como em [teste-visual.md](../insper-aem-to-eds/references/teste-visual.md). A
ordem visual das seções e a presença de cada bloco entram no catálogo como cenários `R`.

**d. Mapa e receita.** Preencher `.scratch/paginas-<template>/mapa.md` com o inventário:
a receita (árvore do portal → seções e blocos EDS), a casa de cada propriedade e os
pré-requisitos de ambiente (DAM, Content Fragments, páginas de destino de links). Regras
em [references/receita-e-mapa.md](references/receita-e-mapa.md). Pronto quando nenhuma
propriedade do inventário estiver sem casa e nenhum componente estiver sem destino.

**e. Entrevistar** com `grilling` e `domain-modeling`, com o que foi lido, catalogado e
medido: receita de layout (espaçadores, grids, âncoras), casas `Falta campo`, caminhos e
links, metadados da página, páginas fora do escopo (redirects, vanity), o que fazer com
páginas já editadas na UE, as seams do catálogo uma a uma e as decisões em aberto que
tocam o template. Termos novos no `GLOSSARY.md`; a receita de cada template vira ADR em
`docs/adr/`.

**Portão:** `/to-spec`, que gera `.scratch/paginas-<template>/spec.md`.

## 2. Design

**Portão:** `/to-tickets .scratch/paginas-<template>/spec.md`. Corte sugerido em
**tracer bullets**: (01) conversor + uma página piloto, instalada no dev e comparada com
PROD; (02) todas as páginas do template; (03) a árvore (pastas, subhomes, metadados,
links internos); (04) verificação em lote de todas as páginas. Cada ticket lista os IDs do
catálogo que deixa green, e cada ID está em exatamente um ticket. O dev aprova o corte no
próprio `/to-tickets`.

## 3. Implementação

**Portão:** `/implement .scratch/paginas-<template>/issues/<NN>-*.md`, um ticket por vez,
na branch `feat/paginas-<template>`. Arquitetura, testes e pacote em
[references/conversor.md](references/conversor.md).

Antes do primeiro ticket, a sessão copia 1 ou 2 páginas do pacote para
`tools/page-port/fixtures/`, sanitizadas como manda o `conversor.md`, e confere que nenhum
dado pessoal sobrou. O executor não lê o pacote.

1. **Executar no Sonnet.** A sessão não implementa: chama o agente `porte-executor`
   (Agent tool, `subagent_type: "porte-executor"`) com o caminho do ticket, a pasta
   `.scratch/paginas-<template>/`, as fixtures e a branch. Ele roda o `tdd` em
   `tools/page-port`, um cenário de conversor por ciclo, escreve os de página instalada e
   de borda sem rodá-los, e devolve um relatório sem commitar.
2. **Conferir no Opus.** O relatório é do executor, não prova: rodar de novo
   `node --test tools/page-port` e `npm run lint`, e comparar os IDs green com os do
   ticket.
3. **Revisar.** `code-review` sobre o diff do ticket. O que ele apontar volta ao executor,
   com a lista, até a revisão sair limpa.
4. **Commitar** na branch, marcar os IDs de conversor com ✅ no catálogo e seguir para o
   próximo ticket.

O ticket está resolvido quando os IDs de conversor dele estão green,
`node --test tools/page-port` e `npm run lint` passam e, se o ticket instala páginas, os
IDs de página instalada e de borda passam com `PAGE_BASE` depois da instalação (seção 4).

## 4. Entrega

1. Gerar o pacote; o zip fica no scratchpad, fora do repo.
2. **Instalar no author é escrita num ambiente compartilhado:** só com o ok do dev, que
   instala pelo Package Manager. Antes, mostrar o filtro do pacote e a lista de páginas
   que ele substitui ([references/armadilhas.md](references/armadilhas.md)).
3. Verificar no dev:
   - todas as páginas respondem 200 e todos os blocos carregam (script em lote,
     `conversor.md`);
   - `PAGE_BASE=<base> npx playwright test test/e2e/paginas-<template>.spec.js`, com a
     base do `aem up` ou do preview da branch, e os IDs green marcados com ✅;
   - as páginas da referência ficam iguais a PROD a 1440 e 375px.
4. PR com a skill `pr`: receita, mapa resumido, contagem de páginas, catálogo com os IDs
   green, screenshots antes (PROD) e depois (dev), e o resumo do relatório. Push e merge só
   com o ok do dev.
5. **Registrar na estimativa**, no mesmo PR: o Real da linha do template, confirmado pelo
   dev e pelo QA, a faixa zerada (ou o resíduo), uma linha em Medições e o fator do tier
   template, se a regra de recalibrar pedir. Depois rodar o script que o documento indica;
   os totais nunca se editam à mão.

## Relatório final (sempre)

Toda execução termina gerando `.scratch/paginas-<template>/relatorio.md` e enviando-o ao
dev, inclusive quando a skill para antes da conversão: todas as páginas do pacote, com a
situação (portada, convertida, não portada) e, para cada não portada, o **motivo** (código
fixo) e o que a destrava. Gerado pelo `inventario.py --relatorio` antes do conversor
existir e pelo conversor depois. A execução só termina quando o total do relatório é igual
ao número de páginas do pacote. Motivos e formato em
[references/relatorio.md](references/relatorio.md).

## Armadilhas

Ler [references/armadilhas.md](references/armadilhas.md) antes de gerar o primeiro
pacote: dado pessoal no backup, caminhos longos no Windows, filtro que apaga conteúdo,
reinstalação por cima de edições da UE, DAM e CF em outro ambiente.
