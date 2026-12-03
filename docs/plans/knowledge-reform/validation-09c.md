# Validação 09c — Taxonomia Biológica Descritiva

Data: 2026-12-03. Estado: PASS nos gates técnicos exigidos.

## Entrega E Auditoria

Biological contém táxons científicos `life.taxon` e o nível terminal geral de
raças `life.breed-classification`. Cada nível tem `_entity.json`, resumo quando
conhecido e documentos próprios em `_content/`. A página usa a identidade da
classificação. `breeds` define uma extensão do catálogo além dos ranks científicos;
não recebe nome ou rank científico e não contém raças individuais.

Animais editoriais usam `taxonId`. Raças e variedades editoriais usam
`classificationId` para o nível `breeds`, cujo `taxonId` referencia a espécie ou
subespécie. Há no máximo uma classificação de raças por táxon; variedade e pai
compartilham essa classificação. A cadeia é explícita, sem inferência do caminho,
listas inversas ou cópias das definições. `Canis familiaris` é alias do táxon
do cão doméstico, com a mesma identidade e página.

As fontes incluem `breeds` para cães e gatos. A auditoria confirmou a preservação
dos IDs e conteúdos das 406 raças oficiais e cinco raças/variedades de teste,
com o vínculo classificatório atualizado. Os demais registros e os documentos
e mídias existentes no início deste ajuste permaneceram idênticos.

O oficial contém 608 entidades e 13 documentos em rascunho. O teste contém
160 entidades, 372 documentos e quatro mídias. Seus 18 táxons científicos e dois
níveis gerais de raças têm resumo e 120 páginas nos seis idiomas.

Os testes verificam referências tipadas, pai científico aceito e rank adequado,
unicidade, contexto das variedades, nível terminal, publicação sem objetos
duplicados, seleção fechada, incompletude, idiomas, conteúdo próprio e recursos.
Os testes dos acervos também verificam a organização de breeds e o alias canino.

O inventário `preservation-review.json`, seu schema e `tools/corpus.py` permanecem
inalterados. Não há dependências novas, formatos paralelos, conversores, migrations
ou modificações em Rails/app. Contratos: [taxonomias descritivas](../../descriptive-taxonomies.md),
[life](../../life-contract.md) e [ADR 014](adr/014-descriptive-taxonomies.md).
Autoria: [táxon](../../../authoring/models/life-taxon.md) e
[nível breeds](../../../authoring/models/life-breed-classification.md).

## Gates Dos Dados

| Comando | Estado | Evidência |
| --- | --- | --- |
| `mise run schemas:check` | PASS | 52 schemas e referências locais |
| `mise run check:life` | PASS | 39 testes |
| `mise run check:descriptive-taxonomies` | PASS | 13 testes |
| `mise run check:breed-classifications` | PASS | 20 testes |
| `mise run check:editorial` | PASS | 68 testes |
| `mise run check` | PASS | 449 testes, dependências íntegras, Ruff, mypy estrito e diff |
| `mise run check:corpus` | PASS | 608 entidades oficiais e 160 de teste |
| `mise run check:publication` | PASS | Teste integral e seleção oficial de 95 em seis locales |

O gate de publicação registra separadamente a prontidão da fonte oficial inteira.
As 608 entidades apresentam 358 diagnósticos em pt-BR, 349 em pt-PT, en-US,
es-ES e fr-FR, e 351 em gn-PY. Rascunhos, fatos desconhecidos e traduções ausentes
continuam visíveis; a fonte oficial completa ainda não é publicável. Os exemplos
de teste verificam a estrutura, sem certificação científica ou linguística.

## Gate Geral — validate-workspace

Node 22.21.1, pnpm 11.28.12, Rust/Cargo 1.95.0; Ruby 4.0.10, Rails 8.1.4.1,
RubyGems e Bundler 4.0.20 via mise, conforme os contratos locais.
Comandos sequenciais com dependências já instaladas. Rails usou fonte vazia,
estado, SQLite e cache temporários, com credenciais efêmeras não registradas.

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

Resultados: 211 testes Vitest, 40 testes Rust e 112 testes Rails,
com 5316 assertions e zero falhas, erros ou skips. Zeitwerk, Solid Queue
e RuboCop aprovados. O aviso de ausência de `config/recurring.yml` informa o uso
da configuração padrão; `bin/jobs check` terminou com código zero.

O `git status --short` do workspace do app permaneceu vazio antes e depois.
As alterações do repositório de dados pertencem à reforma em curso; as ferramentas
de validação não alteraram fontes rastreadas. Evidências desta revisão ficam em
`.work/evidence/breed-classification/`, incluindo auditoria de fontes e resultados
individuais. As verificações do conteúdo descritivo também têm evidências em
`.work/evidence/descriptive-taxonomies/`.

## Próxima Etapa

A [fase 10](10-scale-and-handoff.md) comprovará leitura direta e escala, incluindo
as páginas em taxonomies e a cadeia de referências das raças. Publicação operacional,
projeção SQLite e renderização pertencem à integração posterior do servidor/app.
Taxonomias principais descritivas de conditions e substance serão definidas
nas tarefas desses domínios.
