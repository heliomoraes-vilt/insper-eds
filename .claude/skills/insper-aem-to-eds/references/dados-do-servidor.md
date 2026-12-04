# Dados do backend: servlet no publish do portal

No AEM SPA, muita coisa chega pronta no `model.json` porque o Sling Model chama um
service no servidor: token de API externa, Content Fragment resolvido, consulta ao
JCR. Outra parte o React busca no browser, por persisted query GraphQL. No EDS não há
renderização no servidor, então o bloco busca esses dados no browser, sempre de um
**servlet no publish do portal**. O AEM do portal continua no ar e serve os dois sites
([ADR 0005](../../../../docs/adr/0005-dados-do-backend-por-servlet-no-portal.md)). Persisted
query lida pelo bloco fica descartada: o servlet roda a consulta ou o service no servidor
e devolve só o que o bloco usa. **Segredos nunca vão para o browser.**

## Padrão validado (instagram-timeline)

1. **Servlet GET fino no AEM**, que só repassa o service existente. O backend
   (service, mapper, cache, fallback, renovação de token) fica intacto.
   - `@SlingServletPathsStrict(paths = "/bin/insper/<recurso>", selectors = {"pt","en"}, extensions = "json", methods = "GET")`
   - Idioma (ou outra variação) como **seletor**, não query string: query string
     fura o cache do dispatcher/CDN.
   - `Cache-Control` alinhado ao TTL do service, e TTL curto quando a resposta vier vazia.
   - Resposta `{ "<itens>": [...] }` com a mesma forma do DTO que o Sling Model expunha.
   - Pendências de infra: liberar o path no filtro do dispatcher e rotear no CDN do
     domínio (como `/bin/search/proxy`).
2. **Campo `source` no model do bloco**, com o caminho do servlet como padrão
   (`/bin/insper/<recurso>`). O bloco pede `${source}.${lang}.json`. Assim o preview
   local aponta para `test/fixtures/<recurso>` sem código de teste no bloco — mesmo
   padrão do `partner-catalog`.
3. **Falha = mesmo comportamento do original.** Se o original some quando faltam dados,
   o bloco remove o wrapper em qualquer falha (status não-2xx, rede, JSON inválido,
   forma inesperada). Testar cada uma com `fetch` simulado.
4. Idioma: `inferLanguageFromURL` do portal (segmento `/pt/` ou `/en/` no path), com
   `pt` como padrão.

## Onde fica o servlet

O servlet é código do **portal** (new-portal), não do repo EDS. Escrevê-lo como
proposta em `.docs-internos/eds-port-poc/blocks/<bloco>/server/` e **compilar** contra
o classpath real para não entregar Java quebrado:

```bash
M=~/.m2/repository
CP="modules/bundle/target/classes;<aem-sdk-api da versão do pom.xml>;\
$M/org/jetbrains/annotations/18.0.0/annotations-18.0.0.jar;\
$M/org/apache/sling/org.apache.sling.servlets.annotations/1.2.6/org.apache.sling.servlets.annotations-1.2.6.jar;\
$M/org/osgi/org.osgi.service.component.annotations/1.5.0/org.osgi.service.component.annotations-1.5.0.jar"
javac --release 11 -proc:none -d <scratchpad> -cp "$CP" <Servlet.java>
```

(caminhos com `cygpath -w` no Windows; versão do SDK em `<aem.sdk.api>` do `pom.xml`;
o `maven-dependency-plugin` não está em cache offline). Compilar não é rodar: dizer
"compila, não rodou no AEM".

Com a proposta aprovada pelo dev, o servlet vira tarefa no `new-portal` e segue o fluxo
de lá (MR para develop e release, deploy pelo Cloud Manager), fora do PR do bloco. O bloco
só fecha a verificação no dev depois do deploy do servlet no ambiente que o site EDS usa.
Registrar o tempo do servlet à parte no `medicao.md` e no Real da estimativa.

## Blocos que vão precisar disso

Antes de desenhar um servlet novo, procurar no portal um que já sirva os dados:
`/bin/events` (`events`), `/bin/search*` (`search`, `course-search`, `newsList`) e o do
Instagram já existem.

- **GraphQL → servlet novo:** `knowledge`, `discipline-accordion`, `price-table`,
  `webinar`, `genio`, `news` e `course-banner`. A caixa do curso usa o servlet da
  decisão 8, que devolve a caixa pronta. A persisted query que o React chama, listada em
  `docs/migracao/fluxos-e-estruturas.md` (seção "Dados que o browser busca"), diz o que o
  servlet precisa devolver.
- **Sem contrato de dados:** `teacher`, `instructors` e `header`. O Sling Model monta os
  dados no servidor, então começar pela leitura do model e do service antes de desenhar
  o bloco.
