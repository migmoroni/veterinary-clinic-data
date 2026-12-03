# Validação 09b — Objetos E Taxonomias

Data: 2026-12-03. Escopo: revisão da organização e dos contratos da fonte.

## Resultado Dos Dados

Objetos ocupam `editorial/`; classificações ocupam `taxonomies/` de cada domínio.
A organização interna é livre. A classificação biológica usa `life.taxon`; os
objetos de animais e raças declaram `taxonId`. Classificações por características
usam vocabulários e seleções de conceitos. Localidades e protocolos também
ocupam suas pastas editoriais.

| Verificação | Estado | Evidência |
| --- | --- | --- |
| `mise run schemas:check` | PASS | 51 schemas e referências locais |
| `mise run check:life` | PASS | 39 testes de objetos, definições e classificações |
| `mise run check` | PASS | 414 testes; pip check, Ruff, mypy estrito e diff |
| `mise run check:corpus` | PASS | 606 entidades oficiais e 159 de teste |
| `mise run check:publication` | PASS | Teste completo e seleção oficial nos seis locales |

O teste tem 252 documentos localizados e quatro mídias. A seleção oficial de
95 entidades é publicável nos seis locales. A fonte oficial completa conserva
334 pendências de publicação por locale, e 336 em `gn-PY` devido aos rótulos
ainda ausentes no eixo de conformação craniana. O gate registra essas lacunas
separadamente e não declara a fonte oficial completa pronta para distribuição.

## Integridade E Semântica

- Os 11 táxons oficiais e 19 táxons de teste preservam os bytes de suas definições
  ao ocupar taxonomies. Os IDs e vínculos científicos continuam explícitos.
- As 406 raças oficiais e as quatro raças/variedades existentes no teste
  preservam seus arquivos. O teste inclui também o Pug como exemplo concreto
  de seleção de conformação braquicefálica.
- Objetos de animais têm identidade própria e referência à definição científica.
  Condição racial e conformação craniana são conceitos selecionáveis; não
  determinam universalmente porte, origem ou espécie.
- Organizações, produtos, substâncias, condições, localidades e protocolos
  preservam os conteúdos mantidos, incluindo documentos e bytes de mídia.
- O inventário de preservação, seu schema e seu auditor permanecem intactos.
  A auditoria desta revisão compara os registros por ID e os recursos por hash.

Os testes comprovam reorganização de objetos e definições sem mudar relações;
recusam objetos em taxonomies, definições em editorial, referências ausentes,
perfis incompatíveis, ciclos, ranks invertidos, agrupadores visuais selecionados
e seleção repetida do mesmo eixo. Publicação exige dependências e traduções.

## Validação Geral

A skill `validate-workspace` passou nas 14 verificações, após os testes dos
dados. Node 22.21.1, pnpm 11.28.12, Cargo/Rust 1.95.0, Ruby 4.0.10, Rails
8.1.4.1 e Bundler/RubyGems 4.0.20 correspondem ao ambiente configurado.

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

Vitest: 211 testes. Rust: 40 testes. Rails: 112 testes, 5.319 assertions,
zero falhas/erros/ignorados, seed 14886. RuboCop: 78 arquivos sem infrações.
Solid Queue valida a configuração padrão, com aviso sobre `recurring.yml` ausente.

Rails usou fonte vazia, estado e SQLite temporários, com credenciais efêmeras
e limpeza ao encerrar. Nenhuma dependência foi instalada. O status Git do
repositório do app ficou vazio antes e depois; os checks não alteraram arquivos
rastreados. A revisão pertence exclusivamente ao repositório de dados.

## Evidências E Continuidade

Logs, versões, inventários e hashes: `.work/evidence/editorial-taxonomies/`.
A [fase 09b](09b-editorial-and-taxonomies.md) está concluída com todos os gates em PASS.
A fase seguinte é [10 — Escala e entrega](10-scale-and-handoff.md): leitura
direta pelo DuckDB e prova de escala. A integração Rails/app depende dessa fase.
