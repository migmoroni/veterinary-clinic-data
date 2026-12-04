# Validação 09g — MeSH Para Condições

Status: PASS. A fase 09g está concluída; a fase 10 permanece pendente.
Verificação em 2026-12-04.

## Resultado

O recorte de condições contém 2.149 descritores oficiais MeSH 2026, com 3.308
relações imediatas conferidas e 950 conceitos com múltiplos pais em C/F/G.
São 2.148 entidades novas e uma compartilhada com substance, D065606, com seus
pais em C25 e D27. Há 2.737 descritores MeSH únicos nas duas áreas.

A fonte compartilhada contém 3.010 entidades e 17.994 documentos. O editorial
oficial mantém 588 objetos. O editorial de teste contém 138 objetos, 282 documentos
e quatro mídias. As composições têm 3.598 e 3.148 entidades, respectivamente.

`knowledge.mesh-concept` representa a identidade única de um descritor. A pasta
não define a hierarquia; múltiplos pais são explícitos. `meshClassifications`
aceita várias classificações com fonte e permanece opcional na autoria.
`externalMatches` declara correspondências separadamente. As verificações
rejeitam códigos duplicados entre domínios, edições divergentes, ciclos,
referências de perfil incorreto, fontes ausentes e publicação incompleta.

O recorte e sua expansão estão em [conditions-taxonomy.md](../../conditions-taxonomy.md).
As 12.888 páginas adicionadas preservam o texto original da NLM em inglês,
identificado como tal. Os seis locales não representam seis traduções oficiais.
Aliases vêm do conceito preferido; termos mais estreitos não se tornam sinônimos.
Revisão da transcrição não certifica as monografias ilustrativas veterinárias.

## Gates Dos Dados

| Comando/prova | Estado | Resultado |
| --- | --- | --- |
| `.venv/bin/python -m tools.schemas` | PASS | 56 schemas e 14 perfis |
| `.venv/bin/python -m tools.testing --pattern test_condition_taxonomy.py` | PASS | 25 testes |
| `.venv/bin/python -m tools.testing --pattern test_conditions.py` | PASS | 44 testes |
| `.venv/bin/python -m tools.testing --pattern test_substance_taxonomies.py` | PASS | 28 testes |
| `.venv/bin/python -m tools.testing --pattern test_substances.py` | PASS | 36 testes |
| `.venv/bin/python -m tools.gates` | PASS | pip check, schemas, Ruff, formatação, mypy, 560 testes e diff |
| `.venv/bin/python -m tools.corpus corpus` | PASS | Duas composições válidas em autoria |
| `.venv/bin/python -m tools.corpus publication` | PASS | 3.148 entidades de teste e seleção oficial de 93 nos seis locales |
| Auditoria independente do XML NLM | PASS | 2.149 descritores, 3.308 relações, 12.888 páginas e zero códigos duplicados |
| Links locais e bindings de schema | PASS | Destinos existentes |

Os testes do contrato registraram falhas antes da implementação. A primeira
execução geral detectou uma fixture MeSH sem fonte associada à descrição;
a fixture e seu exemplo autoral foram corrigidos. A repetição integral passou
com 560 testes, sem casos ignorados ou falhas esperadas. As regras de publicação
permanecem exigindo fonte para a descrição.

A auditoria compara os arquivos autorais com o XML MeSH 2026 de SHA-256
`ccd4d0d33bebfd4c836a59e7dd0c635b1d4e20c4f5a6abc55e2eb0ba4c8716dd`.
Ela confere o fechamento dos ramos C22/C23/C25/C26, demais sementes,
nomes, aliases, posições, pais e definições. A publicação integral do editorial
oficial ainda registra suas lacunas; esse diagnóstico de prontidão não altera
a validade da autoria incompleta nem da seleção oficial publicável.

## Validate-workspace

Skill: `veterinary-clinic/.agents/skills/validate-workspace/SKILL.md`.
Versões: Node 22.21.1, pnpm 11.22.0, Rust/Cargo 1.95.0, mise 2026.11.15,
Ruby 4.0.10, Rails 8.1.4.1, RubyGems/Bundler 4.0.20 e Python dos dados 3.14.10.
O pnpm fixado foi executado a partir da instalação existente no cache local.
Nenhuma dependência foi instalada.

Os comandos foram executados separadamente e em sequência. Rails usou fonte
vazia, banco e estado temporários, credenciais efêmeras e Solid Queue real nos
testes. A raiz temporária foi removida ao encerrar.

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

Resultados: 211 testes Vitest, 40 Rust e 112 Rails
(6511 assertions), sem falhas ou casos ignorados. Svelte check:
zero erros e zero avisos. O `git status --short` de veterinary-clinic permaneceu
vazio; as alterações desta fase pertencem ao repositório de dados.

Evidências em `.work/evidence/conditions-mesh/`: `before-implementation.log`,
`targeted.log`, `conditions.log`, `substance-taxonomies.log`, `substances.log`,
`data-gates.log`, `corpus.json`, `publication.json`, `authorship.json`,
`source-audit.json`, `versions.json`, `links.json` e `workspace/`.

## Próxima Fronteira

A [fase 10](10-scale-and-handoff.md) deve provar leitura direta por DuckDB,
escala e handoff, incluindo o conceito MeSH compartilhado e seus vínculos.
A execução geral acima verifica o estado atual do workspace; ela não comprova
que Rails ou o app já consomem este contrato. A adaptação desses consumidores
pertence à revisão posterior de knowledge-server.
