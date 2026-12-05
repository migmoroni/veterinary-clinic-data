# ADR 001 — Validação Pertence Ao Repositório Dos Dados

Status: motor de validação entregue; evolução do produtor em plano próprio.

## Decisão

`veterinary-clinic-data` mantém código, schemas, padrões e testes do motor único
de validade da fonte. Autoria local, API e CLI usam `vet-knowledge` instalado.
Editar conteúdo não exige nova versão do motor; mudar regras exige nova entrega.

O [produtor completo](../../knowledge-producer/README.md) reutiliza esse motor
e reúne captura, DuckDB, SQLite e empacotamento no mesmo repositório. O hub
recebe artefatos e contratos de saída, sem depender do runtime de validação.

## Consequências

Regras de domínio são implementadas uma vez; autoria funciona sem Rails.
Pacote e imagens não incluem acervos. O runtime usa código instalado e não
importa checkout irmão ou código da fonte sincronizada. A validade autoral e
a integridade dos artefatos recebidos são responsabilidades distintas.

Entrega do validador: [state](../state.md). Próxima execução:
[P01](../../knowledge-producer/01-producer-contract.md).
