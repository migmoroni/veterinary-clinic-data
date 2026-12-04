# Contrato De Entrada Da Fonte De Conhecimento

## Fontes E Versões

Um catálogo combina `knowledge-taxonomies/` com exatamente um editorial,
`knowledge/` ou `knowledge-test/`, na mesma pasta. Classificações ficam na base
compartilhada; objetos ficam no editorial. As pastas internas são organização
autoral livre. IDs e campos explícitos definem identidade e relações.
Ver [composição](source-composition.md).

Os 13 perfis e suas versões estão no [registro canônico](../src/vet_knowledge/contracts/knowledge/profiles.json).
O [lock de entrega](../tests/reading/source.lock.json) fixa SHA-256 de todos os
schemas de produção, registro, versões dos padrões, projeções SQL/tipos, orçamento,
registro de seções e rótulos. `check:handoff` confere os arquivos atuais contra esse
lock e exige evidência de leitura com o mesmo fingerprint. Os hashes não são
inventários que o autor mantém para editar objetos.

| Perfil, versão 1 | Conteúdo e contrato |
| --- | --- |
| `knowledge.vocabulary` | [Eixos, conceitos e grupos locais](shared-contract.md) |
| `geo.place` | [Localidades, hierarquia e coordenadas](shared-contract.md) |
| `life.taxon` | [Definição biológica e nomes científicos](life-contract.md) |
| `life.breed-classification` | [Nível terminal descritivo de raças](life-contract.md) |
| `life.entry` | [Objeto editorial e classificação de life](life-contract.md) |
| `substance.definition` | [Objeto de substância](substances-contract.md) |
| `knowledge.mesh-concept` | [Conceito MeSH compartilhado](conditions-taxonomy.md) |
| `substance.chebi-class` | [Classe química ou papel ChEBI](substance-taxonomies.md) |
| `condition.monograph` | [Objeto de condição](conditions-contract.md) |
| `catalog.organization` | [Fabricante, autoridade e outros papéis](catalog-contract.md) |
| `catalog.product` | [Produto, composição e apresentações](catalog-contract.md) |
| `catalog.regulatory-concept` | [Conceito regulatório contextualizado](product-regulatory.md) |
| `clinical.protocol` | [Molde com sequência e períodos](protocols-contract.md) |

## Identidades E Matriz De Referências

O `id` do envelope é global nas duas fontes selecionadas. Colisões falham mesmo
com bytes iguais. Não se deduz identidade por pasta, tradução, nome ou código
externo. Um MeSH Descriptor UI corresponde a uma entidade global, inclusive
quando pertence a substance e conditions. Edições de taxonomias são explícitas.

Cada vínculo presente resolve durante a autoria. Campos opcionais ausentes
representam informação ainda não fornecida. Publicação exige seleção explícita
fechada e idioma; referências não são descartadas para aprovar uma seleção.
As regras de cardinalidade, papéis, jurisdição e ciclos seguem os contratos
de domínio ligados na tabela. A matriz abaixo identifica os espaços de IDs.

| Origem | Destino e escopo | Cardinalidade e ausência |
| --- | --- | --- |
| `sources`, identificadores e fatos com fonte | `sources[*].id` do próprio objeto | Uma fonte por campo escalar; listas locais não vazias quando presentes |
| Táxon `parentNameUsageID` / `acceptedNameUsageID` | `life.taxon` global | Pai ou aceito conforme status; sem ciclos |
| Objeto life `classification: {id, profile}` | Táxon científico global de qualquer rank ou nível de raças global | Exatamente uma; sem exigência de folha terminal |
| Objeto life `parentEntryId` | Outro `life.entry` global | Opcional; mesma classificação e sem ciclos |
| Nível de raças `taxonId` | Táxon científico global species/subspecies | Exatamente um |
| Seleções `{vocabularyId, conceptIds}` | Vocabulário global + conceitos locais desse vocabulário | Cardinalidade do campo e eixo; grupos não são escolhas clínicas |
| Vocabulário `children` e `matches.target` | Nós locais; par vocabulário/conceito em correspondências | Árvore autoral; correspondência tem relação explícita |
| MeSH `broaderIds`; ChEBI `parentIds/roleIds` | Conceitos globais do mesmo perfil | Zero ou vários; sem ciclos; isA e hasRole distintos |
| Substância `classifications`; condição `meshClassifications` | Conceitos globais tipados | Vários vínculos com fonte; autoria pode omitir |
| Condição `relevantTaxa/etiologicAgents/causativeSubstances` | Táxon/substância globais | Listas opcionais com fonte e papéis distintos |
| Condição `externalMatches`; nomes científicos e químicos externos | Sistema, código, edição quando exigida e fonte local | Relação declarada; não equivale à classificação |
| Localidade `parentId`; fatos de área, origem e contexto | `geo.place` global | Presente resolve; idioma não define jurisdição |
| Produto `organizations`, autorizações e conceitos regulatórios | `catalog.organization` global | Papel, autoridade e titular têm campos distintos |
| Produto `formulation.components[*].substanceId` | `substance.definition` global | Um por componente; ID do componente é local |
| Produto `applicableTaxa/targets` | Táxon/condição global ou seleção local de vocabulário | Destino e finalidade explícitos; sem expansão automática |
| Apresentações, componentes e autorizações | `(productId, tipo, itemId)` | IDs locais separados; nunca posição ou ID concatenado |
| Produto `regulatory` | Conceito, autoridade e localidade globais; apresentação/autorização locais | Fonte, jurisdição, data e escopo obrigatórios; ausência não libera uso |
| Protocolo `applicability/productOptions/substanceOptions/indications` | Entidades globais tipadas; apresentação qualificada | Autoria incompleta permitida; publicação exige os campos do contrato |
| Protocolo `steps[*].id` e `ending.fromStepId` | Etapas locais do mesmo molde | Ordem do array define sequência; retorno usa ID, nunca índice |
| Protocolo `dosages.target/route` | Opção do molde e conceito da via | Sem cálculo implícito de dose ou equivalência |
| Documentos, recursos, seções e variantes | IDs e caminhos locais ao proprietário | Locale explícito, arquivos declarados e direitos verificáveis |

## Leitura Direta E Projeções

DuckDB 2.0.1 recebe listas de caminhos dos `_entity.json` originais. O leitor
não fornece cópias JSONL, CSV ou um corpus normalizado. Tipos explícitos dos
[13 perfis](../tests/reading/types.json) definem STRUCT, LIST e escalares; não há
inferência por amostragem. A expansão e os joins das relações ocorrem no
[SQL de verificação](../tests/reading/project.sql).

Cada objeto projetado é comparado integralmente com o original, incluindo
campos opcionais e estruturas aninhadas. Falha de conversão, perda de campo,
valor ou precisão rejeita o ensaio. Campos opcionais ausentes podem gerar NULL
interno na projeção; não geram informação autoral. Árvore recursiva de conceitos
é preservada como JSON explícito na projeção e percorrida por `json_tree`.
Fontes por seção usam MAP com chaves de seção e listas de IDs tipadas.

Os verificadores JSON Schema e de domínio continuam sendo os responsáveis por
validade semântica e segurança dos arquivos. SQL prova consumo e joins, sem
substituir essas regras. A evidência cobre os dois editoriais separadamente,
todos os perfis, todos os campos de domínio e os exemplos sintéticos enriquecidos.
Os [testemunhos SQL](../tests/reading/witnesses.sql) incluem a cadeia de raça até
o ancestral científico, MeSH entre domínios, composição, regulação e protocolos.

## Idiomas, Documentos, Mídia E Proveniência

Locales: `pt-BR`, `pt-PT`, `gn-PY`, `en-US`, `es-ES`, `fr-FR`. O servidor deve
publicar somente o idioma solicitado e informar sua ausência. Autoria permite
nomes, traduções e documentos ainda incompletos; publicação não usa fallback
silencioso. As definições MeSH originais em inglês estão identificadas como tal.

Markdown está em `_content/` de qualquer proprietário, inclusive taxonomias.
Seções, revisão, referências, fontes por seção e links seguem o
[contrato editorial](editorial-contract.md). Texto não se torna SQL executável.
As páginas taxonômicas podem ser exibidas por seu próprio ID.

Mídia está em `_media/`, com MIME, natureza, variantes e direitos no manifesto.
Os arquivos são lidos e recebem SHA-256 em fluxo. Não há base64 no JSON nem bytes
de mídia agregados em memória. Preservar a identidade local do recurso e de suas
variantes, o proprietário, locale e fonte física. Documentos e recursos com
nomes iguais em objetos diferentes não colidem.

Distribuições devem carregar fontes, licença, edição e atribuição: crédito e
avisos NLM para MeSH, CC BY 4.0 para ChEBI e as condições próprias dos demais
materiais. Integridade técnica não certifica equivalência científica, tradução
ou correção clínica dos objetos demonstrativos de `knowledge-test`.

## Alterações E Limites

O ensaio registra hashes semânticos por manifesto e hashes de documentos e
recursos por proprietário. Editar somente um objeto, idioma ou mídia identifica
a unidade alterada. Reordenar chaves ou mover a pasta externa preserva identidade;
reordenar etapas muda a sequência e seu conteúdo. Não se edita índice global.

Descoberta e leitura rejeitam symlinks, caminhos externos, chaves JSON repetidas,
IDs duplicados, perfis desconhecidos e valores não finitos. O conjunto observado
é conferido antes e depois; alterações detectadas falham. Essa conferência não
substitui a captura imutável que o servidor precisa executar em produção.

Limites atuais: 100 mil entidades e 500 mil entradas por composição; manifesto
de até 2 MiB, profundidade JSON 64; Markdown de até 4 MiB; mídia de até 8 GiB por
arquivo. O [orçamento de escala](../tests/scale/budget.json) exige 50 mil entidades
e 500 MiB de JSON, além de cenário separado com 1 GiB de mídia e dois mil arquivos
pequenos. DuckDB usa lotes de 64, duas threads e 512 MiB de memory_limit; cada
processo medido deve permanecer em até 1,5 GiB RSS. Temporários têm limite de
4 GiB. Tempos e hardware estão no orçamento, fixado antes do ensaio.

Comandos reproduzíveis: `mise run check`, `mise run check:publication`,
`mise run check:duckdb`, `mise run check:scale`, `mise run check:handoff`.
Evidências locais ficam em `.work/evidence/phase10/` e `.work/scale/report.json`.
Fontes e fixtures operacionais não se misturam. As fixtures grandes são removidas
ao encerrar; os relatórios permanecem.

## Responsabilidades Para Knowledge-server E App

O [plano do servidor](../../veterinary-clinic/docs/plans/knowledge-server/README.md)
define e testa as seguintes responsabilidades:

1. Captura consistente das duas fontes, fingerprint dos contratos e execução
   offline reproduzível do build, coordenada pelo Rails.
2. Projeção para um único SQLite de consumo, tipos numéricos sem perda silenciosa,
   constraints, índice por locale e referências globais/locais preservadas.
3. Transporte de Markdown, mídia, licenças e atribuição, com checksums e limites.
4. Seleção publicável, manifesto de versão, publicação atômica, cache e recuperação
   de falhas de download/instalação.
5. Identificação das unidades alteradas, retirada de conteúdo, seleção por idioma
   e pacotes incrementais. Hashes não definem sozinhos a política de distribuição.
6. Política do banco privado do cliente para referências a entidades retiradas ou
   indisponíveis em um pacote. IDs estáveis precisam de uma política explícita de
   disponibilidade e retenção; o app deve testar o histórico de uso de produtos.
7. Materialização dos moldes de `clinical` com estrutura e IDs locais próprios.
   Testar que editar, atualizar ou retirar o template mantém a organização das
   instâncias e permite as alterações oferecidas pelo fluxo do app.
8. Adaptação do consumidor do app ao catálogo obtido após a instalação. O build
   do aplicativo permanece sem knowledge inicial embarcado.

Esta entrega comprova a fonte e sua leitura. A geração do SQLite de produção,
APIs, fila operacional, distribuição e consumo pelo app têm aceite no plano
`knowledge-server` no repositório da aplicação. O servidor fixa a dependência
[vet-knowledge](validator-package.md), sua identidade e o hash do wheel; o digest
da revisão de conteúdo e o fingerprint desta prova não substituem essa identidade.
