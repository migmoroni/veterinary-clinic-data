# Validação 03 — Entrega Local Do Validador

Data: 2026-12-04. Resultado: **PASS**.
Base da fase: dados `14811005`, app `ea1fda5`. Código de runtime: commit
`6b80a146f61ffc5a4f56e270f6c695703a5e955c`.

## Artefatos E Proveniência

A pasta `.work/package/delivery/` contém o wheel `vet-knowledge 0.1.0`, oito
wheels de terceiros revisados, `runtime.txt`, `delivery.json` e o corpus separado
`conformance.zip`. O wheel próprio contém 86 membros, sem acervos, fixtures,
Markdown editorial, mídia, ferramentas de desenvolvimento ou DuckDB.

| Identificador | Valor |
| --- | --- |
| Wheel | `vet_knowledge-0.1.0-py3-none-any.whl`, 106.001 bytes |
| SHA-256 do wheel | `13765e6cff8238899f2dd27525873fbfee6a36f906b2e035ccf4b7df164c6f2c` |
| SHA-256 do descritor | `6c2078bffac6c63231025e7130542bb5d8bbb66e3b28867fb66bb1cc13c718c4` |
| `sourceTreeDigest` | `dbea20beec0ee7dc2fda56f0179624a91d9a8a9bae41ee6ff608068d64679abe` |
| `validationContractDigest` | `9ac2e085e575dee8621b65c9a0e9f88bec7349a2bcb971c31b18054be0795008` |
| Protocolo / perfis | 1 / 13 perfis, versão 1 |
| Proveniência | clean; commit acima; epoch 1796424479 |
| Ambiente certificado | CPython 3.14.10 / Linux x86_64; flit_core 4.2.0 / pip 26.3 |

`package:reproduce -- --commit SHA` lê as entradas do commit por Git archive,
constrói dois wheels com pip/Flit em diretórios distintos e compara seus bytes.
Não altera o checkout nem o wheel canônico. O gate compara o código ao commit,
SHA-256, inventário, nomes/tags, identidade, epoch e dependências. Dois testes
adversos demonstraram a necessidade de conferir o epoch; a validação o vincula
ao commit e às evidências de reprodução.

O ambiente `.work/validator-acceptance/` preparado após autorização foi reutilizado.
Seus arquivos correspondem aos nove wheels, com versões e origem regular
conferidas. O RECORD reescrito pelo pip e bytecode gerado não substituem os arquivos
originais. Nenhum pacote foi instalado ou baixado nesta fase; não há editable,
PYTHONPATH, import do checkout ou instalação automática pelos gates.

## Gates Específicos

| Comando | Resultado |
| --- | --- |
| `mise run package:delivery` | PASS — artefatos locais, descritor e corpus separados |
| `mise run package:reproduce -- --commit 6b80a146f61ffc5a4f56e270f6c695703a5e955c` | PASS — executado também pelo teste real de reprodução |
| `mise run check:distribution` | PASS — 19 testes; 15 casos e três interfaces no corpus |
| `mise run check` | PASS — 649 testes, zero skips; 65 schemas, Ruff/formato em 142 arquivos, mypy estrito em 58 arquivos, pip check e diff |
| `mise run check:publication` | PASS — 20 reports: autoria das duas composições, seleções oficiais/teste nos seis idiomas e prontidão integral oficial |
| `mise run check:scale` | PASS — seis estágios, budgets integrais preservados |
| `mise run check:handoff` | PASS — contrato, projeções, evidências e links coerentes |

Os casos do corpus cobrem todos os perfis, documentos/mídia, seis idiomas e erros
de JSON, versão, referência e código Python indevido na fonte. Copiados para fora
do checkout, comparam report completo, identidade e exit code na API, CLI por
argumentos e CLI por stdin. Os testes rejeitam pacote ausente, arquivo alterado,
recurso contratual ausente, identidade incompatível, dependência extra, symlinks,
inventário duplicado, tags incorretas, regra alterada sem novo artefato e epoch
inconsistente. Nenhuma regra autoral foi replicada no material de teste.

## Escala

O ensaio usa o pacote instalado com o mesmo `sourceTreeDigest` e digest normativo
da entrega. Sua execução, realizada durante a extração, é reutilizada porque os
bytes do motor e os budgets permanecem idênticos; a evidência compara as identidades.
Os acervos reais não foram alterados e as fontes grandes temporárias foram removidas.

| Cenário / estágio | Medida | Tempo | Pico RSS |
| --- | --- | --- | --- |
| Metadados / geração | 53.148 entidades; 598.386.687 bytes de JSON | 32,327 s | 116 MiB |
| Metadados / validação | Toda a composição aprovada | 140,341 s | 176 MiB |
| Metadados / leitura DuckDB | 104.651 referências; 13 perfis; todos os manifestos originais | 244,281 s | 544 MiB |
| Mídia / geração | 1.074.993.684 bytes e dois mil arquivos pequenos adicionais | 9,363 s | 78 MiB |
| Mídia / validação | Toda a composição aprovada | 36,721 s | 72 MiB |
| Mídia / leitura DuckDB | 2.004 arquivos pequenos e mídia em fluxo | 48,931 s | 437 MiB |

Limites mantidos: 1.536 MiB RSS por processo, 4 GiB de temporários, 512 MiB no
DuckDB, duas threads e lotes de 64. Nenhum temporário DuckDB foi observado.
A prova mede o motor e a leitura dos dados; não certifica o produtor Rails com o
novo contrato, outras plataformas ou correção clínica dos exemplos.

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
| `mise exec -- ruby -e tests = Dir["test/**/*_test.rb"].sort; abort "Nenhum teste Rails encontrado" if tests.empty?; exec("bin/rails", "test", *tests)` | PASS — 112 testes / 8.176 assertions |
| `mise exec -- bin/rails zeitwerk:check` | PASS |
| `mise exec -- bin/jobs check` | PASS |
| `mise exec -- bin/rubocop` | PASS |

Zero falhas, erros ou skips. Rails usou fonte/estado temporários, segredos não
impressos e Solid Queue real. A raiz temporária foi removida. Os 14 comandos
preservaram o status rastreado do app. As alterações desta fase nos dados são
código de empacotamento/verificação, testes e documentação; nenhuma das três
raízes autorais recebeu alteração. Os pontos de entrada são atualizados após o gate.

Evidências locais: `.work/evidence/knowledge-validator/phase03/`, incluindo
build/descritor/locks, reprodução, matriz de testes, escala, comparação de
identidades e os logs/resultados dos 14 comandos em `workspace/`.

## Handoff

O plano do validador está concluído. Seus resultados comprovam o pacote e a
validade da fonte. A próxima execução é [P01 do produtor](../knowledge-producer/01-producer-contract.md),
que amplia o motor no repositório dos dados. O
[mapa da fase 02](../../../../veterinary-clinic/docs/plans/knowledge-server/phase-02-review.md)
define as provas aproveitadas e a nova fronteira de recebimento no hub.
Geração de pacotes, imagem e integração no app têm aceites próprios pendentes.
