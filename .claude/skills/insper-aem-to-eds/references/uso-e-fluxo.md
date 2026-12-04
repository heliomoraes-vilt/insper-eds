# Uso nas páginas e fluxo de dados

Duas leituras antes de medir e entrevistar: **onde e como** o componente aparece nas
páginas, e **de onde vêm** os dados dele.

## Onde e como o componente é usado

O pacote de referência do portal (`Referencia_Porte_EDS_031226`, descrito em
`docs/migracao/fluxos-e-estruturas.md`) tem home, subhomes de cursos e páginas de curso de
graduação e de educação executiva. Ele tem dado pessoal: fica numa pasta nova do
scratchpad, nunca no repo. Sem o zip na máquina, pedir ao dev; o pacote está no Package
Manager do author de PROD.

```bash
uv run --no-project python -I -X utf8 .claude/skills/insper-aem-to-eds/scripts/uso-nas-paginas.py <pacote.zip> <resourceType>
```

| Saída | O que decide |
| --- | --- |
| Por template | quais páginas o bloco destrava e quais delas servem de referência em PROD |
| Onde fica | a **forma de aplicação**: solto na coluna, numa coluna de `containergrid`, numa aba (`genericTabItem`), dentro de `anchorNavigation`, ou no slot do banner (o `structure/container` irmão da coluna). O bloco precisa funcionar em cada uma, e a fixture de cada forma entra no catálogo |
| Componentes dentro dele | itens filhos e blocos aninhados |
| Propriedades | 1 valor distinto = candidato a fixo no bloco (confirmar no código que é o padrão que o bloco já renderiza); mais de 1 = campo ou item; os valores mostrados são as opções reais de um `select` e as combinações que viram fixtures |
| Referências | CFs, tags e DAM de que o bloco depende: origem dos dados e fixtures |

O pacote cobre cinco templates. Para um componente que não está nele, usar
`scripts/find-in-prod.js` e o MCP do AEM (`read-api`), ou pedir ao dev um pacote com o
template. O `find-in-prod.js` continua valendo para conferir PROD inteiro antes de criar um
campo (`autoria.md`).

## De onde vêm os dados

O mapa `docs/migracao/fluxos-e-estruturas.md` diz o que o portal faz por baixo das páginas.
Procurar o componente em cada seção:

- **Dados que o browser busca:** endpoint, cache e o que ele vira no EDS.
- **O que o servidor calcula:** regra montada no Sling Model; seguir
  `dados-do-servidor.md` e a decisão da arquitetura que o mapa cita.
- **Peças globais:** dependência de header e footer, analytics (`conversion_click`), UTM,
  idioma ou elementos flutuantes. O bloco usa o helper global, não uma cópia.
- **Modelo de conteúdo:** campos e junções dos CFs que o bloco lê.

Uma decisão em aberto na tabela da `docs/migracao/arquitetura.md` que toca o bloco vira
pergunta na entrevista. A spec só sai quando o dev decide ou aceita a recomendação.

Pronto quando a `referencia.md` tiver a origem de cada dado do bloco, as formas de
aplicação com contagem e as decisões em aberto que o tocam.
