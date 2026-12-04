# ADR 002 — Organização Editorial Livre

Status: adotado.

## Decisão

Em todos os domínios, `editorial/` contém os objetos e `taxonomies/` contém
as classificações. Os objetos declaram suas classificações por ID. Pastas são
organização de autoria; não determinam relações, identidade ou significado.

Life usa a hierarquia biológica como convenção para localizar seus objetos.
Os níveis classificatórios são definidos em `taxonomies/biological/`. Objetos
`life.entry` apontam por `classification: {id, profile}` a qualquer rank
científico ou ao nível terminal descritivo `breeds`. Não existe manifesto editorial para
representar apenas um nível classificatório.

## Consequências

O autor pode reorganizar pastas sem editar relações. Validação verifica as
raízes de responsabilidade, IDs, perfis, ranks, ciclos e seleções. Não exige
concordância de parentesco com ancestral de diretório.

Contrato: [life-contract.md](../../../life-contract.md).
