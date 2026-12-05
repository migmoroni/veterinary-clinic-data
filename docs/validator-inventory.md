# Inventário Do Motor De Knowledge

O runtime tem 22 módulos Python em `src/vet_knowledge/`, 58 recursos JSON
(49 de knowledge e nove de protocolo), `py.typed` e metadados de build. São 47
schemas autorais e oito schemas do protocolo. Os dez schemas sintéticos de
`tests/contracts/` só entram no gate explícito das fixtures; não entram no wheel.

## Responsabilidades

| Módulos do pacote | Responsabilidade |
| --- | --- |
| `__init__`, `__main__`, `cli` | Módulo e comandos validate/request/describe |
| `api` | Pedidos tipados, identidade esperada, resultado e sink de mídia |
| `identity` | Proveniência e integridade de código/recursos instalados |
| `inventory` | Inventário JSONL limitado, seguro e atômico |
| `io`, `sources` | JSON estrito, leitura segura e composição das duas raízes |
| `schemas` | Recursos instalados, refs locais, catálogo e fixtures explícitas |
| `model`, `values` | Diagnósticos, relatório, fatos e valores compartilhados |
| `shared`, `life` | Vocabulários, localidades, táxons, raças e objetos life |
| `taxonomies`, `substances`, `conditions` | MeSH/ChEBI e objetos biomédicos |
| `catalog`, `product_regulatory`, `protocols` | Organizações, produtos, regulação e templates |
| `media`, `editorial` | Leitura em fluxo, hashes, Markdown, recursos e direitos |
| `validation` | Uma aplicação das regras, índices, referências e seleção |

O pacote importa apenas stdlib, jsonschema, referencing, markdown-it-py e seus
próprios módulos. Não importa `tools/`, acervos, DuckDB ou código do servidor.
As ferramentas locais são `tools/__init__`, `corpus`, `distribution`, `gates`, `handoff`,
`package_build`, `reading`, `reading_gate`, `reading_source`, `scale`,
`schema_gate` e `testing`. Elas dependem da instalação regular do pacote;
`package_build` usa só a stdlib e inicializa o build antes dessa instalação.
`distribution` prepara e confere artefatos; o corpus separado exercita o pacote
instalado em três interfaces. Nenhuma dessas ferramentas integra o wheel.

## Recursos E Consumidores

| Consumidor/recurso | Contrato atual |
| --- | --- |
| `src/vet_knowledge/contracts/knowledge/` | Schemas autorais, perfis e padrões canônicos; resposta usa o protocolo |
| `src/vet_knowledge/contracts/validation/` | Pedido, identidade, resposta, inventário, limites e entrega |
| `tests/contracts/` | Registro sintético fora do wheel, habilitado somente pelos testes |
| `mise.toml` | Autoria usa `python -m vet_knowledge`; gates nunca instalam |
| `.vscode/`, `authoring/` | Editor offline, snippets e modelos validam o contrato canônico |
| `tests/test_*.py` | Importam a instalação; patch targets pertencem a `vet_knowledge` |
| `tests/reading/` | Tipos/SQL leem os originais; lock registra os caminhos canônicos |
| `tools.corpus`, `tools.reading*`, `tools.scale` | Reutilizam o motor instalado, com seleções e budgets fixados |
| `pyproject.toml`, `typings/`, `requirements*.txt` | Ruff/mypy estrito em src/tools/tests; runtime/build/dev separados |
| `knowledge/`, `knowledge-test/`, `knowledge-taxonomies/` | Somente leitura; formato, IDs, relações e arquivos preservados |
| Hub Rails | Consumidor da entrega nas fases 02/03 do servidor |

A identidade do motor inclui código e recursos normativos; o fingerprint de
handoff cobre schemas autorais, SQL, budgets, labels e o registro concreto de
seções. Suas finalidades são distintas, conforme
[validator-package.md](validator-package.md#identidade-e-proveniência).

## Cobertura De Domínio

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

Cobertura adicional do pacote: API e duas interfaces da CLI com
diagnósticos equivalentes, wheel instalado fora do checkout, identidade,
recursos empacotados, mudanças de seções sem rebuild, rejeição de código
injetado, seleção de 100 mil IDs e truncamento seguro. A fase 03 verifica entrega
reproduzível, hashes reais, proveniência, conformidade e escala integral.

## Fronteira Operacional

Rails mantém autenticação, HTTP, raiz confiável, captura consistente, fila,
supervisão de subprocessos, releases e publicação. O produtor DuckDB projeta
a fonte original e verifica DDL, FKs, integridade, hashes e objetos gerados.
O app valida o pacote recebido e consome o catálogo. Nenhum deles reconstrói
as regras de autoria. JSONSchemer fica nos contratos operacionais Rails;
renderização e proteção da saída têm seu próprio contrato de consumidor.

