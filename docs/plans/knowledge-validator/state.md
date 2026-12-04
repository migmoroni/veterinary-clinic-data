# Estado Do Motor Único De Validação

Atualizado em: 2026-12-04.

## Próxima Ação

Executar [02 — Extração e autoria](02-extract-validator.md). Ler este state,
[índice](README.md), [contratos](contracts.md), especificação e inventário.
A fase 01 está aprovada; o backend está preparado. O wheel está instalado em `.venv/` e no ambiente de aceitação; os gates da
extração estão em execução.

## Base Verificada

O repositório de dados possui regras Python e contratos em `src/vet_knowledge/`,
API/CLI e 13 perfis. O `pyproject.toml` configura build, Ruff e mypy. O aceite da
extração e a entrega versionada estão pendentes. A
[validação da fonte](../knowledge-reform/validation-life-entry.md) registra os
gates existentes; não comprova distribuição ou integração deste motor no hub.

## Fases

| Fase | Estado | Aceite |
| --- | --- | --- |
| 01 — Contrato | Concluída | [28 testes contratuais, 607 dos dados e 14 gates gerais PASS](validation-01.md) |
| 02 — Extração | Em validação | Única implementação e instalação isolada, consumidores adaptados |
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
- Fase 01: API/protocolo, limites e digests especificados em
  [validator-package.md](../../validator-package.md), com inventário de extração.
- Backend flit_core 4.2.0 fixado em requirements-build.txt, autorizado pelo usuário
  e instalado somente em `.work/validator-build/`; runtime/gates `.venv` preservados.
- Instalar ferramentas ou dependências passa pelo checkpoint aplicável.
- Não criar migrations, módulos de compatibilidade ou importação de código da fonte.

## Evidências

Registrar por fase comandos, resultados, contagens, artefatos e limites da prova.
O gate geral de implementações é a skill validate-workspace da aplicação, após
os testes específicos. [Validação 01](validation-01.md): 607 testes dos dados,
211 Vitest, 40 Rust, 112 Rails e 14 comandos gerais PASS.
[Validação documental](validation-plan.md).
