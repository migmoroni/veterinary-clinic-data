# Estado Do Produtor De Conhecimento

Atualizado em: 2026-12-05. **Planejamento; implementação pendente.**

## Próxima Ação

Executar [P01 — Organização modular, acervos e contratos](01-producer-contract.md).
P01 reorganiza o validador como monólito modular, move os três acervos para
`data/`, ajusta licenças/caminhos e entrega gates de arquitetura/layout.
Ler [índice](README.md), [contratos](contracts.md), [arquitetura](architecture.md),
[artefatos](../../knowledge-artifact-contract.md),
[SQLite](../../knowledge-sqlite-contract.md) e
[reaproveitamento da fase 02](../../../../veterinary-clinic/docs/plans/knowledge-server/phase-02-review.md).

## Base Verificada

- Validador único `vet-knowledge 0.1.0`, 13 perfis, fonte composta, API e CLI
  instaladas: [state do validador](../knowledge-validator/state.md).
- Proposta SQLite versão 2, matriz e testes de precisão/conformidade:
  [evidência da fase 02](../../../../veterinary-clinic/docs/plans/knowledge-server/validation-02.md).
- DDL/matriz e algumas provas estão fisicamente no monorepo. P01 transfere
  a fonte canônica e adapta seus testes; este planejamento não move código/SQL.
- Código e acervos ainda usam o layout existente. A topologia modular, `data/`
  e `data/LICENSE.md` têm decisão aprovada, mas dependem da execução de P01.
- Os gates existentes comprovam validador e contratos; não aprovam o produtor
  completo, recebimento de pacotes ou as duas imagens.

## Fases E Dependências

| Fase | Estado | Aceite exigido |
| --- | --- | --- |
| P01 | Pendente; próxima | Arquitetura/layout verificados, acervos preservados, contratos e kit |
| P02 | Pendente | CLI/API reais, snapshot e validação offline |
| P03 | Pendente | JSON original → DuckDB → SQLite dos 13 perfis |
| P04 | Pendente | Documentos/mídias e pacote completo atômico |
| P05 | Pendente | Dois editoriais, seis locales, fidelidade e escala |
| P06 | Pendente | Deltas A/B/C e decoder nativo real |
| P07 | Pendente | Imagem independente e entrega para consumidores |

Após P07, executar [H02](../../../../veterinary-clinic/docs/plans/knowledge-server/02-package-contract.md).
O hub mantém API/fila/publicação; não recebe Python, DuckDB ou fonte autoral.
O ensaio conjunto das duas imagens pertence a H07. Sem VPS, CI de executáveis
ou publicação externa nesta execução. Evidência documental: [validation-plan](validation-plan.md).
