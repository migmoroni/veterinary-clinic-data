# Estado Do Motor Único De Validação

Atualizado em: 2026-12-04.

## Próxima Ação

Executar [01 — Contrato do pacote](01-package-contract.md). Ler este state,
[índice](README.md), [contratos](contracts.md) e a fase 01.
O trabalho atual é planejamento; nenhuma fase deste plano está implementada.

## Base Verificada

O repositório de dados possui regras Python em `tools/`, contratos em
`contracts/knowledge/`, CLI de autoria e 13 perfis. O `pyproject.toml` configura
Ruff/mypy; o pacote instalável é uma entrega pendente. A
[validação da fonte](../knowledge-reform/validation-life-entry.md) registra os
gates existentes; não comprova distribuição ou integração deste motor no hub.

## Fases

| Fase | Estado | Aceite |
| --- | --- | --- |
| 01 — Contrato | Pendente; próxima | Interfaces, identidades, limites e build definidos |
| 02 — Extração | Pendente | Única implementação e instalação isolada, consumidores adaptados |
| 03 — Entrega | Pendente | Wheel reproduzível, dependências, conformidade e escala |

Depois: fase 02 de `knowledge-server` fixa/testa a dependência e o SQLite; fase 03
ativa captura/build usando o pacote e remove regras autorais substituídas do hub.
O [state do servidor](../../../../veterinary-clinic/docs/plans/knowledge-server/state.md)
aponta para este pré-requisito enquanto a entrega estiver pendente.

## Decisões E Pendências

- [ADR 001](adr/001-validator-ownership.md): código e schemas pertencem aos dados;
  autoria e Rails executam o mesmo pacote, com responsabilidades operacionais distintas.
- Distribuição `vet-knowledge`, módulo `vet_knowledge`, código em `src/`.
- Formato do acervo e identidades das entidades permanecem os atuais.
- Fase 01 fecha backend/versões, API/protocolo, limites e digest normativo.
- Instalar ferramentas ou dependências passa pelo checkpoint aplicável.
- Não criar migrations, módulos de compatibilidade ou importação de código da fonte.

## Evidências

Registrar por fase comandos, resultados, contagens, artefatos e limites da prova.
O gate geral de implementações é a skill validate-workspace da aplicação, após
os gates dos dados. [Validação documental](validation-plan.md).
