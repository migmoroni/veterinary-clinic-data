# Estado Do Motor Único De Validação

Atualizado em: 2026-12-04.

## Próxima Ação

Executar [03 — Entrega para o hub](03-release-and-handoff.md). A
[extração](validation-02.md) está aprovada: 630 testes dos dados, 22 de pacote,
leitura/publicação/handoff e 14 gates gerais PASS. O motor está instalado em
`.venv/` e no ambiente de aceitação. A preparação do ambiente adicional de
entrega aguarda a autorização livre prevista pela skill.

## Base Verificada

Código e recursos canônicos estão em `src/vet_knowledge/`; API, CLI e ferramentas
locais usam a instalação regular. A versão é 0.1.0, o protocolo é 1 e há 13 perfis.
O wheel do commit `6b80a146` foi reproduzido em três diretórios com o mesmo hash.
A fonte e as provas DuckDB preservam os arquivos originais.

## Fases

| Fase | Estado | Aceite |
| --- | --- | --- |
| 01 — Contrato | Concluída | [28 testes contratuais, 607 dos dados e 14 gates gerais PASS](validation-01.md) |
| 02 — Extração | Concluída | [630 testes, wheel isolado, consumidores e 14 gates PASS](validation-02.md) |
| 03 — Entrega | Em implementação | Wheel reproduzível, dependências, conformidade e escala |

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
  e instalado somente em `.work/validator-build/`; runtime/build/dev separados.
- Runtime vet-knowledge instalado por wheel em `.venv/` e `.work/validator-acceptance/`,
  com hashes, sem editable/PYTHONPATH ou instalação pelos gates.
- Instalar ferramentas ou dependências passa pelo checkpoint aplicável.
- Não criar migrations, módulos de compatibilidade ou importação de código da fonte.

## Evidências

Registrar por fase comandos, resultados, contagens, artefatos e limites da prova.
O gate geral de implementações é a skill validate-workspace da aplicação, após
os testes específicos. [Validação 01](validation-01.md): 607 testes dos dados,
211 Vitest, 40 Rust, 112 Rails e 14 comandos gerais PASS.
[Validação documental](validation-plan.md).

[Validação 02](validation-02.md): extração, pacote, 630 testes e 14 gates gerais PASS.
