# Relatório de páginas não portadas

Toda execução da skill termina com ele, inclusive a que para cedo. Cobre **todas** as
páginas do pacote de origem, não só as do template em porte, e diz, para cada página não
portada, o motivo e o que a destrava.

## Onde e quem escreve

- Arquivo: `.scratch/paginas-<template>/relatorio.md` no insper-eds (versionado), enviado
  ao dev com `SendUserFile` e citado no PR.
- **Gerado, nunca escrito à mão:**
  - antes do conversor existir (Fase 1, ou parada por bloco faltando):
    `inventario.py <pacote.zip> --sob <árvore> --blocks <worktree>/blocks
    --map mapa-componentes.json --inventario docs/migracao/inventario-componentes.md
    --relatorio <arquivo>`;
  - depois: o conversor (`tools/page-port/report.mjs`) reescreve o mesmo arquivo com os
    resultados da conversão e da verificação em lote no dev.
- Só caminhos relativos de página, nomes de componente e de bloco, e contagens. Nenhum
  valor de conteúdo, autor ou caminho de CF de pessoa.

## Situações

| Situação | Quando |
|---|---|
| **Portada** | instalada no dev, 200, todos os blocos com JS 200 (e, se for página da referência, visual igual a PROD) |
| **Convertida** | está no pacote, mas não foi instalada ou ainda não foi verificada |
| **Pronta para converter** | só no relatório do inventário: todos os componentes têm bloco aprovado |
| **Não portada** | qualquer motivo abaixo |

## Motivos (código fixo, para contar e filtrar)

| Motivo | Detalhe obrigatório | O que destrava |
|---|---|---|
| `template-nao-portado` | template da página | portar o template |
| `bloco-nao-portado` | `componente → bloco`, todos da página | Fase 1 do bloco (insper-aem-to-eds) |
| `falta-campo` | `bloco.propriedade` e quantos valores distintos | Fase 2 do bloco, ou fixar no bloco se constante |
| `dependencia-ausente` | asset do DAM, CF ou tag que não existe no author do EDS | migrar o asset, o CF ou a tag |
| `fora-do-escopo` | a regra da entrevista (redirect, vanity, página de teste...), ou nó sem `cq:template` que o pacote carrega fora do filtro | decisão do dev registrada no mapa |
| `erro-conversao` | mensagem do conversor | corrigir o conversor ou o mapa |
| `falha-verificacao` | página 404, ou `<bloco>.js` 404 | ver a causa no dev |
| `nao-instalada` | nome do pacote | o dev instalar o pacote |
| `editada-na-ue` | data da última edição no dev | não reinstalar sem decisão do dev |

Uma página com mais de um motivo aparece uma vez, com o motivo que vem primeiro nesta
tabela e os outros no detalhe.

## Formato

1. Resumo: páginas por situação e por motivo, com o total igual ao número de nós
   `cq:Page` do pacote sob a árvore lida.
2. **Blocos que destravam mais páginas**: cada `componente → bloco` faltando, com quantas
   páginas ele bloqueia, em ordem decrescente. É a fila sugerida para a skill irmã.
3. Tabela das páginas não portadas: página, template, motivo, detalhe, o que destrava.
4. Páginas portadas: só a contagem no resumo, e a lista numa seção recolhida
   (`<details>`).
