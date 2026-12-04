# Validação — Objetos Editoriais De Life

Status: PASS. Verificação em 2026-12-04.

## Contrato

`life.entry`, versão 1, representa os objetos de qualquer grupo biológico.
`classification: {id, profile}` aponta a `life.taxon` de qualquer rank ou ao
nível descritivo `life.breed-classification`. O destino pode ter descendentes.
`parentEntryId` declara uma relação editorial opcional, com classificação
coerente e sem ciclos. Definições científicas e o nível `breeds` permanecem na
fonte compartilhada. Pastas não determinam relações.

Os 408 objetos oficiais e
9 objetos de teste de life preservam IDs,
caminhos, nomes, fontes, características, documentos, mídias e destinos das relações.
Seções, vocabulários, referências clínicas, exemplos, editor e projeções usam o
mesmo contrato. O registro canônico tem 13 perfis. A cobertura das projeções é
comparada exatamente com esse registro; o schema estrutural exige mapa não vazio.

## Dados E Leitura Direta

| Comando ou verificação | Estado | Resultado |
| --- | --- | --- |
| `.venv/bin/python -m tools.gates` | PASS | 579 testes; 57 schemas; Ruff em 130 arquivos; mypy estrito em 46 fontes; dependências e diff íntegros |
| `.venv/bin/python -m tools.testing --pattern test_life.py` | PASS | 42 testes, incluindo outros reinos, ranks superiores e táxons com descendentes |
| `.venv/bin/python -m tools.testing --pattern test_reading_contract.py` | PASS | 2 testes de cobertura e orçamento |
| `.venv/bin/python -m tools.reading_gate` | PASS | 13 composições/exemplos; campos, valores e relações preservados |
| `.venv/bin/python -m tools.corpus publication` | PASS | Toda a composição de teste e seleção oficial nos seis idiomas; prontidão integral oficial registrada separadamente |
| `.venv/bin/python -m tools.handoff` | PASS | Lock, fingerprint, cobertura e links atuais |
| Gerador de ensaio com 28 objetos adicionais | PASS | 3,176 entidades geradas/validadas/lidas, todos os 13 perfis |
| Auditoria dos manifestos de life | PASS | 417 objetos e seus vínculos preservados |

Os testes cobrem referência tipada obrigatória, destino existente e de perfil
correto, táxon aceito, autoria incompleta, seleção de publicação fechada, idioma,
ciclos e coerência de pai editorial. DuckDB confirma as referências científicas,
a cadeia objeto → breeds → táxon → ancestral e os vínculos `parentEntryId` em SQL.
As composições reais mantêm 3.598 entidades oficiais e 3.148 de teste.

O ensaio com 28 objetos adicionais verifica o gerador de fixtures com os perfis
atuais. Os volumes e medições do ensaio de escala estão na [validação 10](validation-10.md).

## Gate Geral Do Workspace

Execução da [skill validate-workspace](../../../../veterinary-clinic/.agents/skills/validate-workspace/SKILL.md),
com comandos separados e sequenciais. Rails usa fonte vazia, estado e banco
temporários, segredos efêmeros, Bundler congelado, fila real e limpeza ao encerrar.

| Comando | Estado |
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

Resultados: 211 testes Vitest, 40 testes Rust e
112 testes Rails, com 6697 assertions. Não há falhas, erros ou casos ignorados.

Node 22.21.1, pnpm 11.22.0, Rust/Cargo 1.95.0, Ruby 4.0.10, Rails 8.1.4.1,
Bundler/RubyGems 4.0.20, Python 3.14.10 e DuckDB 2.0.1. As dependências
instaladas atendem aos contratos; nenhuma instalação integra esta execução.

O repositório veterinary-clinic permanece limpo antes e depois do gate. As
mudanças rastreadas pertencem ao ajuste em veterinary-clinic-data; as ferramentas
de verificação não acrescentam mudanças rastreadas. Evidências e logs locais:
[.work/evidence/life-entry/](../../../.work/evidence/life-entry/).
