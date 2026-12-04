# Validação 02 — Motor Instalado E Autoria

Data: 2026-12-04. Resultado: **PASS**.
Base: dados `ac2aac34`, app `74e4458`; implementação `6b80a146`.

## Entrega

`vet-knowledge 0.1.0` contém 22 módulos Python, 58 recursos JSON, `py.typed`,
licença e metadados. Os schemas normativos são recursos do pacote, sem cópia
fora dele. As ferramentas, testes, editor, documentação e handoff consomem os
caminhos atuais. Não há reexports, leitor de compatibilidade ou migration.

API tipada e CLI validate/request/describe executam o mesmo núcleo. A chamada
supervisionada verifica a identidade antes da fonte; separa fonte inválida,
invocação, falha interna e identidade incompatível. Diagnósticos são limitados
explicitamente. Mídia vai a um sink tipado ou inventário JSONL em fluxo, externo
à fonte, com temporário exclusivo, fsync e substituição atômica.

O build usa flit_core/pip preparados, offline, sem backend próprio. `.venv/` e
`.work/validator-acceptance/` receberam o wheel regular após autorização livre,
incluindo reinstalações para correções, sempre com hash. Os gates não instalam.
O aceite executa com `-I -B` fora do checkout e verifica a origem dos imports.
A aceitação passou no snapshot de desenvolvimento e foi repetida no wheel do
commit limpo `6b80a146f61ffc5a4f56e270f6c695703a5e955c`. Os bytes do código e dos
schemas são idênticos; a segunda instalação registra a proveniência desse commit.
Três builds independentes têm SHA-256
`13765e6cff8238899f2dd27525873fbfee6a36f906b2e035ccf4b7df164c6f2c`
e 106001 bytes. A pasta de entrega e sua conformidade pertencem à fase 03.

## Gates Dos Dados

| Comando | Resultado |
| --- | --- |
| `mise run package:build` | PASS — wheel offline e SHA-256 registrado |
| `mise run check:package` | PASS — 22 provas isoladas, 13 perfis, mídia, protocolo, identidade, 100 mil IDs e limites |
| `mise run check` | PASS — 630 testes sem skips, 64 schemas; Ruff/formato em 139 arquivos, mypy estrito em 55 arquivos; pip check e diff |
| `mise run check:publication` | PASS — duas composições, seleções oficiais e seis idiomas |
| `mise run check:duckdb` | PASS — originais, exemplos, projeções e testemunhos SQL |
| `mise run check:handoff` | PASS — lock canônico, projeções e evidência coerentes |

Os 579 testes de domínio preservam suas expectativas, adaptados ao pacote e ao
protocolo atual. A auditoria AST confirma lógica idêntica, após ajuste de imports,
em 13 módulos de domínio/leitura. Infraestrutura, recursos e interfaces têm
provas adicionais. Nenhum arquivo dos três acervos foi alterado.

A primeira regressão detectou consumidores da CLI lendo o campo substituído,
exit code de destino inválido e mensagens de combinadores que despejavam objetos.
Esses pontos foram corrigidos sem relaxar regras de domínio. O leitor rejeita
Unicode inválido também em chaves. O JSON Pointer usa uma expressão sem
particionamento ambíguo, com prova de rejeição em subprocesso com timeout.

## Validate Workspace

Skill: [validate-workspace](../../../../veterinary-clinic/.agents/skills/validate-workspace/SKILL.md).
Node 22.21.1, pnpm 11.22.0, Rust/Cargo 1.95.0, mise 2026.11.15,
Ruby 4.0.10, Rails 8.1.4.1, Bundler/RubyGems 4.0.20 e Python 3.14.10.

| Comando | Resultado |
| --- | --- |
| `git diff --check` | PASS |
| `pnpm check` | PASS |
| `pnpm test:run` | PASS — 211 testes |
| `pnpm build` | PASS |
| `cargo fmt --all -- --check` | PASS |
| `cargo check --workspace --all-targets` | PASS |
| `cargo clippy --workspace --all-targets -- -D warnings` | PASS |
| `cargo test --workspace --all-targets` | PASS — 40 testes |
| `mise exec -- bundle check` | PASS |
| `mise exec -- bin/rails hub:db:init` | PASS |
| `mise exec -- ruby -e tests = Dir["test/**/*_test.rb"].sort; abort "Nenhum teste Rails encontrado" if tests.empty?; exec("bin/rails", "test", *tests)` | PASS — 112 testes / 6.596 assertions |
| `mise exec -- bin/rails zeitwerk:check` | PASS |
| `mise exec -- bin/jobs check` | PASS |
| `mise exec -- bin/rubocop` | PASS |

Zero falhas, erros ou skips no gate geral. Rails usou fonte/estado temporários,
segredos não impressos e Solid Queue real; a raiz temporária foi removida.
As ferramentas não alteraram arquivos rastreados do app: o diff documental
prévio permaneceu idêntico. A referência contratual é atualizada para o novo
caminho dos schemas; os pontos de entrada são atualizados após o gate.

Evidências locais: `.work/evidence/knowledge-validator/phase02/` e
`.work/package/`, incluindo build, hashes, inventário AST, testes e logs.
Os oito wheels de runtime foram recuperados do cache com os mesmos hashes do
lock, sem novo download. A entrega não certifica outras plataformas além de
CPython 3.14.10 / Linux x86_64.

Próxima: [03 — Entrega](03-release-and-handoff.md). O hub ainda depende das suas
fases 02/03 para fixar e executar o motor, integrar a captura/build e remover as
regras autorais substituídas. Estes gates não afirmam que essa integração existe.
