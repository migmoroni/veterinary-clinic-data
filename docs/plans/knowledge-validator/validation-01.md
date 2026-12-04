# Validação 01 — Contrato Do Pacote

Data: 2026-12-04. Resultado: **PASS**.
Base do plano: dados `eb8c80cd`, app `224adcf`; implementação contratual no diff.
O acervo e seus schemas de produção permanecem sem alteração.

## Entregas Verificadas

- [Especificação](../../validator-package.md): API, CLI, processo, identidade,
  inventários, limites e preparação de build.
- [Inventário](../../validator-inventory.md): 26 módulos, recursos, consumidores e
  expectativas dos 579 testes existentes.
- Oito schemas locais do protocolo, manifesto de limites e 28 novos testes.
- Backend flit_core 4.2.0 autorizado e preparado em `.work/validator-build/`.
  Somente flit_core e pip nesse ambiente; nenhuma dependência nova em `.venv/`.

## Gates Dos Dados

| Comando | Resultado |
| --- | --- |
| `.venv/bin/python -m tools.testing --pattern test_validator_contract.py` | PASS — 28 testes |
| `mise run check` | PASS — 607 testes, sem skips; 65 schemas; Ruff; formato; mypy estrito em 47 arquivos; pip check; diff |

A seleção contratual de 100.000 IDs de 200 caracteres cabe no transporte de
32 MiB. Os diagnósticos escapados também cabem em stdout. Os testes distinguem
modo, composição, identidade, entrega e falhas; truncamento não aprova a fonte.
Os 579 casos de domínio seguem presentes e passaram. Não é prova de uma CLI ou
wheel do motor: sua implementação pertence à fase 02.

## Validate Workspace

Skill: [validate-workspace](../../../../veterinary-clinic/.agents/skills/validate-workspace/SKILL.md).
Node 22.21.1, pnpm 11.22.0, Rust/Cargo 1.95.0, mise 2026.11.15,
Ruby 4.0.10, Rails 8.1.4.1, Bundler/RubyGems 4.0.20 e Python 3.14.10.
Todos os 14 comandos passaram, com Rails somente em fontes/estado temporários,
segredos gerados sem impressão e Solid Queue real. Zero instalações pelos gates.

| Comando | Resultado |
| --- | --- |
| `git diff --check` | PASS |
| `pnpm check` | PASS |
| `pnpm test:run` | PASS |
| `pnpm build` | PASS |
| `cargo fmt --all -- --check` | PASS |
| `cargo check --workspace --all-targets` | PASS |
| `cargo clippy --workspace --all-targets -- -D warnings` | PASS |
| `cargo test --workspace --all-targets` | PASS |
| `mise exec -- bundle check` | PASS |
| `mise exec -- bin/rails hub:db:init` | PASS |
| `mise exec -- ruby -e tests = Dir["test/**/*_test.rb"].sort; abort "Nenhum teste Rails encontrado" if tests.empty?; exec("bin/rails", "test", *tests)` | PASS |
| `mise exec -- bin/rails zeitwerk:check` | PASS |
| `mise exec -- bin/jobs check` | PASS |
| `mise exec -- bin/rubocop` | PASS |

211 testes Vitest, 40 testes Rust e 112 testes Rails, estes com 5.513 assertions,
zero falhas, erros ou skips. Zeitwerk, Solid Queue e RuboCop aprovados.
O ensaio do produtor atual usou 1 GiB de mídia e 1.082.130.432 bytes de documentos,
com builds de um e seis idiomas. Ele não comprova integração do novo contrato
composto no hub; essa entrega tem gates nas fases 02/03 do servidor.

Git status do app permaneceu idêntico durante a skill, sem arquivos rastreados
alterados pelas ferramentas. As alterações dos dados são os contratos, suporte
dos gates, testes e documentação desta fase; nenhuma raiz autoral foi alterada.
Os pontos de entrada dos planos são atualizados depois do gate.

Evidências locais: `.work/evidence/knowledge-validator/phase01/`, com
`data-check.log`, `build-tools.json`, os 14 logs/resultados, snapshots de status e
o relatório de escala em `workspace/`. A raiz temporária Rails foi removida.

Próxima: [02 — Extração](02-extract-validator.md). Artefato de runtime, instalação
isolada e integração do hub continuam pendentes; não há migrations ou leitor
de compatibilidade nesta fase.
