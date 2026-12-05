# Motor Único De Validação De Knowledge

## Invariantes E Fronteiras

O repositório `veterinary-clinic-data` mantém uma única implementação Python das
regras de autoria e publicação, distribuída com seus schemas no pacote
`vet-knowledge`. A autoria local e o worker Rails executam esse pacote.
Rails controla captura, fila, build DuckDB → SQLite e publicação dos artefatos.
O validador recebe uma fonte e devolve um resultado; não opera esses serviços.

O formato de `knowledge`, `knowledge-test` e `knowledge-taxonomies` permanece o
contrato entregue. A tarefa organiza código, contratos e sua distribuição.
As fronteiras, topologia e restrições estão em [contracts.md](contracts.md).
Este plano segue o [Meta-Harness](../../meta-harness-simple.md).

## Comece Aqui

**Plano concluído. Próxima execução: [fase 03 do servidor](../../../../veterinary-clinic/docs/plans/knowledge-server/03-duckdb-build.md).**
O [aceite da entrega](validation-03.md) registra wheel, proveniência, dependências,
conformidade, escala e todos os gates. API, CLI e autoria usam `vet_knowledge`.
O [aceite da licença](validation-license.md) identifica o wheel atual.
O hub já tem [dependência, invocação e contratos verificados](../../../../veterinary-clinic/docs/plans/knowledge-server/validation-02.md);
a fase 03 ativa captura e build. O [state](state.md) identifica
os artefatos e as responsabilidades que seguem no servidor.

## Sequência Única

| Etapa | Entrega | Dependência |
| --- | --- | --- |
| [01](01-package-contract.md) | Fronteiras, identidade, protocolo e empacotamento definidos | Contrato atual dos dados |
| [02](02-extract-validator.md) | Motor extraído, instalado e usado por todas as ferramentas de autoria | 01 |
| [03](03-release-and-handoff.md) | Artefato reproduzível, entrega local e conformidade para o hub | 02 |
| [Servidor 02](../../../../veterinary-clinic/docs/plans/knowledge-server/02-source-revisions.md) | Dependência fixada, invocação e contrato SQLite testados | 03 deste plano |
| [Servidor 03](../../../../veterinary-clinic/docs/plans/knowledge-server/03-duckdb-build.md) | Captura/build reais usando exclusivamente o motor entregue | Servidor 02 |

As três primeiras fases pertencem a este repositório. A integração operacional
tem sua execução e seu aceite no plano `knowledge-server`; não há outra fase
concorrente de integração aqui. Ler índice, contratos, state e a fase em execução.

## Critério De Conclusão

O wheel contém código, schemas e metadados verificáveis, sem os acervos. Instalado
num ambiente isolado, valida uma composição externa sem checkout, rede, Rails
ou DuckDB. A autoria usa a mesma implementação. O hub recebe artefato, dependências,
identidades e casos de conformidade suficientes para sua fase 02.

O aceite deste plano entrega o motor; o aceite operacional do servidor pertence
às suas fases 02/03. A decisão está na [ADR 001](adr/001-validator-ownership.md).
