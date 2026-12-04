# Validação Da Fase 04

Data: 2026-12-01. Gates dos dados: **PASS**. Skill `validate-workspace`:
**PASS** em todos os 14 comandos.

## Gates Dos Dados

| Comando | Resultado | Evidência |
| --- | --- | --- |
| `mise run schemas:check` | PASS | 32 schemas, referências e registros locais |
| `mise run check:substances` | PASS | 36 testes específicos |
| `mise run check` | PASS | pip check, schemas, Ruff, formato, mypy estrito, 155 testes e diff |

Os schemas foram validados antes da lógica. A execução inicial de 35 casos
teve 33 falhas e um erro pela ausência das regras/módulo. O gate final inclui
o caso complementar de natureza química dos dois extremos da relação. Os
119 testes comuns, compartilhados e life também permanecem aprovados.

## Casos E Contrato

A fixture tem oito entidades: cinco substâncias (molécula, sal, hidrato,
material biológico e mistura biológica), um vocabulário editorial e dois
produtos sintéticos referenciando a mesma substância. Não contém doses,
associações científicas publicáveis ou alegações no acervo real.

As provas distinguem nomes de apresentação, INN, INNM, DCB e IUPAC, com idioma,
status aplicável e fontes. O número DCB preserva zeros iniciais. CAS valida
formato e checksum, incluindo o exemplo 107-07-3 da autoridade; ChEBI valida
sintaxe. A verificação offline não confirma atribuição nem identidade científica.

Identidade interna duplicada, reivindicação do mesmo CAS/ChEBI por duas
substâncias, correspondência sem tipo, alvo repetido e fonte inexistente são
recusados. Nomes iguais e classificações iguais não unem IDs. Classificações
ATCvet suportam os cinco níveis e edição; ChEBI exige isA/hasRole e versão.

Relações exigem tipo, fonte e destino substância. Sal/hidrato verificam natureza
chemical nos dois extremos; componente exige mistura declarada. Casos cobrem
alvo ausente/de perfil errado, auto-referência, duplicação e ciclos. Um grafo
de 1.100 nós comprova percurso iterativo. Quantidade, concentração, papel no
produto e dose são recusados no perfil da substância.

O mesmo ID é usado por dois produtos sem copiar a definição. Mover a pasta ou
alterar nome preserva relações. Modelos mínimo e enriquecido passam pela CLI
com o registro de produção. Autoria aceita definição ainda sem fonte; publicar
exige fonte da definição, locale e dependências explícitas. Um teste impede
conexões externas durante a validação.

Contrato, referências primárias e limites: [substances-contract.md](../../substances-contract.md).
Decisão: [ADR 007](adr/007-substance-identity.md). Termos efetivos registrados em
`src/vet_knowledge/contracts/knowledge/standards.lock.json`, com FHIR R5 5.0.0 fixado.

## Skill No Repositório Do App

Skill: `veterinary-clinic/.agents/skills/validate-workspace/SKILL.md`.
Node, Rust e Ruby/Rails executam sequencialmente, sem downloads ou instalações.
Rails usa fonte vazia, SQLite, estado e cache temporários; segredos são gerados
só para esses subprocessos, sem exposição. A fila e seus processos continuam
reais. A raiz temporária é removida ao encerrar.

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
5127 asserções, zero falhas, erros ou casos ignorados.

## Integridade E Fronteiras

Os 720 arquivos de knowledge têm os mesmos SHA-256 do inventário no início
da fase. Nenhum byte do acervo ativo foi alterado. Não há importação, migration,
leitor de formato substituído ou corpus intermediário para DuckDB. A fase 09
reforma os registros; a fase 10 prova leitura direta e escala.

Nenhuma dependência foi adicionada. O código do pipeline Rails/app não é
alterado pela fase de substâncias. `git status --short` do app estava vazio
antes e depois da suíte geral. Nenhuma ferramenta alterou o app.
Logs locais descartáveis: `.work/evidence/phase04/`. Próxima fase:
[05 — Condições](05-conditions.md).
