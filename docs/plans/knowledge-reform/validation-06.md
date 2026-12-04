# Validação Da Fase 06

Data: 2026-12-02. Gates dos dados: **PASS**. Skill `validate-workspace`:
**PASS**, com os 14 comandos aprovados. Fase 06 concluída.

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
em `src/vet_knowledge/contracts/knowledge/standards.lock.json`.

## Correção Autorizada No App

O usuário autoriza corrigir normalmente falhas fora do escopo durante o plano
atual. A correção do gate não adapta o servidor aos novos contratos dos dados.
Não há instalação de dependências.

O pipeline produz cada SQLite e seu journal dentro de `.spill`. Após commit,
fechamento, integridade, FKs, fsync e SHA-256, move somente o arquivo concluído
para o staging final. Um catálogo existente é recusado. O monitor conserva a
rejeição de artefatos finais desaparecidos, symlinks e limites excedidos.

A regressão Python lista um journal SQLite real, confirma a transação antes do
lstat e verifica que a remoção ocorre exclusivamente no scratch. Esse teste
falha no produtor sem a correção e passa com ela. Também prova ausência do
artefato final durante commit/hash e confere o hash e a integridade publicados.
A regressão Rails executa o commit entre glob/lstat no monitor de produção.
Não se afirma que o stack da primeira falha editorial foi identificado; a corrida
é reproduzida deterministicamente e a suíte completa corrigida passa.

| Comando específico em apps/hub-server | Resultado |
| --- | --- |
| `pipeline/.venv/bin/python -m unittest discover -s pipeline/tests -p 'test_*.py' -v` | PASS — 6 testes |
| `pipeline/.venv/bin/ruff check pipeline` | PASS |
| `pipeline/.venv/bin/mypy --strict pipeline/src` | PASS |
| `mise exec -- bin/rails test test/services/pipeline_process_test.rb` | PASS — 7 testes, 19 asserções |
| `mise exec -- bin/rails test test/integration/editorial_build_test.rb` | PASS — 6 testes, 613 asserções |
| Bundler, schema temporário e RuboCop de cada execução Rails específica | PASS |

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
| `mise exec -- ruby -e 'tests = Dir["test/**/*_test.rb"].sort; abort "Nenhum teste Rails encontrado" if tests.empty?; exec("bin/rails", "test", *tests)'` | PASS |
| `mise exec -- bin/rails zeitwerk:check` | PASS |
| `mise exec -- bin/jobs check` | PASS |
| `mise exec -- bin/rubocop` | PASS |

Vitest: 211 testes. Rust: 40 testes. Rails: 112 runs, 5118 assertions, 0 failures, 0 errors, 0 skips.
O ensaio de escala com corpus superior a 1 GiB está incluído na suíte Rails.
As versões conferidas com os contratos são Node 22.21.1, pnpm 11.28.12,
Rust/Cargo 1.95.0, Ruby 4.0.10, RubyGems/Bundler 4.0.20 e Rails 8.1.4.1.
Python 3.14.10 e DuckDB 2.0.1 são verificados pelo pipeline real.
O `git status --short` do app está vazio antes e depois da skill, executada
após o commit da correção; as ferramentas não alteram arquivos rastreados.

## Integridade E Handoff

Os 720 arquivos de knowledge preservam seus SHA-256. Nenhuma dependência
é adicionada. A correção do app trata a publicação temporária do SQLite;
os planos knowledge-server e a adaptação do servidor aos dados não mudam.
Não há conversor, migration, leitor de formato substituído ou corpus intermediário
para DuckDB. A reforma da fonte ocorre na fase 09; leitura direta e escala na 10.

Logs locais: `.work/evidence/phase06/`, incluindo `workspace-validation-corrected/`
e os testes Rails específicos. A fase 06 está concluída. Próxima:
[07 — Editorial, idiomas e mídia](07-editorial-and-media.md).
