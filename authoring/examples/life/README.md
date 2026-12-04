# Modelos De Life

`knowledge-taxonomies/` demonstra definições biológicas em `taxonomies/biological/`;
`knowledge/` contém objetos `life.entry` em `editorial/`. Nomes e fontes são sintéticos.

Copie a pasta do perfil, crie ID estável e preencha fatos conhecidos.
Os dois táxons demonstram resumo e documentos próprios em português e inglês.
Ao preparar uma coleção, inclua as duas pastas irmãs e o registro
`knowledge-taxonomies/_standards/sections.json`.
Veja os modelos de [objeto editorial](../../models/life-entry.md) e
[táxon descritivo](../../models/life-taxon.md).

Todo objeto declara `classification: {id, profile}`. Um destino `life.taxon`
pode estar em qualquer rank científico e ter descendentes. O nível geral
`breeds` usa `life.breed-classification` e aponta ao táxon científico por
`taxonId`. Uma variação editorial pode declarar `parentEntryId` de outro objeto
da mesma classificação. Sinônimos são definições `life.taxon` em taxonomies e
usam `acceptedNameUsageID`.

A organização das pastas é livre, sem inferir relações ou copiar definições
para o objeto. Consulte [life-contract.md](../../../docs/life-contract.md).
