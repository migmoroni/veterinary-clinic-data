# Motor Único De Validação De Knowledge

## Invariantes E Fronteiras

`veterinary-clinic-data` mantém uma implementação Python de validade autoral e
publicável, com seus schemas no pacote `vet-knowledge`. API, CLI e ferramentas
de autoria usam essa implementação. O contrato de dados combina taxonomias e
um editorial, preservando IDs, relações e arquivos originais.

O escopo entregue deste plano é o validador instalado. A expansão para motor
completo, incluindo captura/DuckDB/SQLite, pertence ao
[plano do produtor](../knowledge-producer/README.md). O hub recebe artefatos
prontos segundo seu [plano](../../../../veterinary-clinic/docs/plans/knowledge-server/README.md).

## Comece Aqui

**Validador concluído. Próxima execução: [P01](../knowledge-producer/01-producer-contract.md).**
Os aceites de [entrega](validation-03.md) e [licença](validation-license.md)
registram wheels, identidade, testes, escala e instalações verificadas. O
[state](state.md) distingue essa base da produção ainda pendente.

## Fases Concluídas

| Fase | Entrega | Aceite |
| --- | --- | --- |
| [01](01-package-contract.md) | API, protocolo e empacotamento do validador | [Validação 01](validation-01.md) |
| [02](02-extract-validator.md) | Motor extraído e usado pela autoria | [Validação 02](validation-02.md) |
| [03](03-release-and-handoff.md) | Distribuição instalada e reproduzível | [Validação 03](validation-03.md) |

Os [contratos](contracts.md) e a [especificação](../../validator-package.md)
descrevem a validação entregue. Novas fases de produção são executadas em
`knowledge-producer`; não há roteiro concorrente de geração no hub.

## Critério De Aceite

O wheel contém código, schemas e metadados sem acervos. Instalado em ambiente
isolado, valida composição externa sem checkout, rede ou Rails. A autoria usa
o mesmo motor. Esses testes não comprovam geração SQLite, recebimento de pacotes
ou as duas imagens; cada capacidade recebe seu aceite no plano correspondente.
