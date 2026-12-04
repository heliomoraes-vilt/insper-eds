# Armadilhas do porte de páginas

## Insumos

- **O backup tem dado pessoal**: e-mails em `cq:lastReplicatedBy` e `jcr:*By`, nomes em
  caminhos de CF de docentes, contatos em textos. O zip e a pasta extraída ficam no
  scratchpad. Para o repo vão só contagens, nomes de campo e fixtures sanitizadas
  (`conversor.md`). Nos relatórios ao dev, citar páginas pelo caminho, nunca autores.
- **Caminhos longos no Windows**: páginas de curso passam de 260 caracteres. O `os.walk`
  do Python **pula a pasta em silêncio**, e o `open` falha. O `inventario.py` lê o zip
  direto, sem extrair, e usa o prefixo `\\?\` numa pasta extraída; código novo que ler o
  backup faz o mesmo (no Node, `fs` aceita caminhos longos, mas `unzip` e ferramentas do
  Git Bash podem não aceitar).
- **Git Bash reescreve caminhos JCR**: um argumento como `/content/insper-portal/pt` vira
  `C:/Program Files/Git/content/...` antes de chegar ao Python, e o inventário lê zero
  páginas sem erro. Rodar com `MSYS_NO_PATHCONV=1` e passar o zip com caminho do Windows.
- **Encoding**: o `.content.xml` é UTF-8. Um terminal que mostra `�` não indica arquivo
  corrompido; ler com `encoding='utf-8'` e rodar o Python com `-X utf8`.
- **Cobertura no checkout errado**: rodar `--blocks` contra uma worktree no
  `origin/main` atualizado. No checkout principal numa branch antiga, blocos já
  mergeados aparecem como `FALTA`.

## Instalação

- **Filtro que apaga**: um `<filter root>` largo (`/content/insper-eds`) em modo
  `replace` apaga tudo o que não está no pacote, inclusive a `index` e páginas de teste.
  Um root por página ou pela pasta do template; mostrar ao dev a lista de roots antes.
- **Reinstalar apaga edições da UE**: o pacote substitui a página inteira. Depois que um
  autor editar uma página portada no dev, reconverter e reinstalar aquela página perde a
  edição. Decidir com o dev, na entrevista, quando a conversão para de rodar sobre
  páginas já editadas (ex.: só páginas sem `cq:lastModified` posterior à instalação).
- **Instalar não publica**: a página instalada fica no author; publicar no `aem.live` é
  outra decisão do dev.

## Dependências de ambiente

- **DAM e Content Fragments estão no AEM do portal** (`p120653`). Enquanto as páginas
  forem instaladas em outro author, como o `p34812` do `fstab.yaml` (decisão 6 da
  arquitetura), uma imagem ou um CF que não existe no destino renderiza vazio sem erro.
  Listar no mapa e verificar no dev com `fetch` do caminho antes de instalar páginas.
- **`modelFields` de nós antigos**: o author gera células pelo `modelFields` gravado no
  nó (skill irmã, `armadilhas.md`). O conversor grava o do model atual; se o model do
  bloco mudar depois, as páginas convertidas ficam com o antigo até serem reconvertidas
  ou editadas na UE.
