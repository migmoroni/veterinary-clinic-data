# Inventário Do Motor De Knowledge

Inventário da fase 01, sobre o commit `eb8c80cd`, com 26 módulos em `tools/`,
50 arquivos JSON de produção (48 schemas, registro e lock) e 579 testes em
20 arquivos. Os novos testes do protocolo são adicionais. Este inventário
delimita a extração da fase 02; não indica que os arquivos já foram movidos.

## Módulos

| Módulo atual em tools | Destino | Responsabilidade | Imports internos |
| --- | --- | --- | --- |
| `__init__.py` | `tools/__init__.py` | Pacote das ferramentas locais | — |
| `catalog.py` | `src/vet_knowledge/catalog.py` | Organizações, produtos, apresentações e composição | `tools.io`, `tools.life`, `tools.model`, `tools.product_regulatory`, `tools.shared`, `tools.sources` |
| `cli.py` | `src/vet_knowledge/cli.py` | Subcomandos validate/request/describe e saída do protocolo | `tools.io`, `tools.model`, `tools.schemas`, `tools.sources`, `tools.validation` |
| `conditions.py` | `src/vet_knowledge/conditions.py` | Monografias e relações de condições | `tools.io`, `tools.life`, `tools.model`, `tools.shared`, `tools.sources` |
| `corpus.py` | `tools/corpus.py` | Gates dos acervos e inventário de preservação | `tools.io`, `tools.schemas`, `tools.sources`, `tools.validation` |
| `editorial.py` | `src/vet_knowledge/editorial.py` | Seções, CommonMark, links, recursos, direitos e publicação | `tools.io`, `tools.media`, `tools.model`, `tools.schemas`, `tools.sources` |
| `gates.py` | `tools/gates.py` | Runner Ruff/mypy/testes; incluir src/ após extração | — |
| `handoff.py` | `tools/handoff.py` | Fingerprint da entrega dos dados, SQL e documentação | `tools.io`, `tools.reading_source`, `tools.schemas` |
| `io.py` | `src/vet_knowledge/io.py` | Leitura segura, JSON e diagnósticos | — |
| `life.py` | `src/vet_knowledge/life.py` | Táxons, classificações de raças e objetos life.entry | `tools.io`, `tools.model`, `tools.shared`, `tools.sources`, `tools.values` |
| `media.py` | `src/vet_knowledge/media.py` | Leitura em fluxo, MIME/cabeçalhos e hashes | `tools.io` |
| `model.py` | `src/vet_knowledge/model.py` | Fatos, referências, entidades e relatório tipados | `tools.io` |
| `product_regulatory.py` | `src/vet_knowledge/product_regulatory.py` | Conceitos e declarações regulatórias por jurisdição | `tools.io`, `tools.model`, `tools.sources` |
| `protocols.py` | `src/vet_knowledge/protocols.py` | Templates de sequência e produtos/intervalos | `tools.catalog`, `tools.io`, `tools.life`, `tools.model`, `tools.sources`, `tools.values` |
| `reading.py` | `tools/reading.py` | Prova DuckDB dos arquivos originais e fidelidade das projeções | `tools.io`, `tools.reading_source`, `tools.schemas`, `tools.validation` |
| `reading_gate.py` | `tools/reading_gate.py` | Runner e evidência agregada da prova de leitura | `tools.handoff`, `tools.io`, `tools.reading` |
| `reading_source.py` | `tools/reading_source.py` | Snapshots/hashes para testemunhos da prova; usa leitura segura do pacote | `tools.io`, `tools.sources`, `tools.validation` |
| `scale.py` | `tools/scale.py` | Geradores/medição dos budgets; não integra runtime | `tools.io`, `tools.reading`, `tools.reading_source`, `tools.schemas`, `tools.validation` |
| `schemas.py` | `src/vet_knowledge/schemas.py` | Schemas/registry instalados; separar main de gate em tools/schema_gate.py | `tools.io` |
| `shared.py` | `src/vet_knowledge/shared.py` | Vocabulários, localidades e referências comuns | `tools.io`, `tools.model`, `tools.sources` |
| `sources.py` | `src/vet_knowledge/sources.py` | Composição editorial + taxonomias e papéis de cada raiz | `tools.io` |
| `substances.py` | `src/vet_knowledge/substances.py` | Naturezas e relações das substâncias | `tools.io`, `tools.model`, `tools.sources`, `tools.taxonomies` |
| `taxonomies.py` | `src/vet_knowledge/taxonomies.py` | MeSH e ChEBI, caminhos, pais, identidade dos conceitos | `tools.io`, `tools.model`, `tools.sources` |
| `testing.py` | `tools/testing.py` | Runner unittest sem skips/expected failures | — |
| `validation.py` | `src/vet_knowledge/validation.py` | Uma execução das regras/índices; núcleo interno para testes explícitos | `tools.catalog`, `tools.conditions`, `tools.editorial`, `tools.io`, `tools.life`, `tools.model`, `tools.product_regulatory`, `tools.protocols`, `tools.schemas`, `tools.shared`, `tools.sources`, `tools.substances`, `tools.taxonomies` |
| `values.py` | `src/vet_knowledge/values.py` | Intervalos e valores compartilhados | `tools.io` |

As 17 responsabilidades do motor importam somente stdlib, jsonschema,
referencing, markdown-it-py e módulos do próprio motor. Não há ciclos com
`tools/`. `schemas.main` é gate do repositório; ao extraí-lo, criar a tarefa
correspondente sem um módulo de reexport. Remover `tools.cli` e atualizar
as tarefas para `python -m vet_knowledge`. `tools.reading_source` permanece
prova de desenvolvimento; seu `discover` usa o núcleo do pacote.

## Recursos E Consumidores

| Consumidor/recurso | Ação obrigatória na fase 02 |
| --- | --- |
| `contracts/knowledge/` | Mover os 50 JSON para o pacote, atualizar paths em profiles.json e refs que partem da raiz; sem cópia no caminho removido |
| `src/vet_knowledge/contracts/validation/` | Conservar schemas e protocol.json no pacote e verificar os refs locais |
| `tools/schemas.py`, `SchemaStore`, `Catalog` | Resolver recursos instalados; fixtures extras somente na API interna de testes |
| `tests/contracts/` | Permanecer nos testes, fora do registro e wheel de produção |
| `tools/cli.py`, `mise.toml` | Substituir entrypoint; nenhuma opção pública de catálogo/inspector |
| `.vscode/settings.json`, snippets | Paths canônicos do pacote no editor; manter schemas offline e UUID por objeto |
| `authoring/examples/`, `authoring/models/`, `authoring/sections.json`, `authoring/field-labels.json` | Permanecer suporte de autoria; ajustar referências e validar com schemas instalados |
| `tests/test_*.py`, fixtures | Ajustar imports, patch targets e montagem explícita de catálogos de teste; preservar as expectativas de domínio |
| `tests/reading/types.json`, `project.sql`, `witnesses.sql` | Prova direta dos originais; paths do schema atuais, sem etapa de corpus intermediário |
| `tests/reading/source.lock.json`, `tools.handoff` | Atualizar inventário dos paths, fingerprint e evidência check:duckdb após a extração |
| `tools.corpus`, `tools.scale`, `tools.reading*` | Importar o pacote instalado e manter budgets/seleções/cenários |
| `typings/`, `pyproject.toml`, `requirements*.txt` | Tipagem estrita em src/tools/tests; separar build/runtime/dev e distribuir py.typed |
| `README.md`, `knowledge-authoring.md`, `docs/**/*.md`, `docs/plans/**` | Atualizar referências ativas ao código, schemas e execução; conferir links |
| `knowledge/`, `knowledge-test/`, `knowledge-taxonomies/` | Somente leitura; formato, IDs, relações, seções e arquivos editoriais preservados |
| Hub Rails | Consumidor futuro do artefato nas fases 02/03 do servidor; sua implementação não entra nesta extração |

O fingerprint atual de handoff cobre schemas, projeções SQL, budgets, labels
e o registro concreto de seções. A identidade do pacote é distinta, conforme
[validator-package.md](validator-package.md#identidade-e-proveniência).

## Provas Que Devem Ser Preservadas

A contagem é uma fotografia; o aceite exige preservar cada expectativa, não
apenas manter um total. Não copiar a implementação para servir de oráculo.

| Suíte | Casos existentes | Expectativas obrigatórias |
| --- | --- | --- |
| `test_breed_classifications.py` | 20 | Extensão terminal de raças e objetos editoriais |
| `test_catalog.py` | 63 | Organizações, produtos individuais, apresentações, componentes e refs |
| `test_common.py` | 52 | JSON estrito, IDs/perfis, refs locais/offline, caminhos e mutação, limites e report |
| `test_composition.py` | 20 | Duas fontes por composição, terceira editorial não lida, roles e colisões globais |
| `test_condition_taxonomy.py` | 25 | MeSH de condições e relações classificatórias |
| `test_conditions.py` | 44 | Monografias, códigos, alvos e requisitos publicáveis |
| `test_corpora.py` | 11 | Dados oficiais/teste, seis idiomas, organização séria e preservação |
| `test_descriptive_taxonomies.py` | 13 | Táxons descritivos com documentos, pais e identidade |
| `test_direct_reading.py` | 14 | DuckDB direto com fidelidade, mutação, streaming e sem corpus convertido |
| `test_drafts.py` | 10 | Ausência de informação permitida na autoria; requisitos estritos na publicação |
| `test_editorial.py` | 68 | Markdown literal, destinos, seções, direitos, MIME, hashes, escrita técnica segura |
| `test_life.py` | 42 | Ranks, Darwin Core, classification explícita em qualquer rank e parentEntryId |
| `test_organization.py` | 3 | Reorganização de pastas não altera relações; papéis definidos pelo perfil |
| `test_product_regulatory.py` | 39 | Jurisdições, conceitos oficiais e declarações no produto |
| `test_protocols.py` | 57 | Templates clínicos, sequência, período até o próximo passo e refs de produto |
| `test_reading_contract.py` | 2 | Projeções completas para cada perfil e budgets fixados |
| `test_shared.py` | 26 | Vocabulários e localidades, relações globais e ciclos |
| `test_substance_taxonomies.py` | 28 | MeSH/ChEBI, classificações e códigos |
| `test_substances.py` | 36 | Substâncias, naturezas, relações e incompletude autoral |
| `test_tooling.py` | 6 | Ambiente fixado, gate sem skips, links e editor offline |

Cobertura adicional exigida na fase 02: API e duas interfaces da CLI com
diagnósticos equivalentes, wheel instalado fora do checkout, identidade,
recursos empacotados, mudanças de seções sem rebuild, rejeição de código
injetado, seleção de 100 mil IDs e truncamento seguro. Na fase 03: entrega
reproduzível, hashes reais, proveniência, conformidade e escala integral.

## Fronteira Operacional

Rails mantém autenticação, HTTP, raiz confiável, captura consistente, fila,
supervisão de subprocessos, releases e publicação. O produtor DuckDB projeta
a fonte original e verifica DDL, FKs, integridade, hashes e objetos gerados.
O app valida o pacote recebido e consome o catálogo. Nenhum deles reconstrói
as regras de autoria. JSONSchemer fica nos contratos operacionais Rails;
renderização e proteção da saída têm seu próprio contrato de consumidor.

