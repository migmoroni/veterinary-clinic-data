# Validação Da Fase 05

Data: 2026-12-01. Gates dos dados: **PASS**. Skill `validate-workspace`:
**PASS** em todos os 14 comandos.

## Gates Dos Dados

| Comando | Resultado | Evidência |
| --- | --- | --- |
| `mise run schemas:check` | PASS | 34 schemas, referências e registros locais |
| `mise run check:conditions` | PASS | 45 testes específicos |
| `mise run check` | PASS | pip check, schemas, Ruff, formato, mypy estrito, 200 testes e diff |

Os schemas foram validados antes da lógica. A execução inicial dos 42 testes,
com todas as fixtures válidas em seus schemas, registrou 52 falhas, incluindo
subcasos, pela ausência das regras. A revisão acrescentou casos de classificação
sobreposta, contexto por data, ordem de lugares e whitespace em codificação.
Os 155 testes dos contratos anteriores permanecem aprovados.

## Contrato E Provas

A fixture reúne 12 entidades sintéticas: duas condições, três táxons aceitos
em um gênero também aceito, um sinônimo, um grupo veterinário, uma substância,
dois vocabulários e um lugar ISO. Uma condição não tem código; a outra demonstra
sistema fictício, edição, relação externa, fontes e contexto de classificação.
Não contém uma terminologia médica real ou orientação clínica.

Referências exercitam múltiplos táxons relevantes, agente biológico separado da
doença, substância causal, fontes locais e destinos ausentes/de perfil errado.
Grupo veterinário não substitui táxon; sinônimo não é corrigido silenciosamente.
Mesmo alvo no mesmo papel não se repete com outra fonte. Papéis distintos
continuam distintos. Não há relação terapêutica ou dose inferida da causalidade.

Categorias têm eixo e cardinalidade definidos. Classificações exigem fonte e
contexto explícito; jurisdição exige lugar e data completa. Os testes recusam
sobreposição de conceitos no mesmo contexto mesmo com seleção parcial, fonte
ou ordem de lugares diferentes. Datas distintas permanecem afirmações distintas.
A ferramenta não reconhece ou confirma legislação a partir do texto do conceito.

Correspondências exigem relação, sistema, código, edição e fonte. As cinco
relações suportadas preservam significado distinto. SNOMED/VetSCT valida sintaxe,
URI da edição, data possível, ausência de whitespace e presença de origem e
condições de uso na fonte. Não consulta conceitos, verifica checksum SCTID ou
autoriza redistribuição. Códigos SNOMED não podem omitir relação usando o envelope.

Autoria aceita rascunho sem código, tradução ou fontes inventadas. Publicação
exige fonte da definição, locale e fechamento das dependências. O roteiro tem
descrição e referências obrigatórias por idioma; sinais, diagnóstico, manejo e
prevenção são opcionais conforme o conteúdo. A sintaxe documental e a sua prova
pertencem à fase 07. Até essa verificação existir, publicar uma condição falha
com `condition.publication_editorial`. O teste prova essa recusa, não uma revisão
clínica nem uma aprovação editorial baseada apenas em metadados.

Exemplos mínimo e enriquecido passam pela CLI de produção. Mover uma entidade
ou mudar nomes preserva seu ID. Um teste proíbe conexões externas na validação.

Contrato e fontes primárias: [conditions-contract.md](../../conditions-contract.md).
Decisão: [ADR 008](adr/008-condition-monographs.md). Padrões e termos consultados
estão em `src/vet_knowledge/contracts/knowledge/standards.lock.json`.

## Skill No Repositório Do App

Skill: `veterinary-clinic/.agents/skills/validate-workspace/SKILL.md`.
Node, Rust e Ruby/Rails executam sequencialmente, com as versões já instaladas,
sem downloads. Rails usa fonte vazia, estado, SQLite, cache e credenciais
temporários; os segredos não aparecem nos logs. Solid Queue e seus processos
continuam reais. O ambiente temporário é removido ao encerrar.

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

Vitest: 211 testes; Rust: 40; Rails: 111 testes. Todos aprovados, sem falhas, erros ou testes ignorados. As asserções e tempos constam nos logs.

## Integridade E Handoff

Os 720 arquivos de `knowledge/` preservam seus SHA-256. A reforma do acervo é
na fase 09; leitura direta DuckDB e escala são provadas na fase 10. Não há
conversor, migration, acervo intermediário ou suporte a formatos substituídos.
Nenhuma dependência foi adicionada. Não há alteração de código ou planos no app.

O `git status --short` do app estava vazio antes e depois da skill.
Nenhuma ferramenta alterou arquivos rastreados do app.

Logs locais: `.work/evidence/phase05/`. Próxima fase:
[06 — Fabricantes e produtos](06-catalog.md).
