# Validação Do Contrato De Templates Clínicos

Data: 2026-12-02. Gates dos dados e skill `validate-workspace`: **PASS**.

## Contrato E Fronteira

A [ADR 012](adr/012-clinical-templates.md) define todo `clinical` como moldes:
o app materializa a estrutura no banco privado, com identidade própria e edição
conforme o fluxo. Atualizações ou retirada do template não reorganizam instâncias.
IDs de etapas resolvem relações internas da autoria; produtos, substâncias e
condições conservam seus contratos de catálogo.

O [contrato](../../protocols-contract.md), os padrões, os modelos de autoria e o
handoff seguem essa fronteira. A fase 09 estabelece `clinical/protocol/editorial/` e preserva
identidades e informações. A validação de autoria mantém retorno no próprio molde,
IDs locais únicos, ordem autoral, traduções, fontes, períodos e publicação.

## Gates Dos Dados

| Comando | Resultado |
| --- | --- |
| `mise run schemas:check` | PASS — 47 schemas locais |
| `mise run check:protocols` | PASS — 57 testes |
| `mise run check` | PASS — pip check, schemas, Ruff, formato, mypy estrito, 388 testes e diff |
| `mise exec -- .venv/bin/python -m tools.testing --pattern test_tooling.py` | PASS — 6 testes após finalizar a documentação |

As relações internas são exercitadas em fixtures de parada e repetição.
Reordenar etapas preserva os IDs autorais e o retorno; renomear pasta ou tradução
preserva identidades. Etapa de outro molde não resolve um retorno local. Moldes
distintos podem usar o mesmo ID de etapa sem colisão entre entidades.

## Skill No Repositório Do App

Skill: `veterinary-clinic/.agents/skills/validate-workspace/SKILL.md`.
Execução sequencial com ferramentas instaladas e sem downloads. Rails usa fonte
vazia, estado, banco, cache e credenciais temporários; mantém Solid Queue e os
processos reais dos testes. A raiz temporária é removida ao encerrar.
Comandos Ruby/Rails executados em `apps/hub-server`.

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
| `mise exec -- ruby -e 'tests = Dir["test/**/*_test.rb"].sort; abort "Nenhum teste Rails encontrado" if tests.empty?; exec("bin/rails", "test", *tests)'` | PASS |
| `mise exec -- bin/rails zeitwerk:check` | PASS |
| `mise exec -- bin/jobs check` | PASS |
| `mise exec -- bin/rubocop` | PASS |

Vitest: 211 testes. Rust: 40 testes. Rails: 112 testes e 5038 asserções,
sem falhas, erros ou skips. Versões conferidas: Node 22.21.1, pnpm 11.28.12,
Rust/Cargo 1.95.0, Ruby 4.0.10, RubyGems/Bundler 4.0.20 e Rails 8.1.4.1.
O status do app está vazio antes/depois; as ferramentas não alteram arquivos
rastreados. O status do repo de dados contém somente o ajuste revisado; caches e
evidências permanecem fora dos arquivos rastreados.

## Integridade E Próxima Ação

Os 720 arquivos ativos mantêm caminhos e SHA-256. Este ajuste altera somente
contratos, ferramentas de autoria, testes e documentação do repo de dados.
Não há implementação de instanciação ou edição de prontuário aqui. Os testes
de independência das instâncias ficam exigidos no handoff para a futura adaptação
do consumidor, após a reforma dos dados.

Evidências locais: `.work/evidence/clinical-templates/`. A próxima fase permanece
[09 — Reforma do acervo](09-corpus-reform.md), incluindo o caminho `clinical/protocol/editorial/`.
