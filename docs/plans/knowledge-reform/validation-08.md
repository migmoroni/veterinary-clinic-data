# Validação Da Fase 08

Data: 2026-12-02. Gates dos dados: **PASS**.
Skill `validate-workspace`: **PASS**, com os 14 comandos aprovados. Fase 08 concluída.

## Contrato E Casos Verificados

49 schemas locais e 61 testes específicos de protocolos. Schemas e 25 entidades
sintéticas foram validados antes da lógica. A primeira execução sem implementação
teve 39 falhas e 7 erros em 51 testes, incluindo subcasos. A revisão ampliou os
casos de encerramento, fontes, quantidades e referências.

O autor confirma que o protocolo é um molde para organizar a sequência no app.
Cada período é a espera até o próximo item informado. `steps` é a única ordem
autoral, com IDs locais estáveis. `intervalToNext` pertence à origem; uma
referência de retorno `ending.fromStepId` resolve no próprio molde. Reordenar ou
traduzir altera apresentação/sequência, preservando as identidades autorais.
A [ADR 012](adr/012-clinical-templates.md) define a materialização no banco privado
com estrutura própria; a [validação do ajuste](validation-clinical-templates.md)
registra os gates do contrato atual.

`ending` declara parada ou retorno explícito, com repetição finita ou contínua.
Não há repetição inferida pelo último prazo. Um período final sem sucessor definido
permanece válido como rascunho e bloqueia publicação; seus valores são revistos
na fase 09. O validador não gera aplicações, prescrições ou agenda de pacientes.

Calendário civil e tempo decorrido usam tipos discriminados. Idade de início,
intervalos e duração têm campos próprios, sem conversão automática. `context.age`
de life adota o mesmo tipo temporal canônico. Não há leitura dupla do campo.
Faixas invertidas, unidade ausente, quantidade não positiva, mês de calendário
tratado como dias fixos, retorno ausente e parada com intervalo final são recusados.

Opções de produtos/substâncias, indicações e população usam referências tipadas
com fontes. Produto é medicinal; apresentação resolve no seu proprietário; táxon
direto precisa ser aceito. Quantidades administradas têm alvo, unidade, fonte e,
quando publicadas, via. Fração administrada não é contagem de embalagem. Papel
clínico da etapa é opcional e não deriva do rótulo ordinal. Não há cálculo de dose,
concentração, equivalência química ou interpretação clínica da sequência.

Publicação recebe seleção explícita e locale, exige revisão declarada, fontes,
população, opções, início, encerramento e rótulos/intervalos das etapas. Todas as
dependências pertencem à seleção. Rascunho selecionado não desaparece. Markdown e
mídia são opcionais, mas passam por seu contrato quando presentes. O validador
verifica declarações editoriais; os exemplos são sintéticos e não são recomendações
clínicas ou prova de revisão científica real.

Contrato: [protocols-contract.md](../../protocols-contract.md).
Semântica: [revisão temporal](protocol-time-review.md).
Decisão: [ADR 011](adr/011-protocol-sequence-time.md).
Modelos: [autoria de protocolos](../../../authoring/examples/protocols/README.md).

## Gates Dos Dados

| Comando | Resultado |
| --- | --- |
| `mise run schemas:check` | PASS — 49 schemas |
| `mise run check:protocols` | PASS — 61 testes |
| `mise run check` | PASS — pip check, schemas, Ruff, formato, mypy estrito, 392 testes e diff |

## Skill No Repositório Do App

Skill: `veterinary-clinic/.agents/skills/validate-workspace/SKILL.md`.
Execução sequencial com runtimes instalados e sem downloads. Rails usa fonte
vazia, estado, banco, cache e credenciais temporários. Os testes mantêm Solid
Queue e processos reais; a raiz temporária é removida ao encerrar.

Comandos Ruby/Rails executados em `apps/hub-server`:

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

Vitest: 211 testes. Rust: 40 testes. Rails: 112 runs, 5303 assertions,
0 failures, 0 errors, 0 skips. O ensaio de escala integra a suíte Rails;
a prova de escala da fonte reformada permanece na fase 10.
Versões conferidas: Node 22.21.1, pnpm 11.28.12, Rust/Cargo 1.95.0,
Ruby 4.0.10, RubyGems/Bundler 4.0.20 e Rails 8.1.4.1.
O status do app está vazio antes/depois; as ferramentas não alteram arquivos
rastreados. O app e o servidor não são adaptados aos novos contratos nesta fase.


## Integridade E Handoff

Os 720 arquivos ativos preservam seus SHA-256. O acervo é reformado na fase 09; não há migration, conversor, compatibilidade,
acervo intermediário ou mudança nos planos knowledge-server. A prova de leitura
direta com DuckDB e escala pertence à fase 10. Evidências locais ao encerrar:
`.work/evidence/phase08/`. Próxima: [09 — Reforma do acervo](09-corpus-reform.md).
