# Arquitetura Modular E Organização Do Repositório

Estado: decisão do planejamento; reorganização e aceite em [P01](01-producer-contract.md).
O motor é um monólito modular: um pacote `vet-knowledge`, uma versão, uma CLI
e uma imagem de produção. Os módulos colaboram no mesmo processo Python.
O [contrato comum](contracts.md) rege dados, recursos e entrega ao hub.

## Topologia E Fronteiras

```text
veterinary-clinic-data/
  data/
    LICENSE.md                    licença canônica dos conteúdos
    knowledge/                    objetos editoriais oficiais
    knowledge-test/               objetos editoriais demonstrativos
    knowledge-taxonomies/         classificações compartilhadas e seções
  src/vet_knowledge/
    api.py, cli.py, __main__.py    entradas públicas
    application/                  validação, seleção e coordenação do build
    core/                         tipos, IDs, referências, números e diagnósticos
    contracts/
      knowledge/                  schemas autorais canônicos
      validation/                 protocolo de validação
      catalog/                    DDL e matriz SQLite
      artifacts/                  schemas de captura, build e entrega
    domains/
      taxonomies/                 vocabulários gerais e conceitos MeSH
      geography/                  localidades
      life/                       taxonomia biológica e objetos life
      substance/                  substâncias e classes ChEBI
      conditions/                 condições
      catalog/                    organizações, produtos e regulação
      clinical/                   templates clínicos
    sources/                      leitura segura, composição e snapshot
    content/                      Markdown, documentos e mídia
    storage/                      execução DuckDB e escrita/verificação SQLite
    artifacts/                    objetos, manifestos, fechamento e deltas
  tests/                          unidades por módulo, integração e conformidade
  tools/                          gates e preparo de fixtures
  authoring/                      modelos e apoio à autoria
  docs/                           contratos explicados e planos
  pyproject.toml                  pacote e configuração de qualidade
  mise.toml                       comandos públicos do repositório
  LICENSE.md                      MIT e indicação do escopo de data/LICENSE.md
  Dockerfile, .dockerignore       imagem única do produtor
```

Implementar somente módulos que tenham responsabilidade efetiva na fase.
P01 reorganiza o validador existente; P02–P06 acrescentam as capacidades de
produção nos módulos indicados. Não criar diretórios vazios, framework de
plugins, camadas repetidas por perfil ou um pacote instalável por módulo.
Os acervos, temporários, bancos gerados e evidências não integram o wheel/imagem.

## Propriedade Dos Contratos E Das Regras

Cada domínio é responsável por suas regras, índices, projeções declarativas e
testes. A execução das projeções pertence a `storage`; uma projeção não repete
validação autoral. O domínio expõe sua interface em `api.py`, sem expor conexão
DuckDB/SQLite, estado global mutável ou detalhes internos de outro domínio.

| Módulo de domínio | Perfis sob sua responsabilidade |
| --- | --- |
| `taxonomies` | `knowledge.vocabulary`, `knowledge.mesh-concept` |
| `geography` | `geo.place` |
| `life` | `life.taxon`, `life.breed-classification`, `life.entry` |
| `substance` | `substance.definition`, `substance.chebi-class` |
| `conditions` | `condition.monograph` |
| `catalog` | `catalog.organization`, `catalog.product`, `catalog.regulatory-concept` |
| `clinical` | `clinical.protocol` |

`contracts/` guarda os recursos declarativos únicos e sua leitura/validação de
schema. A propriedade lógica de cada schema/projeção continua no domínio acima.
P01 registra a correspondência entre perfil, schema, módulo e tabelas da matriz;
não copiar schemas para dentro dos módulos. O DDL global reúne as relações
entre domínios e permanece um contrato público único.

MeSH tem uma implementação compartilhada, inclusive quando o corpus coloca
conceitos em substance ou conditions. `life` descreve objetos classificados em
qualquer nível permitido pelo contrato. Clinical fornece templates copiáveis;
não contém comportamento privado do app. `core` contém somente conceitos comuns
já necessários; regras específicas continuam com seu domínio.

## Grafo De Dependências

Cada linha declara imports internos permitidos. Imports dentro do próprio
módulo são livres; entre módulos, usar somente a interface pública declarada.
O gate examina também imports relativos e sob `TYPE_CHECKING`. A existência
de uma referência por ID no acervo não exige um import Python entre domínios.

| Origem | Pode depender de |
| --- | --- |
| `core` | Nenhum outro módulo do motor |
| `contracts` | `core` |
| `domains.taxonomies`, `domains.geography` | `core`, `contracts` |
| `domains.life` | `core`, `contracts`, `domains.taxonomies`, `domains.geography` |
| `domains.substance` | `core`, `contracts`, `domains.taxonomies` |
| `domains.conditions` | `core`, `contracts`, `domains.taxonomies`, `domains.geography`, `domains.life`, `domains.substance` |
| `domains.catalog` | `core`, `contracts`, `domains.taxonomies`, `domains.geography`, `domains.life`, `domains.substance` |
| `domains.clinical` | `core`, `contracts`, `domains.taxonomies`, `domains.life`, `domains.substance`, `domains.catalog` |
| `sources` | `core`, `contracts` |
| `content` | `core`, `contracts`, `sources` |
| `storage` | `core`, `contracts`, `sources` |
| `artifacts` | `core`, `contracts`, `sources`, `storage` |
| `application` | Interfaces públicas dos módulos acima |
| `api.py` | `application`, `core` |
| `cli.py` | `api.py` |
| `__main__.py` | `cli.py` |

P01 fixa as assinaturas públicas necessárias e a lista verificável de imports.
Dependência permitida não obriga importá-la. As regras não permitem ciclos,
imports de internos alheios ou dependência de um módulo para `application`/CLI.
Um protocolo pode consultar a visão pública do catálogo. Referências como
condição → substância são verificadas por índices públicos e pelo fechamento
coordenado de IDs; não acrescentar imports inversos para navegar o grafo de dados.

Somente `storage` usa os drivers DuckDB/sqlite3. `content` usa o parser Markdown;
`contracts` usa jsonschema/referencing. Domínios e `core` não leem arquivos,
iniciam processos nem fazem rede. Projeções são definições tipadas/SQL estático
sob propriedade do domínio, executadas por `storage` sobre os originais capturados.
`application` monta os índices, resolve referências e coordena transações e
etapas pelas APIs. Identidade/proveniência do pacote é coordenada ali, com
leitura técnica por `sources`; não colocar I/O no núcleo de tipos.

Ferramentas de desenvolvimento usam APIs públicas do pacote instalado; o
runtime não importa `tools`, testes, checkout ou hub. Testes unitários podem
inspecionar internos do próprio módulo; integração e conformidade exercitam as
interfaces públicas. O verificador de arquitetura usa inicialmente `ast` da
stdlib e configuração explícita; nenhum framework ou dependência nova é exigido.
Imports dinâmicos de código do motor não podem contornar essas fronteiras.

## Acervos Sob data/

`data/knowledge-taxonomies/` é combinado com exatamente um de
`data/knowledge/` ou `data/knowledge-test/`. P01 move os diretórios inteiros,
preservando hierarquia interna e bytes dos arquivos autorais, IDs e relações.
São três acervos, um catálogo lógico por seleção e um SQLite por locale.

`data/` é a raiz comum da composição no repositório. O operador pode sincronizar
essa mesma raiz em outro caminho absoluto; ela não precisa estar num checkout.
CLI/API recebem o editorial escolhido sob essa raiz e a licença de conteúdo
fica em `data/LICENSE.md`, ou `LICENSE.md` na raiz comum montada externamente.
Snapshot e inventários usam caminhos relativos à raiz comum:
`knowledge-test/...`, `knowledge-taxonomies/...` e `LICENSE.md`. O prefixo
físico `data/` não entra nos IDs, nomes lógicos de fonte ou caminhos relativos
do pacote. Não procurar automaticamente acervos em outro layout.

O registro permanece em `knowledge-taxonomies/_standards/sections.json`,
relativo à composição. Diagnósticos podem informar a raiz de execução à parte;
ela não altera a identidade lógica do catálogo. Paths de mídia/Markdown
continuam locais ao proprietário. Não converter JSON nem modificar conteúdo
para adequá-lo à reorganização do repositório.

`data/LICENSE.md` contém os termos/escopos de conteúdo: taxonomias e teste em
CC BY-SA 4.0; oficial em CC BY-NC-SA 4.0, preservando direitos de terceiros.
O `LICENSE.md` da raiz mantém MIT para código e demais arquivos aplicáveis e
remete à licença de conteúdo, com os escopos sob `data/` explícitos. Não manter
duas cópias editáveis dos mesmos termos de conteúdo. A captura carrega a licença
da composição e os pacotes preservam as atribuições correspondentes.

Workspaces, snapshots, spill, SQLite, outbox e evidências ficam fora de `data/`.
P01 ajusta comandos, fixtures, editor, documentação operacional, guards de
escrita, identidade, inventários e pacote instalado para esse único layout.
Referências dos consumidores ainda executáveis no monorepo também são ajustadas;
a remoção do motor no hub permanece em H03. Não criar aliases, leitores duplos,
scripts de conversão ou cópias dos acervos para manter caminhos substituídos.

## Aceite Arquitetural

P01 implementa `mise run check:architecture` e `mise run check:data-layout`.
Ambos entram nos gates comuns das fases seguintes, com falha para módulo
desconhecido, ciclo, import proibido, testes ausentes ou descoberta incompleta.

O primeiro confere todos os módulos, interfaces e drivers contra a tabela e
testa que violações representativas são detectadas. O segundo confere a raiz
comum, seleção isolada de cada editorial, licença, seções, proteção de escrita,
paths de ferramentas e instalação fora do checkout. Ele não percorre diretórios
proibidos nem reescreve a fonte. A preservação de cada arquivo autoral é comprovada
uma vez em P01 por inventário antes/depois; não fixar esse inventário como uma
lista permanente que impeça a evolução legítima dos acervos.

Os testes existentes de domínio, pacote e conformidade conservam suas provas.
P02–P06 acrescentam capacidades sem relaxar as fronteiras. A imagem P07 contém
esse mesmo pacote; o hub continua recebendo somente artefatos/kit declarativo.
Decisão: [ADR 004](adr/004-modular-monolith-and-data.md).
