# ADR 001 — Motor Completo No Repositório Dos Dados

Status: adotada para implementação neste plano.

## Decisão

`vet-knowledge` reúne validação e produção em um monólito modular no repositório
dos dados, conforme a [ADR 004](004-modular-monolith-and-data.md).
Os contratos autorais, sua transformação e o DDL público evoluem juntos. API
Python e CLI usam o mesmo motor, que lê a fonte composta e entrega artefatos.
Ferramentas de desenvolvimento chamam o pacote; o pacote não importa `tools/`.

O núcleo de validação continua utilizável sem iniciar um build. Construção
reutiliza essas regras e mantém captura, renderização, DuckDB, SQLite e deltas
sob uma implementação. Não manter outro gerador ou validador no hub.

## Motivo E Consequências

Uma mudança de domínio pode ser validada da autoria até o SQLite no mesmo
projeto. Gerar conteúdo funciona sem Rails. O contrato público permanece
versionado e testado por seus consumidores nativos.

O [aproveitamento da fase 02](../../../../../veterinary-clinic/docs/plans/knowledge-server/phase-02-review.md)
define os componentes a transferir e retirar. O runtime atual só recebe aceite
para a nova fronteira após as fases correspondentes, sem migrations ou leitura dupla.
