# Validação Da Fase 09

Data: 2026-12-02. Gates dos dados: **PASS**.
Skill `validate-workspace`: **PASS**, com os 14 comandos aprovados. Fase 09 concluída.

## Acervos E Autoria

`knowledge/` é a fonte oficial: 604 entidades em 606 arquivos. Fatos ainda não
conhecidos podem ser omitidos na autoria, sem preencher valores presumidos.
Relações declaradas, tipos, unidades e integridade continuam validados.
A publicação exige os campos e a revisão definidos por cada perfil.

`knowledge-test/` é independente e usa os mesmos schemas: 151 entidades em
271 arquivos, dez perfis, 114 documentos localizados e quatro mídias funcionais
(PNG, WAV, MP4 e PDF). Seus exemplos cobrem publicação nos seis locales e
relações entre domínios; sua finalidade é verificar estrutura e comportamento.
Nomes e dados demonstrativos não comprovam correção científica ou clínica.
Cada raiz resolve suas próprias referências, sem consulta à outra.

Os cinco registros fictícios e os 102 documentos demonstrativos presentes na
fonte foram destinados ao acervo de teste. A hierarquia física de life permanece.
Os caminhos canônicos são `biomedical/substance/` e `clinical/protocol/editorial/`.

A auditoria independente confirma 607 identidades originais preservadas entre
as duas raízes, 575 termos/rótulos não biológicos e os parágrafos dos 102 textos.
A árvore taxonômica duplicada e o marcador de origem variável deixam de ser
entidades selecionáveis: life e o estado explícito da origem representam esses
conceitos. Os protocolos conservam seis intervalos de 21 dias e três de um ano;
não se deduz encerramento ou repetição. Decisões e correspondências:
[revisão do acervo](corpus-review.md) e [revisão temporal](protocol-time-review.md).

O inventário de preservação é evidência da reforma, fora das raízes autorais.
A edição cotidiana usa `knowledge:check` e não exige atualizar um índice global.

## Gates Dos Dados

| Comando | Resultado |
| --- | --- |
| `mise run schemas:check` | PASS — 50 schemas locais |
| `mise run check` | PASS — dependências, schemas, Ruff, formato, mypy estrito, 404 testes e diff |
| `mise run knowledge:check -- --root knowledge --mode authoring` | PASS — 604 entidades |
| `mise run check:corpus` | PASS — ambas as raízes, rótulos autorais e preservação |
| `mise run check:publication` | PASS — seleções explícitas nos seis locales e diagnóstico de prontidão |

Os testes específicos verificam omissão de fatos desconhecidos, rejeição de fatos
inválidos quando presentes, isolamento entre raízes, mercados e classificações
com fonte, finalidade de alvo não presumida, integridade dos períodos e inclusão automática
de novos exemplos no gate de publicação da base de teste.
Após os últimos ajustes de documentação/editor, os seis testes de ferramentas e
links passam novamente.

A seleção oficial de localidades/vocabulários tem 95 entidades publicáveis nos
seis locales. As 151 entidades de teste passam integralmente em cada locale.
A fonte oficial inteira **ainda não está pronta para publicação**: o diagnóstico
de suas 604 entidades encontra 334 pendências por locale, sem omiti-las da seleção:

| Pendência | Quantidade por locale |
| --- | ---: |
| Campos taxonômicos obrigatórios na publicação | 44 |
| Fonte da definição de substância | 15 |
| Natureza da substância | 15 |
| Fonte da definição de organização/produto | 72 |
| Formulação medicinal | 61 |
| Apresentações de produto | 61 |
| Finalidade explícita do alvo | 45 |
| Campos obrigatórios de protocolo | 12 |
| Fontes de protocolo | 9 |

Esses diagnósticos registram trabalho editorial pendente e não aprovam a
publicação desses registros. A autoria incompleta permanece válida.

## Skill No Repositório Do App

Skill: `veterinary-clinic/.agents/skills/validate-workspace/SKILL.md`.
Execução sequencial, com runtimes instalados e sem downloads. Rails usa fonte
vazia, estado, banco, cache e credenciais temporários, removidos ao encerrar.
Os testes mantêm Solid Queue e processos reais. Comandos Ruby/Rails executados
em `apps/hub-server`:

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

Vitest: 211 testes. Rust: 40 testes. Rails: 112 runs, 5172 assertions,
0 failures, 0 errors, 0 skips. Versões: Node 22.21.1, pnpm 11.28.12,
Rust/Cargo 1.95.0, Ruby 4.0.10, RubyGems/Bundler 4.0.20 e Rails 8.1.4.1.
O status do app está vazio antes e depois; nenhum arquivo rastreado foi alterado
pela auditoria. A configuração Solid Queue passa usando a configuração padrão,
com aviso de ausência de `config/recurring.yml`.

## Entrega E Próxima Fase

Evidências locais: `.work/evidence/phase09/`, com baseline de hashes, auditoria
independente, relatórios dos dados e resultados/versões/logs do workspace.
Não há migration, compatibilidade com formatos substituídos ou acervo
intermediário para alimentar o DuckDB.

A próxima etapa é [10 — Escala e entrega](10-scale-and-handoff.md): comprovar a
leitura direta pelo DuckDB, escala e contrato de entrada para o servidor.
A validação Rails acima cobre seu código atual; não comprova consumo do acervo
reformado. A adaptação de Rails, SQLite e app começa após concluir a reforma.
