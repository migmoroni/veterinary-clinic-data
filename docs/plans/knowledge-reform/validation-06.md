# Validação Da Fase 06

Data: 2026-12-02. Gates dos dados: **PASS**. Skill `validate-workspace`:
**FAIL**: 13 comandos PASS e 1 FAIL, na suíte Rails.

## Gates Dos Dados

| Comando | Resultado | Evidência |
| --- | --- | --- |
| `mise run schemas:check` | PASS | 41 schemas, referências e registros locais |
| `mise run check:catalog` | PASS | 63 testes específicos |
| `mise run check` | PASS | pip check, schemas, Ruff, formato, mypy estrito, 263 testes e diff |

A especificação define exemplos concretos antes dos schemas. Os contratos foram
validados antes da lógica; as fixtures também passam em seus próprios schemas.
A execução inicial dos 60 testes registrou 67 falhas e 9 erros, incluindo
subcasos, pela ausência das regras e do helper de referências de subitens.
A revisão acrescentou três testes de GTIN, dimensões e publicação com proprietário
selecionado. Os 200 testes dos contratos anteriores permanecem aprovados.

## Unidade De Identidade E Provas

`catalog.organization` é reutilizável por vários produtos e papéis. Fabricante,
titular da marca e distribuidor são vínculos com fonte; autoridade e titular de
autorização são declarações do vínculo regulatório contextualizado. Não há lista
inversa de produtos nem capacidades duplicadas na organização.

`catalog.product` distingue general e medicinal. Uma preparação medicinal tem
uma formulação inline, com ingredientes, papéis e razões conhecidas. Composição,
forma ou concentração diferente tem outro ID de produto. Apresentações da mesma
preparação têm IDs locais e compartilham a composição. Componentes também têm
IDs locais, em espaço de nomes separado. O validador não compara revisões para
determinar se uma edição é correção de fato ou outra preparação física.

As 22 entidades da fixture incluem quatro organizações, produto comum sem GTIN,
medicamento combinado, outra concentração, duas substâncias, três registros life,
uma condição, sete vocabulários e dois lugares. São conteúdos sintéticos, sem
alegação clínica ou autorização regulatória real.

Os testes recusam papel incompatível com o vínculo, fonte ausente, perfil de
FK errado, alvos inexistentes, repetição de papel, componente/apresentação
repetidos, duplicação ambígua de substância e classificações do eixo errado.
Doença, táxon e grupo de alvos continuam domínios distintos; aplicabilidade e
alvo taxonômico exigem táxon aceito, sem resolver sinônimo automaticamente.

Força é razão explícita da preparação fornecida; conteúdo por embalagem primária
e contagem de embalagens são outros campos. Provas exercitam volume, massa e
contagem, quantidades positivas, unidades incompatíveis e valores da mesma
dimensão sem reescrever o JSON. Não se calcula dose, potência, diluição, sal/base
ou concentração após preparo por suposição. Força desconhecida pode faltar.

GTIN aceita texto de 8/12/13/14 dígitos, preserva zeros e valida checksum.
Colisões são recusadas entre duas apresentações, produtos e representações
preenchidas até 14 dígitos. GLN de parte é opcional, tem checksum e não pode ser
reivindicado por duas organizações. Esses testes não confirmam atribuição a
um produto/empresa. GTIN não entra no cabeçalho do produto.

Autorizações usam sistema/código, autoridade, titular, jurisdição e escopo.
As fixtures têm Brasil e EUA, sem campos fixos por país. Escopo de apresentação
resolve IDs locais; disponibilidade na apresentação exige lugar/data/status/fonte
e não infere situação regulatória. Duplicações conflitantes são erros.

Referências `(productId, presentationId)` e `(productId, componentId)` resolvem
o proprietário correto e o subitem do tipo certo. Reordenação ou tradução não
muda o vínculo. Consumidor sintético prova publicação com seleção fechada,
rejeição de proprietário ausente/de perfil errado e dependência não selecionada.

Autoria permite rascunhos. Publicação exige fonte, nome por locale, apresentações
e prontidão estrutural medicinal, incluindo componente active. Nomes de embalagens
não têm fallback. A dependência de uma condição continua sujeita à comprovação
editorial dela na fase 07. Integridade/publicação estrutural não é revisão
clínica ou regulatória. Modelos mínimo e enriquecido passam pela CLI de produção;
um teste impede conexões externas durante a validação.

Contrato, matriz e fontes: [catalog-contract.md](../../catalog-contract.md).
Decisão: [ADR 009](adr/009-catalog-identity.md). Termos efetivos consultados ficam
em `contracts/knowledge/standards.lock.json`.

## Skill No Repositório Do App

Skill: `veterinary-clinic/.agents/skills/validate-workspace/SKILL.md`.
Node, Rust e Ruby/Rails executam sequencialmente com versões instaladas,
sem downloads. Rails usa fonte vazia, SQLite, estado, cache e credenciais
temporários; segredos não são impressos. Solid Queue e processos dos testes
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
| `mise exec -- ruby -e 'tests = Dir["test/**/*_test.rb"].sort; abort "Nenhum teste Rails encontrado" if tests.empty?; exec("bin/rails", "test", *tests)'` | FAIL |
| `mise exec -- bin/rails zeitwerk:check` | PASS |
| `mise exec -- bin/jobs check` | PASS |
| `mise exec -- bin/rubocop` | PASS |
| Comandos restantes da skill | Em execução |


## Falha Rails E Diagnóstico

A suíte completa executou 111 testes e 5012 asserções, com 1 falha, 0 erros e
0 casos ignorados. Os oito comandos Node/Rust e os cinco outros comandos
Ruby/Rails passaram. O aplicativo estava com `git status --short` vazio antes
e depois da skill; nenhum código dele foi alterado nesta fase.

Falha: `EditorialBuildTest#test_editorial_source_paths_and_record_order_do_not_alter_public_content_or_duplicate_objects`,
em `apps/hub-server/test/integration/editorial_build_test.rb:163`, reportada na
asserção auxiliar da linha 238. Um build esperado como succeeded retornou failed
com `invalid_pipeline_result`. O ensaio de escala e os demais testes prosseguiram.
A execução isolada de `test/integration/editorial_build_test.rb` passou: 6 testes,
657 asserções, nenhum caso ignorado. Isso não anula a falha da suíte completa.

A inspeção identificou uma condição de corrida concreta no monitor:
`app/services/knowledge/pipeline_process.rb:99` enumera arquivos e depois chama
lstat; desaparecimento fora de `.spill` resulta em `invalid_pipeline_result`.
`pipeline/src/build.py:495` cria o SQLite diretamente no staging final com
`journal_mode = DELETE` na linha 505; um commit remove seu journal normalmente.

Um ensaio sem modificar o app criou um SQLite real, iniciou uma transação e
confirmou-a entre a listagem e a inspeção do journal. Resultado:

| SQLite | Integridade | Journal removido pelo commit | Monitor |
| --- | --- | --- | --- |
| No staging final | ok | Sim | invalid_pipeline_result |
| Dentro de .spill | ok | Sim | accepted |

O ensaio comprova a corrida para uma operação válida. Sua relação causal com a
falha original é uma hipótese sustentada pelo código e pelo erro, a confirmar
com correção e nova execução completa; a primeira execução não registrou o
stack interno que originou o código público. O rastreamento isolado observou
somente a remoção permitida de build.duckdb no scratch, sem falha inesperada.
Não se declara causa original definitivamente confirmada nem aprovação geral.

Correção proposta: produzir o SQLite em `.spill`, fechar/verificar o banco e
publicar o arquivo concluído no staging final. Manter a rejeição de artefato final
desaparecido, symlinks e excessos de limites. Incluir regressão para o commit do
journal durante a inspeção, rodar testes afetados e repetir a skill completa.
Não é necessário instalar dependências.

A alteração do app depende de orientação explícita do usuário: a skill
`veterinary-clinic/.agents/skills/validate-workspace/SKILL.md`, em Decidir Sobre
Correções, determina não tocar em falhas preexistentes ou fora do escopo sem
autorização expressa. A fase dos dados não altera o servidor para contornar o gate.

## Integridade E Handoff

Os 720 arquivos de knowledge preservam seus SHA-256. Nenhuma dependência
foi adicionada. Não há mudança de código ou planos no app, conversor, migration,
leitor de formato substituído ou corpus intermediário para DuckDB.
A reforma da fonte é na fase 09; a leitura direta e a escala são provadas na 10.

Logs locais: `.work/evidence/phase06/`. A fase 06 está implementada, com gates
específicos aprovados, e aguarda resolução/aprovação do gate geral. A fase
[07 — Editorial, idiomas e mídia](07-editorial-and-media.md) começa após esse fechamento.
