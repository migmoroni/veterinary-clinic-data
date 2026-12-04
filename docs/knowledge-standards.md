# Padrões E Escolhas Para Os Dados De Knowledge

## Estado E Objetivo

Este documento registra as escolhas adotadas pelo
[plano de reforma](plans/knowledge-reform/README.md). Os contratos e as duas fontes estão implementados; a prova de leitura
direta e escala é a fase 10. A versão de referência deste documento é de
2026-12-02; versões externas não se atualizam automaticamente.

O objetivo é tornar simples criar e manter conhecimento bem relacionado,
incluindo taxonomia, produtos, monografias, traduções e mídia. O contrato deve
servir a um acervo de centenas de megabytes de dados e mídias maiores, sem exigir
que o autor trabalhe no formato das tabelas de consumo.

## Como Combinamos Os Padrões

Adotamos **perfis de aplicação próprios**, com campos escolhidos de referências
adequadas a cada domínio. Um perfil diz o que uma entidade representa, quais
campos possui, quais são obrigatórios e como se relaciona com outras entidades.
É a abordagem de combinar termos e restrições para uma aplicação, descrita nas
[diretrizes de perfis do Dublin Core](https://www.dublincore.org/specifications/dublin-core/profile-guidelines/).
Não implica adotar todo o modelo Dublin Core ou RDF.

Há três responsabilidades distintas:

| Responsabilidade | Escolha |
| --- | --- |
| Significado dos campos | Padrões de domínio e extensões veterinárias documentadas |
| Forma dos arquivos | JSON previsível, JSON Schema, Markdown e arquivos de mídia |
| Integridade do conjunto | Verificações de IDs, relações, hierarquia, idioma e caminhos |

Um padrão rico orienta o enriquecimento, mas não torna todos os seus campos
obrigatórios. Cada perfil distingue mínimo de autoria, requisitos para publicação
e informação opcional. Não haverá um campo livre `attributes` para contornar
schemas, nem obrigação de preencher informação que não se conhece.

## Mapa Das Escolhas

| Parte | Referência adotada | Grau de adoção |
| --- | --- | --- |
| Envelope e estrutura | JSON Schema Draft 2020-12 | Contratos locais completos e verificáveis |
| `life` | Darwin Core, classe Taxon | Termos taxonômicos e relações; extensões próprias para raças e conhecimento veterinário |
| Vocabulários | SKOS | Conceitos, rótulos, hierarquia e correspondências; serialização JSON própria |
| `substance` | FHIR R5 SubstanceDefinition, MeSH e ChEBI | Objetos de substâncias e conceitos descritivos por referência |
| `conditions` | Monografia própria e MeSH; correspondências externas opcionais | Taxonomia descritiva de condições, sinais, lesões e estados fisiológicos |
| Fabricantes | Schema.org Organization | Organização identificável e seus papéis |
| Produtos em geral | Schema.org Product e GS1 Web Vocabulary | Identidade comercial, fabricante, apresentações e identificadores |
| Medicamentos | FHIR R5 Medication Definition; conceitos IDMP | Composição, forma, apresentação e autorização; sem implementar todo o modelo regulatório |
| Protocolos clínicos | Perfil próprio | Sequência, população aplicável, relações e evidência |
| Localidades | Perfil próprio, ISO 3166 | Geografia identificável e códigos de países/subdivisões |
| Medidas | UCUM | Subconjunto explícito de códigos de unidades |
| Idiomas e textos | BCP 47 e CommonMark | Locales identificáveis e Markdown com seções estáveis |
| Mídia e proveniência | Perfil editorial próprio | Arquivo, identidade, autoria, licença e contexto de uso |

## Envelope Comum: Identificar Sem Achatar O Domínio

O cabeçalho contém `id`, `profile` e `schemaVersion`; identificadores externos e
fontes entram quando aplicáveis. O corpo `data` carrega os campos do domínio.
Textos localizados e referências editoriais têm blocos próprios. O detalhamento
está nos [contratos do plano](plans/knowledge-reform/contracts.md).

O ID interno permanece estável ao mover a pasta, traduzir um nome ou corrigir
uma classificação. Um código ChEBI, GTIN ou registro regulatório não substitui
esse ID. Identificadores externos levam sistema e valor; classificações e
correspondências aproximadas não são declaradas como identidade equivalente.

As relações ficam onde têm significado: pai no táxon, organização no produto,
substância no componente do medicamento. Não repetimos essas relações em um
`relations` genérico no cabeçalho. O schema declara o campo e o validador verifica
se o destino existe e pertence ao perfil permitido.

[JSON Schema Draft 2020-12](https://json-schema.org/draft/2020-12) é o contrato
estrutural, com schemas locais, campos desconhecidos rejeitados e validação de
formatos explicitamente habilitada. Ele não resolve sozinho referências entre
arquivos, ciclos ou validade das classificações selecionadas.

## Life: Darwin Core, Objetos E Classificações

A classificação biológica usa `life.taxon`, com os termos escolhidos do
[Darwin Core](https://dwc.tdwg.org/terms/#taxon). Definições de nome científico,
rank, pai, nome aceito e fonte ficam em `life/taxonomies/biological/`.
O ID interno corresponde a `taxonID`, escrito uma única vez. Biological é uma
[taxonomia descritiva](descriptive-taxonomies.md): cada nível tem seu manifesto,
resumo localizado e conteúdo próprio em `_content/`, permitindo página pelo ID
do táxon. Dados científicos usam Darwin Core; o conteúdo usa o envelope comum.
Substance usa taxonomias descritivas MeSH e ChEBI, com relações próprias de cada
referência. Conditions usa MeSH descritivo com o mesmo perfil knowledge.mesh-concept,
identidade única por código e relações explícitas entre domínios.

Os objetos ficam em `life/editorial/`, no perfil neutro `life.entry`, para
qualquer grupo de seres vivos. `classification: {id, profile}` aponta a
`life.taxon` de qualquer rank ou a `life.breed-classification`, o nível terminal
`breeds` do táxon. O objeto pode referenciar um táxon com descendentes. Essa
extensão do catálogo tem definição, resumo e página, sem rank científico ou
cópias das raças individuais. Seu `taxonId` identifica a espécie/subespécie.
Definições classificatórias não exigem objetos editoriais correspondentes.
Variações editoriais podem declarar `parentEntryId` de objeto da mesma classificação.

A organização das pastas é livre em todos os domínios. Por convenção, life
aproveita a hierarquia biológica para localizar objetos. Essa organização não
substitui as referências nem exige manifestos classificatórios em editorial.
Mudar uma pasta não altera classificação ou relações.

Raças e variedades concretas possuem semântica veterinária própria, sem ranks
científicos inventados. Braquicefalia, porte e condição racial são eixos de
classificação em `taxonomies/`, selecionados pelos objetos. Grupos por
características não são animais ou raças.

Características numéricas, origem, documentos e mídia pertencem ao objeto.
Medidas informam unidade, fonte e contexto conhecido; não há herança automática
entre táxon, animal e raça. A autoria permite fatos desconhecidos ausentes,
mas toda referência presente deve resolver.

**Efeito na autoria:** editar uma classificação é editar sua definição em
taxonomies; cadastrar um objeto é identificá-lo em editorial e referenciar
as classificações pertinentes. O autor não copia a cadeia de ancestrais.

Detalhes: [life-contract.md](life-contract.md) e
[shared-contract.md](shared-contract.md).

## Vocabulários: SKOS Como Referência Semântica

Tipos, classificações, vias de administração e portes são vocabulários
controlados. Usamos os conceitos de esquema, conceito, rótulo preferencial,
aliases e relações hierárquicas de
[SKOS, recomendação de 2009-08-18](https://www.w3.org/TR/2009/REC-skos-reference-20090818/).
A representação autoral continua sendo JSON; não exige RDF ou um triplestore.

Cada vocabulário tem identidade, finalidade e escopo. Rótulos podem mudar sem
mudar a identidade do conceito. Os rótulos preferenciais são únicos por idioma
dentro do conceito. O contrato local determina se há árvore, lista ou hierarquia
com múltiplos pais e rejeita ciclos onde proibidos; SKOS por si só não impõe
nosso modelo de árvore.

Vocabulários pequenos e coesos podem permanecer em um arquivo. A relação
hierárquica é escrita uma única vez. Agrupadores visuais e rótulos de campos não
são conceitos selecionáveis. Cada eixo declara quais entidades podem usá-lo e
com que cardinalidade. Chaves legíveis são opacas: seus pontos não criam pais.

**Efeito na autoria:** opções relacionadas ficam juntas, enquanto entidades com
identidade, textos e mídia próprios mantêm pastas próprias.

## Substance: Substância Separada De Seu Uso No Produto

A base semântica é
[FHIR R5 SubstanceDefinition](https://hl7.org/fhir/R5/substancedefinition.html):
descrição de substância, nomes, identificadores e caracterização. O recurso é
Trial Use, com maturidade 1; por isso adotamos um subconjunto explícito em um
contrato próprio, sem depender da evolução automática do recurso FHIR.

Papel e concentração pertencem ao componente do produto. A substância não
recebe uma dose universal ou concentração fixa. Sal, forma hidratada, mistura,
substância biológica e fração ativa não são unidos por similaridade de nome.
Relações químicas só entram quando identificadas e sustentadas por fonte.

[ChEBI](https://www.ebi.ac.uk/chebi/about/) oferece identificadores e classificação
química úteis, sobretudo para pequenas moléculas. Não cobre automaticamente
toda substância biológica. Um identificador ChEBI é opcional; formato e fonte
são verificados offline. Isso não exige importar a ontologia inteira ou excluir
substâncias sem correspondência.

CAS, INN/DCI, DCB e classificações como ATCvet precisam de papéis próprios:
identificador, denominação ou classificação, com sistema, escopo e fonte. Não
tratamos uma denominação regulatória como mera tradução livre do nome químico.

MeSH fornece grupos para navegação farmacológica; ChEBI distingue classes químicas
e papéis. As duas taxonomias contêm entidades descritivas independentes, com códigos
e edições explícitos. Os objetos referenciam conceitos locais por ID. Múltiplos pais
são preservados sem duplicar entidades; caminhos não definem relações.

Contratos: [substâncias](substances-contract.md) e
[taxonomias MeSH/ChEBI](substance-taxonomies.md).

**Efeito na autoria:** um arquivo por substância, reutilizado por vários produtos,
com nomenclatura organizada e informações opcionais conforme sua natureza.

## Conditions: Monografia Veterinária E MeSH Descritivo

O perfil `condition.monograph` versão 1 é uma monografia própria reutilizável.
A [taxonomia MeSH](conditions-taxonomy.md) usa a edição 2026, com ramos de C
e conceitos pertinentes de F/G, incluindo estados fisiológicos. Os vínculos
meshClassifications permitem múltiplas classificações com fonte; equivalência
externa permanece explícita em externalMatches.
Identidade, nomes/aliases, natureza editorial, classificações contextualizadas,
táxons relevantes e relações causais têm campos definidos. Cada relação clínica
tem fonte e destino tipado. Agente biológico é `life.taxon` aceito; substância
causal é `substance.definition`. Um grupo de alvos de produto não é agente ou
doença, e uso terapêutico não é inferido de relação causal.

[FHIR R5 Condition](https://hl7.org/fhir/R5/condition.html) registra uma condição
no contexto de paciente; não é o schema da monografia. Descrição, sinais,
diagnóstico, manejo, prevenção e referências compõem o roteiro editorial.
Descrição e referências serão verificadas por locale no contrato documental
do [contrato editorial](editorial-contract.md). Metadados válidos não substituem
a comprovação do documento revisado.
Não duplicamos o índice de seções dentro de `data`.

[VetSCT](https://vtsl.vetmed.vt.edu/extension/) complementa SNOMED CT com termos
veterinários e permanece opcional. A correspondência externa exige relação
explícita, sistema, código, edição e fonte. Alvo equivalente, próximo, mais amplo,
mais específico ou associado não representa a mesma afirmação. SNOMED usa sistema
e URI de edição conforme seu [padrão URI](https://docs.snomed.org/snomed-ct-specifications/snomed-ct-uri-standard/3-snomed-ct-uris-in-use).
Fontes dessas correspondências informam origem e condições de uso. Não há
consulta ou download de terminologias durante a validação; a existência do
conceito, a equivalência científica e os direitos de distribuição exigem revisão.

Classificações gerais têm escopo explícito; classificações por jurisdição incluem
lugares e data de referência, sem país derivado do locale. A validação estrutural
não decide se uma classificação legal está correta ou vigente.
Contrato, matriz de referências e limites: [conditions-contract.md](conditions-contract.md).
Modelos sintéticos ficam em `authoring/examples/conditions/` e o roteiro em
`authoring/models/condition-monograph.md`. Os acervos oficial e de teste usam o mesmo contrato.

## Fabricantes E Produtos: Comercial E Farmacológico Com Limites Claros

Os perfis próprios `catalog.organization` e `catalog.product`, versão 1, estão
implementados. [Schema.org Organization](https://schema.org/Organization) e
[Product](https://schema.org/Product), com referência 30.1, e
[GS1 Product](https://ref.gs1.org/voc/Product) orientam identidade comercial,
organizações e unidades de venda. O [módulo FHIR R5 Medication Definition](https://hl7.org/fhir/R5/medication-definition-module.html)
e [Ingredient](https://hl7.org/fhir/R5/ingredient.html) orientam preparação,
composição, papel e força. Selecionamos esses conceitos sem implementar todos
os recursos regulatórios ou certificar conformidade integral GS1/IDMP/FHIR.

Um produto medicinal representa uma preparação/formulação definida. Forma ou
concentração diferente recebe outro ID de produto; embalagens da mesma preparação
têm IDs locais dentro dele. Isso permite uma monografia e uma composição com
frascos de vários volumes, sem copiar os ingredientes por embalagem. Produto
comum não exige campos medicinais. A distinção entre correção editorial e nova
preparação depende de revisão da fonte, sem inferência por nome ou histórico.

Fabricante, titular de marca e distribuidor são vínculos tipados e sustentados
por fonte. A mesma organização pode exercer vários papéis e participar de vários
produtos. Autoridade e titular de autorização ficam no vínculo regulatório,
com sistema/código, jurisdição e escopo do produto/apresentações. Não há lista
inversa de produtos na organização nem schema diferente para cada país.

Componentes têm ID local, substância, papel e fonte; força, quando conhecida,
é razão explícita. Quantidade da embalagem, força da preparação fornecida e dose
administrada são distintas. Unidades verificam dimensão e positividade, sem
conversão numérica ou suposição de potência. Força desconhecida permanece ausente.

GTIN é opcional e pertence à apresentação. O texto preserva zeros; formato,
checksum e colisões entre representações preenchidas até 14 dígitos são
verificados offline. GLN de parte é uma identificação opcional da organização.
Esses testes não comprovam atribuição comercial. Disponibilidade é um fato
contextualizado por lugar/data na apresentação, sem significar estoque ou
situação de autorização.

Aplicabilidade usa táxons aceitos. Alvos usam referências explícitas a condição,
táxon ou conceitos de product-targets, sem transformar grupo editorial em doença.
IDs de subitens são qualificados pelo produto e sobrevivem a reordenação/tradução.
Contrato, exemplos e matriz: [catalog-contract.md](catalog-contract.md).
Modelos sintéticos: `authoring/examples/catalog/`. A autoria permite fatos desconhecidos omitidos.

## Clinical: Moldes E Instâncias Locais

`clinical` contém templates que oferecem uma organização padronizada ao fluxo
consumidor. Ao aplicar um molde, o app materializa a estrutura e seus parâmetros
no banco privado, com identidade própria. A instância pode ser alterada pelo
usuário conforme as regras do fluxo. Seus registros locais determinam a organização;
consultar o template por ID não é necessário para reconstruí-la. Atualizações ou
retirada do molde no catálogo não alteram instâncias existentes.

O protocolo é o primeiro perfil dessa dinâmica. O nome de diretório adotado é
`clinical/protocol/editorial/`. IDs do molde e das
etapas identificam o conteúdo autoral e suas relações internas. Produtos,
substâncias e condições conservam suas referências de catálogo.
Decisão: [ADR 012](plans/knowledge-reform/adr/012-clinical-templates.md).

## Protocolos Clínicos: Perfil Próprio E Semântica Confirmada

Um protocolo descreve uma orientação reutilizável, com população aplicável,
produtos/substâncias ou condições relacionados, passos ordenados, parâmetros
temporais e fontes. Não representa administração realizada em um animal e
não executa automaticamente uma prescrição.

Adotamos um perfil próprio, sem impor um motor de regras ou recursos FHIR
completos. Passos possuem identidade estável no protocolo e ordem explícita;
reordenar não troca sua identidade. Idade mínima, intervalo entre passos,
validade e necessidade de reforço são campos de significado diferente.

O autor confirma que o protocolo é um molde cuja sequência e períodos organizam
as aplicações no app. O array ordena as etapas; `intervalToNext` é a espera até o
próximo item. Parada ou retorno e repetição são declarados, sem inferência pelo
último período. Papéis clínicos das etapas são opcionais e não vêm do ordinal.

O [contrato de protocolos](protocols-contract.md) define fontes, revisão,
condição de início, calendário, tempo decorrido, duração, quantidades e relações
internas do molde e com o catálogo. Pastas têm nomes legíveis com ID no manifesto.
Não há engine de agendamento ou adaptação do app nesta reforma.

## Localidades, Unidades E Idiomas

Localidades têm perfil próprio: identidade, tipo, pai geográfico quando aplicável,
nomes e coordenadas opcionais. Códigos de países usam
[ISO 3166-1 alpha-2](https://www.iso.org/iso-3166-country-codes.html), em maiúsculas;
códigos de subdivisão declaram ISO 3166-2. São identificadores externos, não
uma exigência de substituir IDs internos existentes. Região comercial, origem,
jurisdição regulatória e idioma não são intercambiáveis.

Quantidades usam um subconjunto declarado de
[UCUM 2.2](https://ucum.org/ucum): valor ou intervalo, unidade e contexto. Não
implementamos um parser geral de conversões físicas. Unidades de calendário
como mês e ano exigem semântica de calendário quando usadas em agendamentos;
não são convertidas silenciosamente em um número fixo de dias.

Locales seguem [BCP 47](https://www.rfc-editor.org/rfc/rfc5646). A lista inicial
preserva os seis idiomas já oferecidos; a ordem de chaves em objetos JSON não
define validade. Autoria pode estar incompleta, mas a publicação por idioma
precisa provar completude da seleção e de suas dependências, sem fallback
oculto. Nomes científicos, códigos e fatos independentes de idioma não são
repetidos seis vezes como se fossem traduções.

## Markdown, Mídia E Fontes

Textos longos usam [CommonMark 0.31.2](https://spec.commonmark.org/0.31.2/), com
um documento por locale junto à entidade. Seções possuem chaves estáveis como
`characteristics`, com títulos localizados no registro de seções. A chave
permanece ao reordenar ou traduzir: `## [Características](#characteristics)`.
O [contrato editorial](editorial-contract.md) especifica registro, fontes,
variantes e publicação. Número de seção ou posição não identifica o assunto.

JSON descreve relações e metadados; Markdown apresenta a monografia. Mídias
são arquivos locais referenciados, com identidade editorial, tipo, legenda,
texto alternativo quando aplicável, autoria e direitos de uso. Imagens, áudio,
vídeos e documentos precisam de casos de teste, mesmo que o acervo de teste
ainda não contenha esses formatos.

Metadados de proveniência acompanham a entidade ou o fato que sustentam.
Fonte geral da monografia não equivale automaticamente à evidência de cada
dose ou alegação clínica. Hashes, tamanho e inventários são calculados pelas
ferramentas; o autor mantém caminhos legíveis e informação editorial. O build
não busca a versão mais recente de uma URL nem depende de mídia remota mutável.

## Relação Com DuckDB, SQLite E Atualizações

O JSON de autoria é lido diretamente pelo DuckDB. O pipeline futuro seleciona
campos por perfil, resolve relações e projeta tabelas tipadas no SQLite. Perfis
e schemas deixam a entrada previsível, mas não geram sozinhos todas as tabelas,
índices, traduções, restrições e consultas do banco de consumo.

Essa projeção pertence ao `knowledge-server`. Markdown e mídia continuam
precisando de processamento editorial e empacotamento controlados pelo Rails;
não se espera que DuckDB interprete semanticamente uma imagem ou monografia.
Não há preparação de um segundo acervo para alimentar o DuckDB.

IDs estáveis e separação entre entidade, documento, locale e mídia permitem
identificar alterações sem tratar todo o acervo como uma unidade. O formato
de delta e sua aplicação permanecem responsabilidades do servidor e do app.
Relações do banco privado com entidades de catálogo, como produtos e substâncias,
usam identidades públicas estáveis; a integridade entre bancos distintos exige
regras no consumidor, não apenas uma foreign key dentro do SQLite de conhecimento.
Ao aplicar um template de `clinical`, o app cria uma instância com estrutura local
própria. Atualizações do pacote alteram os moldes disponíveis, sem reescrever essa
instância ou exigir seus IDs autorais para organizar os registros locais.

## Fixação E Evolução

| Referência | Base escolhida | Como controlar |
| --- | --- | --- |
| JSON Schema | Draft 2020-12 | Metaschema e resolução local |
| Darwin Core | Lista de termos 2026-10-13 | URIs dos termos selecionados e versão |
| Schema.org | 30.1 | Subconjunto e release |
| FHIR | R5, 5.0.0 | URLs permanentes dos recursos e mapeamento local |
| SKOS | Recomendação 2009-08-18 | Termos selecionados |
| CommonMark | 0.31.2 | Parser configurado e casos de sintaxe |
| UCUM | 2.2 | Lista de unidades efetivamente permitidas |
| BCP 47 | RFC 5646 | Locales permitidos e validação |
| GS1 e ISO 3166 | Subconjuntos selecionados | URI, data de consulta, termos/códigos e evidência da revisão |
| ChEBI e VetSCT/SNOMED CT | Referências opcionais | Identificador, edição/fonte quando aplicável e direitos necessários |

A fase 01 cria `src/vet_knowledge/contracts/knowledge/standards.lock.json` com esse registro;
cada fase completa apenas os termos que realmente usa. Esse arquivo registra
decisões, não dispara downloads. Quando uma fonte não oferece versão estável
na página consultada, registrar a evidência e a data sem inventar uma release.

Uma mudança externa não modifica o acervo por conta própria. Evoluir o perfil
exige necessidade concreta, contrato, exemplos e testes. A primeira entrega
mantém um único formato autoral; não cria infraestrutura de compatibilidade com
versões substituídas. Exportação FHIR, RDF/JSON-LD ou Darwin Core Archive só
entra em escopo quando houver um consumidor que a exija.

## Condições Regulatórias Dos Produtos

O [contrato regulatório](product-regulatory.md) adota referências Anvisa, MAPA,
FDA, DEA, EMA/RMS e Regulamento europeu 37/2010. Os 19 conceitos distinguem
códigos oficiais de chaves editoriais e preservam fonte, edição e cobertura.
FHIR R5 orienta a separação produto/apresentação/autorização; o JSON autoral é
próprio. Conteúdo científico de substance não carrega estado regulatório comercial.
