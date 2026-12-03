# ADR 006 — Definições Biológicas E Objetos De Life

Status: adotado.

## Decisão

`life.taxon` define o registro taxonômico em `taxonomies/biological/`: identidade,
nome científico, rank, status, pai ou nome aceito e fonte.
`life.animal` e `life.breed` são objetos em `editorial/`. Animais usam `taxonId`;
raças e variedades usam `classificationId` do nível terminal `breeds`, definido
por `life.breed-classification` e relacionado ao táxon científico por `taxonId`.
Variedades referenciam seu pai com a mesma classificação.

Porte, conformação craniana e condição racial são classificações em vocabulários.
Os objetos selecionam conceitos por ID. Não há animais editoriais que representem
apenas agrupamentos por características.

## Consequências

Classificação biológica e características possuem responsabilidades distintas.
Pastas não estabelecem relação. Objetos preservam identidade ao reorganizar a
autoria; referências e dependências continuam verificáveis.

Contrato: [life-contract.md](../../../life-contract.md).
