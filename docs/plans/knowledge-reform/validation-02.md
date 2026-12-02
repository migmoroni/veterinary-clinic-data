# Validação Da Fase 02

Data: 2026-12-01. Resultado dos gates e da skill `validate-workspace`: **PASS**.

## Fonte De Conhecimento

| Comando | Resultado | Evidência |
| --- | --- | --- |
| `mise run schemas:check` | PASS | 24 schemas, referências e registros locais |
| `mise run check:shared` | PASS | 26 testes de vocabulários e geografia |
| `mise run check` | PASS | pip check, schemas, Ruff, formato, mypy estrito, 84 testes e diff |

A prova cobre identidade local/global, escopos, agrupadores e opções, eixos
qualificados, cardinalidades, correspondências entre vocabulários, rótulos por
locale e publicação fechada sob dependências. Geografia comprova códigos ISO
revisados, tipo/pai/país, códigos duplicados, limites WGS 84, ciclos e cadeia
de 1.050 regiões sem recursão. Origem, cobertura e jurisdição usam campos distintos.

Os schemas foram validados antes da lógica; testes adicionados antes das regras
falharam pela ausência da implementação. Os 52 testes comuns da fase 01 também
passam no contrato vigente. A CLI valida os modelos com os perfis de produção.
Nenhuma dependência nova foi instalada ou alterada nesta fase.

Contrato e matriz: [shared-contract.md](../../shared-contract.md).
O subconjunto ISO cobre BR, US e BR-SP. Não representa uma lista mundial; sua
ampliação será revisada antes de aplicar os perfis aos demais países do acervo.
A semântica/cardinalidade dos eixos clínicos é definida nas fases dos consumidores.

## Skill No Repositório Do App

`veterinary-clinic/.agents/skills/validate-workspace/SKILL.md`, suíte completa.
Versões verificadas: Node 22.21.1, pnpm 11.28.12, rustc/Cargo 1.95.0,
Ruby 4.0.10, RubyGems/Bundler 4.0.20 e Rails 8.1.4.1. Dependências já instaladas,
sem downloads automáticos; Cargo offline.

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

Vitest: 211 testes; Rust: 40 testes; Rails: 111 testes e
6612 asserções, sem falhas, erros ou casos ignorados.

Rails usou fonte vazia, estado e SQLite temporários, segredos gerados só para
esses subprocessos, Bundler frozen e cache temporário. Os testes mantiveram
a fila e processos reais. A raiz temporária foi removida no encerramento.

## Integridade E Escopo

Os 720 arquivos de `knowledge/` foram comparados por SHA-256 com o inventário
anterior à fase: todos permanecem idênticos. Não há importador, conversor de
corpus, suporte a formatos substituídos ou alteração no pipeline Rails/app.
A fonte real é reformada na fase 09; escala e DuckDB ficam para a fase 10.

A correção autorizada em `apps/hub-server/test/jobs/knowledge_build_job_test.rb`
lê `/proc` diretamente e trata `ENOENT`/`ESRCH` como processo encerrado. Seus
14 testes específicos passaram, com 132 asserções; o RuboCop também. Na suíte
geral, o status do app permaneceu restrito a esse arquivo, sem alterações
produzidas pelas ferramentas. No repositório de dados, as alterações da fase se limitam a contratos, verificações, fixtures, modelos
e documentação. Um `LICENSE.md` não rastreado apareceu durante a execução;
foi preservado fora das alterações e commits desta implementação.

Evidência local descartável: `.work/evidence/phase02/`, incluindo códigos de
saída, logs e versões. Próxima fase: [03 — Life](03-life.md).
