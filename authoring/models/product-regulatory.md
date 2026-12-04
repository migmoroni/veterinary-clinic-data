# Autoria Regulatória De Produtos

As condições regulatórias são descritas em products. Escolha um conceito em
catalog/products/taxonomies/regulatory e confirme na fonte do produto qual é sua
aplicação. A classificação química do ingrediente não estabelece essa aplicação.

## Criar Um Conceito

1. Use um sistema já cadastrado ou defina outro namespace estável fundamentado
   em referência identificável. Cada sistema tem edição, autoridade, tipo e
   cobertura de jurisdições consistentes.
2. Crie uma pasta com _entity.json sob products/taxonomies/regulatory. Use o
   perfil catalog.regulatory-concept e ID global estável.
3. Preserve código oficial quando existente. Para uma chave editorial própria,
   declare codeOrigin local. Documente a distinção na fonte.
4. Defina authorityId, jurisdictionIds, sourceId e assignmentMode. A organização
   das pastas é livre; broaderIds declara a relação quando ela existe na fonte.
5. Escreva _content/<locale>.md com description e references. Pode permanecer
   draft e sem traduções. Publicação exige revisão no idioma solicitado.

Não é necessário criar um conceito novo para cada produto. Definições e páginas
são compartilhadas por referência. A fonte que define o conceito e a fonte que
comprova a aplicação a um produto têm responsabilidades diferentes.

## Registrar Uma Atribuição

Em data.regulatory do produto medicinal, indique:

```json
{
  "conceptId": "reg-eu-ema-prescription",
  "jurisdictionId": "pt",
  "authorityId": "authority-dgav",
  "asOf": "2026-12-03",
  "sourceId": "product-information",
  "scope": {
    "level": "presentations",
    "presentationIds": ["box-10-tablets"]
  }
}
```

product-information deve existir nas sources desse produto e sustentar o escopo
declarado. Produto inteiro usa scope com level product, sem presentationIds.
Se a informação for desconhecida, omita o vínculo. Para o teste, use fonte
claramente identificada como demonstrativa, nunca uma autorização inventada
apresentada como real.

validFrom e validUntil só aparecem quando conhecidos. asOf é a data da
verificação, não o início da vigência. authorizationId é opcional e resolve em
data.authorizations/id do próprio produto; a autoridade, jurisdição e escopo
precisam ser compatíveis. notes pode explicar limites e contexto, com texto
localizado; não é uma expressão que o app executa.

Um conceito presentationSummary descreve a existência de diferenças entre
apresentações. Atribua-o ao produto e declare separadamente os detalhes conhecidos.
Não use esse resumo como status de uma embalagem. Apresentações desconhecidas
continuam sem conclusão regulatória.

Exemplos completos de teste:

- [Drontal Plus](../../knowledge-test/catalog/products/editorial/medications/antiparasitics/drontal-plus/_entity.json): apresentações com condições demonstrativas diferentes.
- [Synulox 50 mg](../../knowledge-test/catalog/products/editorial/medications/antibiotics/synulox-50-mg/_entity.json): vínculo a uma autorização local de teste.
- [Conceito EMA](../../knowledge-taxonomies/catalog/products/taxonomies/regulatory/eu-ema/prescription/_entity.json): código oficial, fonte, autoridade e páginas.

Verifique com `mise run check:product-regulatory`, `mise run check:corpus` e
`mise run check:publication`. O [contrato](../../docs/product-regulatory.md)
define cobertura, integridade e limites de interpretação.
