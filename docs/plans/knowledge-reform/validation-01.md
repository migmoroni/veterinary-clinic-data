# Validação Da Fase 01

Data: 2026-12-01. Resultado da fase e da skill `validate-workspace`: **PASS**.

## Repositório De Dados

| Comando | Resultado | Evidência |
| --- | --- | --- |
| `mise run schemas:check` | PASS | 17 schemas Draft 2020-12, referências e registros locais |
| `mise run check:common` | PASS | 52 testes do contrato comum |
| `mise run check` | PASS | pip check, schemas, Ruff, formatação, mypy estrito, 58 testes e diff |

O conjunto comprova recusas de entradas inválidas, diagnósticos, seleção por
idioma sem fallback, integridade de referências, identidade independente de
pasta/ordem de chaves, resolução offline, ausência de suíte vazia e falha diante
de alteração durante a leitura. O snippet do editor e links documentais também
são verificados. A avaliação de escala pertence à fase 10.

Python 3.14.10; jsonschema 4.26.0; markdown-it-py 4.3.0; Ruff 0.17.6; mypy 2.4.1.
Os 14 packages e hashes estão fixados em `requirements*.txt`;
[revisão de segurança](../../dependency-review.md).

## Skill No Repositório Do Aplicativo

Skill executada: `veterinary-clinic/.agents/skills/validate-workspace/SKILL.md`.
Ambiente: Node 22.21.1, pnpm 11.28.12, rustc/Cargo 1.95.0, Ruby 4.0.10,
RubyGems/Bundler 4.0.20 e Rails 8.1.4.1. Sem instalações de dependências
nesse repositório; seleção automática/download de pnpm desabilitados. Cargo
executado offline.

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
| `mise exec -- ruby -e '… descoberta explícita de test/**/*_test.rb e exec("bin/rails", "test", *tests) …'` | PASS |
| `mise exec -- bin/rails zeitwerk:check` | PASS |
| `mise exec -- bin/jobs check` | PASS |
| `mise exec -- bin/rubocop` | PASS |

Vitest: **211 testes**. Rust: **40 testes**. Rails: **111 testes, 5681 asserções**,
sem falhas, erros ou casos ignorados.

Rails usou fonte vazia, estado e banco temporários, token e segredo gerados
para o processo, Bundler frozen e caches temporários. A fila e seus processos
reais foram mantidos. O ambiente temporário foi removido ao encerrar; o acervo
e o SQLite do operador não foram usados. Nenhum servidor permanente foi aberto.

## Integridade E Limites Da Entrega

- Os 720 arquivos de `knowledge/` correspondem byte a byte ao inventário inicial
  SHA-256; não foram reformatados nem convertidos.
- `git status --short` do app estava e permaneceu vazio.
- No repositório de dados, o diff contém contratos, ferramentas, testes,
  configuração do editor, lock de dependências e documentação da fase 01.
- O registro de produção ainda está vazio: os perfis e a reforma do acervo
  seguem as fases 02–09. Os exemplos sintéticos são exclusivos dos testes.
- Este resultado não comprova escala, projeção DuckDB/SQLite ou integração
  do novo formato com o servidor/app. São entregas posteriores do plano.

Logs, auditoria de dependências e códigos de saída ficam em
`.work/evidence/phase01/`, fora da fonte ativa e do Git. Os gates são reproduzíveis
a partir das dependências fixadas. Próxima fase: [02](02-vocabularies-and-places.md).
