# Modelos De Life

`knowledge/` demonstra definições biológicas em `taxonomies/biological/` e
objetos de animal e raça em `editorial/`. Nomes e fontes são sintéticos.

Copie a pasta do perfil, crie ID estável e preencha fatos conhecidos.
Os dois táxons demonstram resumo e documentos próprios em português e inglês.
Copie também `_standards/sections.json` ao preparar uma raiz independente.
Veja o [modelo de táxon descritivo](../../models/life-taxon.md).
Animais declaram `taxonId`; raças declaram `classificationId` do nível geral
`breeds`, que aponta ao táxon científico. Variedades concretas declaram também
`parentBreedId` de objeto da mesma classificação. Sinônimos são definições `life.taxon` em taxonomies e usam
`acceptedNameUsageID`.

A organização das pastas é livre, sem inferir relações ou copiar definições
para o objeto. Consulte [life-contract.md](../../../docs/life-contract.md).
