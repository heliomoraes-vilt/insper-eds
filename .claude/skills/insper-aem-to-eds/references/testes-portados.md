# Testes portados: os testes do original viram o contrato do bloco

Os testes do componente no `new-portal` são a descrição mais precisa do que ele faz. Portados
para as seams do EDS, eles dizem ao bloco o que "igual" significa em asserções que passam
ou falham. O produto é o **catálogo** `.scratch/porte-<bloco>/testes-portados.md`: um
cenário por linha, com a origem e o valor esperado. Os testes do EDS nascem dele, um por
ciclo do `tdd`, nunca todos de uma vez.

## 1. Achar os testes do componente

| Fonte | Onde, no `new-portal` | Como achar os do componente |
| --- | --- | --- |
| Playwright E2E e visual | `tests/playwright-js/tests/**/*.spec.js` (E2E na raiz, visual em `visual/`); seletores em `helpers/selectors.js`, fixtures em `helpers/*Fixtures.js`, harness React em `harness/` | em `selectors.js`, as constantes ficam sob um comentário com o nome da funcionalidade e a tarefa, não o do componente (`carouselinstructors` → `// Carrossel Pessoas (54703)`, `PEOPLE_*`). Achar o atributo ou a classe do `.tsx` ali e procurar as constantes em todos os specs, recursivamente. O nome do spec traz o número da tarefa (`ee-voucher-56804`) |
| Jest | `modules/frontend/src/components/<Componente>/**/*.test.*` e os `utils/**/*.test.*` dos utils que o componente importa | os imports levantados na leitura do original |
| JUnit | `modules/bundle/src/test/java/**/<Model>Test.java` e os testes dos services que o model chama | nome da classe do model e dos services (`graphify path` quando houver grafo) |
| Critérios de aceite | ids `AC-NN` e números de tarefa nos nomes dos testes; `specs/` do `new-portal` quando a tarefa tiver spec | — |

Pronto quando cada teste que exercita o componente estiver listado com `arquivo:linha`.

## 2. Catalogar os cenários

Uma linha por **cenário** (comportamento observável), não por arquivo:

| ID | Cenário | Origem | Esperado | Seam no EDS | Ticket |
| --- | --- | --- | --- | --- | --- |
| T01 | renderiza exatamente 4 cards, cada um abre o post em nova aba | `timeline-instagram.spec.js:34` (AC-05) | 4 `a[target=_blank][rel~=noopener]` | Playwright, fixture padrão | 01 |

- **Esperado é literal:** contagem, texto, atributo ou medida copiados do teste original ou
  da `referencia.md`. Nunca recalcular como o código faz: o `tdd` chama isso de teste
  tautológico.
- **IDs:** `T` para cenário vindo de um teste do original; `R` para medida da
  `referencia.md` que nenhum teste cobre; `C` para comportamento lido no código do original
  e sem teste. O original faz mais do que os testes dele cobrem, e os `C` fecham essa
  lacuna.

Cada origem tem a sua seam:

| Teste no portal | Seam no EDS |
| --- | --- |
| Playwright E2E contra uma página do Stage | Playwright em `test/e2e/<bloco>.spec.js` contra a fixture do bloco em `test/eds-port.html`: mesmas asserções, com os seletores trocados pelo DOM do bloco |
| Playwright visual (`toHaveScreenshot`) | o snapshot não vem (outro renderer): vira asserção de estilo computado e de caixa com os números da `referencia.md` |
| Jest de componente (render com props → DOM) | uma fixture por combinação de props, no contrato do model (linhas de campo, depois uma linha por item), com a mesma asserção em Playwright |
| Jest de util pura | `node --test` sobre o helper em `/scripts/`, com a mesma tabela de entradas e saídas |
| JUnit de regra que vai para o browser | `node --test`, com os mesmos casos |
| JUnit de regra que fica no servidor (servlet, decisão 8 da arquitetura) | o teste fica no AEM; a resposta esperada vira fixture JSON em `test/fixtures/` e o bloco é testado com ela, inclusive nas falhas (`page.route`) |
| Spec de diálogo (`dialog-*.spec.js`) | Fase 2: fixture com os campos do model e asserção do efeito de cada campo |
| Spec de analytics (`ga4-*.spec.js`) | asserção sobre `window.dataLayer`, pelo helper global de `conversion_click` |

**Descarte só com motivo**, escrito na coluna Seam: o teste exercita o SPA (`model.json`,
`MapTo`, `RouteHelper`), a UI do author, ou um dado de ambiente sem equivalente no EDS.

Pronto quando todo teste da etapa 1 virou cenário ou descarte com motivo, e todo cenário
tem esperado literal e seam.

## 3. Do catálogo ao bloco

- **Entrevista:** as seams do catálogo são confirmadas com o dev, como o `tdd` exige.
- **`/to-tickets`:** cada ticket lista os IDs que ele deixa green, e cada ID está em
  exatamente um ticket.
- **`/implement`:** o `porte-executor` pega um ID por ciclo: escreve o teste red com a
  origem num comentário (`// T03 ← tests/playwright-js/tests/x.spec.js:42`), depois o
  código mínimo, depois o green.
- **Ticket resolvido:** todos os IDs dele green, e a coluna Ticket marcada com ✅.

Os testes do portal não rodam no `insper-eds` e nada é importado do `new-portal`: os valores
são copiados para o catálogo e dele para o teste.
