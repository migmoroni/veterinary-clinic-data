# Taxonomias Compartilhadas

Esta é a base oficial única das classificações usadas pelos objetos de
`knowledge/` e `knowledge-test/`. Cada domínio conserva sua árvore `taxonomies/`.
Manifestos, resumos, páginas Markdown e mídias pertencem à própria classificação.
O registro de seções compartilhado fica em `_standards/sections.json`.

- Life: taxonomia descritiva biological, nível terminal breeds e vocabulários auxiliares.
- Substance: conceitos descritivos MeSH e ChEBI, com códigos, edições e relações explícitas.
- Conditions: MeSH descritivo e classificações contextualizadas. O perfil MeSH
  e a identidade por código são compartilhados com substance.
- Produtos e organizações: vocabulários de seus domínios; produtos também
  possuem conceitos regulatórios descritivos.

Uma validação lê esta base e exatamente um editorial. Autoridades e localidades
referenciadas são objetos fornecidos pelo editorial escolhido. IDs duplicados
falham; documentos e mídia são lidos no local original, sem cópia intermediária.

```bash
mise run knowledge:check -- --root knowledge --mode authoring
mise run knowledge:check -- --root knowledge-test --mode authoring
```

Alterações aqui devem passar nas duas composições. As páginas preservam suas
fontes e seu estado editorial; sua inclusão nesta base não constitui nova revisão
factual externa. Veja [composição](../docs/source-composition.md) e
[autoria](../knowledge-authoring.md).
