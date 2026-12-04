# Autoria Do Nível Geral De Raças

Cada espécie/subespécie com raças no catálogo tem uma definição geral
`life.breed-classification` em `taxonomies/biological/<táxon>/breeds/`.
Esse nível explica o conceito de raça, seu contexto e os critérios do catálogo.
Ele tem ID, resumo, página e recursos próprios. Raças individuais e variedades
ficam em `life/editorial/`, cada uma como um objeto `life.entry`.

1. Copie o [exemplo breeds](../examples/life/knowledge-taxonomies/biomedical/life/taxonomies/biological/example/species/breeds/),
   incluindo `_entity.json` e `_content/`.
2. Crie um ID estável. Use `profile: life.breed-classification`, `schemaVersion: 1`
   e `data.taxonId` apontando à espécie/subespécie científica. Consulte antes se
   já existe uma definição para esse táxon: só há uma por fonte.
3. Preencha nomes, aliases, resumo e texto nos idiomas conhecidos. Declare os
   documentos no envelope, com `description` e fontes quando utilizadas.
   Use `draft` enquanto estiver em elaboração.
4. Nos objetos de raças e variedades, preencha `data.classification` com esse
   ID e `profile: life.breed-classification`. O táxon científico é alcançado por essa referência, sem repetição na raça.
   Uma variação com pai conhecido declara `parentEntryId` de objeto da mesma classificação.
5. Valide a raiz. Publicação exige nome e página revisada no locale, além da
   classificação e de seus ancestrais completos na seleção. Não exige incluir
   todos os objetos de raças para publicar a definição geral.

Estrutura dos dados de um nível e de um objeto:

```json
{"profile": "life.breed-classification", "data": {"taxonId": "taxon-id"}}
```

```json
{"profile": "life.entry", "data": {"classification": {"id": "breeds-id", "profile": "life.breed-classification"}}}
```

Os trechos mostram somente os campos relevantes; o manifesto completo inclui
o envelope comum. O nível não recebe `scientificName` nem `taxonRank`: é uma
extensão classificatória do catálogo, e não um rank científico. Não crie subpastas
taxonômicas para raças individuais nem listas inversas de raças no manifesto.
Organize os objetos livremente em editorial e mantenha seus vínculos por ID.

Contrato: [life](../../docs/life-contract.md) e
[taxonomias descritivas](../../docs/descriptive-taxonomies.md).
