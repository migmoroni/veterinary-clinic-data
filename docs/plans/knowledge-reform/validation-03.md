# Validação Da Fase 03

Data: 2026-12-01. Gates dos dados: **PASS**. Skill `validate-workspace`:
**PASS** em todos os 14 comandos.

## Gates Dos Dados

| Comando | Resultado | Evidência |
| --- | --- | --- |
| `mise run schemas:check` | PASS | 29 schemas, referências e registros locais |
| `mise run check:life` | PASS | 35 testes específicos |
| `mise run check` | PASS | pip check, schemas, Ruff, formato, mypy estrito, 119 testes e diff |

Os schemas foram validados antes das regras. A primeira execução dos testes
life encontrou 27 falhas em 32 casos por ausência das verificações específicas.
Os casos complementares da revisão cobrem sinônimos, evidência externa e
medidas parciais. Os testes comuns e compartilhados continuam aprovados.

## Casos E Matriz

A fixture tem 13 entidades: cinco `life.taxon` (quatro aceitos e um sinônimo),
duas `life.breed` (raça e variedade), duas `life.group` (misto e subgrupo), um
vocabulário de porte, um país e dois consumidores sintéticos (produto/protocolo).
Ela não contém classificação científica ou recomendações clínicas publicáveis.

As provas incluem ancestral com resumo próprio, ranks intermediários omitidos,
pai ausente/de tipo errado, rank obrigatório e superior ao filho, ciclos, pasta
divergente e manifesto ancestral de outro perfil. O erro de pasta informa o pai
declarado, o ancestral esperado e ambos os caminhos. Sinônimo exige destino
aceito direto, não recebe pai taxonômico nem características próprias.

Raça, variedade e grupo têm tipos e relações distintos. Subgrupos compartilham
o táxon de seu pai. Mover/reclassificar o nó preserva ID e consumidor sintético;
alterar nomes/traduções preserva referências do produto e do protocolo.

Medidas provam limite parcial, unidade adequada ao tipo, fonte local, min <= max,
limites positivos e idade zero válida. Origem variável não cria um lugar.
Porte resolve no eixo específico com conceito, escopo e cardinalidade. Não há
herança automática, conversão de unidade ou nome científico como tradução.

Os modelos de autoria de táxon, espécie, raça e grupo passam pela CLI com o
registro de produção. Correspondências externas exigem fonte, não fundem IDs
e rejeitam repetição do mesmo alvo sob relações diferentes.

Contrato/mapeamentos: [life-contract.md](../../life-contract.md).
Decisão: [ADR 006](adr/006-life-relations.md). Darwin Core fixado em 2026-10-13,
com termos efetivos em `src/vet_knowledge/contracts/knowledge/standards.lock.json`.

## Skill No Repositório Do App

Skill: `veterinary-clinic/.agents/skills/validate-workspace/SKILL.md`.
Node, Rust e Ruby/Rails são executados sequencialmente, sem downloads ou
instalações. Rails usa fonte vazia, SQLite, estado e cache temporários; segredos
são gerados só para os subprocessos, sem exposição. A fila e seus processos
continuam reais. A raiz temporária é removida ao encerrar.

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

Vitest: 211 testes aprovados; Rust: 40; Rails: 111 testes e
5174 asserções, zero falhas, erros ou casos ignorados.

## Integridade E Fronteiras

Os 720 arquivos de knowledge têm os mesmos SHA-256 do inventário anterior às
fases de contrato. Nenhum byte do acervo ativo foi alterado. Não há importação,
migration, leitor de formato substituído ou corpus intermediário para DuckDB.
A fase 09 reforma os registros; a fase 10 prova leitura direta e escala.

Nenhuma dependência foi adicionada. O código do pipeline Rails/app não é
alterado pela fase life. `git status --short` estava vazio antes e depois da
suíte. A correção autorizada do teste de timeout está no
commit `841edee` do app; a validação desta fase não produz alterações nele.
O `LICENSE.md` não rastreado do repositório de dados permanece fora dos commits.

Logs locais descartáveis: `.work/evidence/phase03/`. Próxima fase:
[04 — Substâncias](04-substances.md).
