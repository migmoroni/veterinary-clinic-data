# Autoria De Conceitos MeSH E ChEBI

1. Identifique o conceito na referência oficial, conferindo seu significado,
   código, edição e pais. Um resultado por nome é um candidato à revisão.
2. Para MeSH, busque primeiro o código nos domínios substance e conditions.
   Se já existir, reutilize seu ID. Crie uma pasta legível sob `biomedical/substance/taxonomies/mesh/` ou `chebi/`.
   Organize por uma cadeia de pais; os outros vínculos permanecem no manifesto.
3. Defina um ID estável e o perfil `knowledge.mesh-concept` ou
   `substance.chebi-class`. Preencha `data.code`, `version` e `sourceId`.
4. Em MeSH, declare `broaderIds` e, se necessário, `treeNumbers`. Em ChEBI,
   declare `kind` (chemicalClass/role), `parentIds` e `roleIds` quando conhecidos.
   O ID oficial e o interno não são nomes de pasta nem números de posição.
5. Cadastre os pais/papéis referenciados no mesmo acervo e na mesma edição.
   Não duplique um conceito para acomodar outro caminho de navegação.
6. Escreva nomes, resumo opcional e `_content/<locale>.md`. Registre documentos,
   fontes e recursos no envelope comum. Traduções desconhecidas ficam ausentes;
   páginas sem revisão ficam draft. Description é obrigatória na publicação.

O objeto substância permanece em `editorial/`. Em data.classifications, informe:

```json
{
  "conceptId": "mesh-d000871",
  "relation": "classifiedAs",
  "sourceId": "mesh-classification"
}
```

Para ChEBI, use isA para classe química e hasRole para papel. A fonte da
atribuição pertence ao objeto. O código/edição já estão no conceito e não se
repetem nessa referência. Não atribua à forma hidratada ou ao sal as classes da
base por inferência. Consulte sua definição própria.

Autoria: `mise run knowledge:check -- --root knowledge --mode authoring`.
Publicação exige nome, página reviewed no locale e seleção com todos os
conceitos/pais/papéis referenciados. Veja o [contrato completo](../../docs/substance-taxonomies.md)
e os [exemplos](../examples/substances/README.md).
