# Testes de página: o que o portal testa na página vira o contrato do porte

Os testes de cada componente já viraram o catálogo do bloco dele
(`.scratch/porte-<bloco>/testes-portados.md`, skill irmã). Aqui entram os testes da
**página**: o contrato do template, a casca escolhida por ele, os metadados, o SEO, os
redirects, a resiliência quando falta um CF e o que acontece quando os blocos convivem
numa mesma página. O produto é o catálogo `.scratch/paginas-<template>/testes-portados.md`.
Os testes do porte nascem dele, um por ciclo do `tdd`.

As linhas `Campo` do `mapa.md` já são os testes do conversor, como diz o
[conversor.md](conversor.md). O catálogo cobre o que a página faz depois de convertida e
instalada.

## 1. Achar os testes da página

| Fonte | Onde, no `new-portal` | Como achar os do template |
| --- | --- | --- |
| Playwright de página | `tests/playwright-js/tests/**/*.spec.js` | specs que abrem uma URL do template: constantes `*_URL = ${BASE}/pt/...` e `pageUrl(sitePath)` de `helpers/aem.js`. Comparar o caminho com a árvore do inventário. Ex.: `detalhe-curso-graduacao` e `detalhe-curso-pos-graduacao` (template `cursos`), `institutional-template-ee*` (contrato do template, policy, XFs de EE), `visual/home.visual` (home) |
| Playwright transversal | idem | `appmeasurement-init`, `ga4-click-tracking-*`, `redirect-ee-404-58414`, `cf-missing-resilience-58312`, `course-default-links-57499`, `course-id-variables-57498`, `whatsapp-prefilled-message-57058`. Entram quando abrem uma página do template ou testam uma regra que vale para toda página dele |
| JUnit | `modules/bundle/src/test/java/**` | testes do model de página, do SEO, do `Filter404` e dos services que o mapa de fluxos cita para o template (`graphify path` a partir do model, quando houver grafo) |
| Regras sem teste | repo do dispatcher, `structure` do template, policies | redirects que apontam para caminhos do template, XFs de header e footer, `noindex` e canonical por template |

Specs de bloco que abrem a página do template já estão no catálogo do bloco. Confira que
estão lá; aqui só entra o que é da página.

Pronto quando cada spec que abre uma página do template, ou que testa uma regra de toda
página dele, estiver listado com `arquivo:linha`.

## 2. Catalogar os cenários

| ID | Cenário | Origem | Esperado | Seam no EDS | Ticket |
| --- | --- | --- | --- | --- | --- |
| T01 | página do template institucional de EE usa header e footer de EE | `institutional-template-ee.spec.js:50` | metadados `nav` e `footer` = variantes de EE | conversor | 01 |
| C01 | `curso-customizado-ee` não é indexada | `structure` do template | `robots` = `noindex` | conversor | 03 |

- **Esperado é literal**, copiado do teste, da regra ou da referência, nunca recalculado.
- **IDs:** `T` vem de um teste do portal; `R` de uma medida da referência de PROD que
  nenhum teste cobre (ordem visual das seções, presença de cada bloco a 1440 e 375px); `C`
  de uma regra lida no código, no dispatcher ou no template e sem teste.

Cada cenário tem uma seam, e quatro delas encaminham o cenário para fora do porte da
página:

| Seam | Quando | Como se testa |
| --- | --- | --- |
| **conversor** | o que a página tem de carregar no conteúdo: seções na ordem, blocos, metadados (`template`, variante de `nav` e `footer`, `robots`, canonical, `fragmentPath` → metadado do curso), links reescritos, tags | `node --test tools/page-port`, sobre a fixture sanitizada. O executor roda |
| **página instalada** | o que a página faz rodando: destino do CTA, variante de header renderizada, convivência entre blocos, CF ausente que esconde o banner e mantém a página | Playwright em `test/e2e/paginas-<template>.spec.js`, contra `PAGE_BASE` (`http://localhost:3000` do `aem up`, ou o preview da branch), com `test.skip(!process.env.PAGE_BASE)` para o `npm test` seguir green sem página instalada. O executor escreve o teste; a sessão roda depois que o dev instala |
| **borda** | redirect, host, 404 | Playwright `request`, sem browser: status e `location` literais. Os redirects por caminho vão para `redirects`; os presos ao host `ee` vão para a CDN (decisão 11) e ficam marcados `corte` |
| **→ bloco `<bloco>`** | o cenário é de um bloco (datas do concurso, turma escolhida, preço) | vai para o catálogo do bloco, se ainda não estiver lá |
| **→ fundação** | vale para toda página do site: analytics (`appmeasurement-init`, `ga4-*` fora de bloco), UTM, `hreflang`, 404 do site, cookies | vai para a Onda 0 da arquitetura |
| **descarte** | exercita o SPA (`model.json`, `MapTo`), a UI do author (diálogo, `cursoSelector`), a policy do editor sem equivalente na UE, ou um dado de ambiente | o motivo na coluna Seam |

Pronto quando todo teste da etapa 1 virou cenário, encaminhamento ou descarte com motivo,
e todo cenário tem esperado literal e seam.

## 3. Do catálogo ao porte

- **Entrevista:** as seams são confirmadas com o dev, inclusive cada encaminhamento para
  bloco ou fundação.
- **`/to-tickets`:** cada ticket lista os IDs que deixa green, e cada ID está em
  exatamente um ticket. Um ID de página instalada fica no ticket cujo pacote instala a
  página: o 01 para a piloto, o 04 para o lote.
- **`/implement`:** o `porte-executor` pega um ID de conversor por ciclo: teste red com a
  origem num comentário (`// T01 ← tests/playwright-js/tests/institutional-template-ee.spec.js:50`),
  código mínimo no conversor, green. Os IDs de página instalada e de borda ele escreve sem
  rodar.
- **Ticket resolvido:** IDs de conversor green no `node --test`; IDs de página instalada e
  de borda green com `PAGE_BASE` depois da instalação; coluna Ticket com ✅.

Os testes do portal não rodam no `insper-eds`, e nada é importado do `new-portal`: os
valores são copiados para o catálogo e dele para o teste.
