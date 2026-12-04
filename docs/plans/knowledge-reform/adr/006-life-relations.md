# ADR 006 — Definições Biológicas E Objetos De Life

Status: adotado.

## Decisão

`life.taxon` define o registro taxonômico em `taxonomies/biological/`: identidade,
nome científico, rank, status, pai ou nome aceito e fonte.
`life.entry` representa todos os objetos em `editorial/`, para qualquer
grupo de seres vivos. `classification: {id, profile}` aponta a `life.taxon`
de qualquer rank ou a `life.breed-classification`, o nível terminal `breeds`
relacionado ao táxon científico por `taxonId`. O destino pode ter descendentes.
Variações editoriais podem declarar `parentEntryId` de objeto da mesma classificação.
O perfil do objeto não codifica seu reino nem sua posição classificatória.

Porte, conformação craniana e condição racial são classificações em vocabulários.
Os objetos selecionam conceitos por ID. Agrupamentos por características
são conceitos classificatórios definidos em taxonomies.

## Consequências

Classificação biológica e características possuem responsabilidades distintas.
Pastas não estabelecem relação. Objetos preservam identidade ao reorganizar a
autoria; referências e dependências continuam verificáveis.

Contrato: [life-contract.md](../../../life-contract.md).
