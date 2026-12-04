# Validação 09f — Taxonomias Compartilhadas

Status: PASS. A fase 09f está concluída; a fase 10 permanece pendente.

## Resultado E Preservação

`knowledge-taxonomies/` contém 863 classificações e 5.106 documentos. O editorial
oficial tem 588 objetos; o editorial de teste tem 133 objetos, 252 documentos e
quatro mídias. As composições têm respectivamente 1.451 e 996 entidades.

A comparação SHA-256 confirmou 6.947 arquivos preservados byte a byte: 5.970
na base compartilhada, 588 no editorial oficial e 389 no editorial de teste.
As taxonomias escolhidas pelo usuário são a base compartilhada; documentos,
IDs, fontes, estado editorial e recursos permanecem íntegros. README, caminhos
de entrada, guias, fixtures e configuração do editor expressam o contrato atual.

Um índice global resolve as duas fontes. A execução rejeita colisões de IDs,
perfis na fonte errada, raízes ausentes, symlinks, limites excedidos e referências
ao editorial não escolhido. Markdown e inventários de mídia incluem a origem;
nomes de arquivos iguais em proprietários diferentes mantêm sua identidade local.
O registro único de seções fica na fonte compartilhada. Não há conversão
intermediária, dependência nova, migrations ou suporte ao formato substituído.

## Gates Dos Dados

| Comando/prova | Estado | Resultado |
| --- | --- | --- |
| `.venv/bin/python -m tools.schemas` | PASS | 56 schemas e 14 perfis |
| `.venv/bin/python -m tools.testing --pattern test_composition.py` | PASS | 20 testes |
| `.venv/bin/python -m tools.gates` | PASS | pip check, schemas, Ruff, formatação, mypy, 536 testes e diff |
| `.venv/bin/python -m tools.corpus corpus` | PASS | Duas composições válidas em autoria |
| `.venv/bin/python -m tools.corpus publication` | PASS | 996 entidades de teste e seleção oficial de 93 nos seis locales |
| Preservação SHA-256 | PASS | 6.947 arquivos idênticos às fontes escolhidas |
| Links locais Markdown | PASS | Documentos e modelos alterados sem destinos ausentes |

O teste do contrato falhou antes da implementação, detectando a ausência de
leitura composta. A revisão manteve as verificações de domínio e adaptou as
fixtures físicas. Os gates finais não têm testes ignorados ou falhas esperadas.
A publicação integral do editorial oficial continua registrando suas lacunas;
isso não bloqueia a autoria incompleta nem equivale à seleção oficial publicável.

## Validate-workspace

Skill: `veterinary-clinic/.agents/skills/validate-workspace/SKILL.md`.
Ferramentas conferidas com os contratos locais: Node 22.21.1, pnpm 11.22.0,
Rust/Cargo 1.95.0, mise 2026.11.15, Ruby 4.0.10, Rails 8.1.4.1 e
RubyGems/Bundler 4.0.20. Python dos dados: 3.14.10.
Não houve instalação ou acesso necessário a novas dependências.

As verificações abaixo foram executadas em sequência. Rails usou fonte vazia,
estado e banco temporários, credenciais efêmeras e Solid Queue real nos testes.
Os arquivos temporários operacionais foram removidos ao encerrar.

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
| `mise exec -- ruby -e 'tests = Dir["test/**/*_test.rb"].sort; abort "Nenhum teste Rails encontrado" if tests.empty?; exec("bin/rails", "test", *tests)'` | PASS |
| `mise exec -- bin/rails zeitwerk:check` | PASS |
| `mise exec -- bin/jobs check` | PASS |
| `mise exec -- bin/rubocop` | PASS |

Testes: 211 Vitest, 40 Rust e 112 Rails (7015 assertions), sem
falhas ou casos ignorados. Svelte check: zero erros e zero avisos.

O `git status --short` do repositório veterinary-clinic ficou vazio antes e
depois. As alterações estão no repositório de dados e pertencem a esta fase.
Os logs em `.work/evidence/shared-taxonomies/` registram tempos, contagens e
saídas completas, incluindo `data-gates.log`, `composition.log`, `corpus.json`,
`publication.json`, `preservation.json`, `versions.json`, `links.json` e `workspace/`.

## Próxima Fronteira

A [fase 10](10-scale-and-handoff.md) comprova leitura direta DuckDB e escala,
com captura das duas fontes para um catálogo e um SQLite final. A adaptação
operacional de Rails e do app pertence ao handoff posterior; esta validação
geral não afirma que o servidor já consome o novo contrato dos dados.
