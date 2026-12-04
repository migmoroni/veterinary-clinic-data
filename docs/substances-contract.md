# Substâncias E Princípios Ativos

Perfil vigente: `substance.definition`, versão 1. Cada substância ocupa um
manifesto em `biomedical/substance/editorial/` no acervo reformado. A identidade
é a da substância; seu papel como princípio ativo ou excipiente pertence à composição
do produto. Os modelos de autoria e os exemplos de `knowledge-test/` têm finalidade de teste.
O acervo oficial permite fatos desconhecidos omitidos, sem completar ciência por inferência.

## Base E Limites

Selecionamos conceitos de [FHIR R5 SubstanceDefinition](https://hl7.org/fhir/R5/substancedefinition.html).
A representação JSON e suas restrições são próprias; não é um recurso FHIR
completo. Estrutura molecular, caracterização de proteínas/polímeros e processos
de produção não são exigidos de substâncias às quais não se aplicam.

| Campo autoral | Referência semântica FHIR |
| --- | --- |
| id do envelope | Identidade interna estável do registro |
| identifiers | identifier |
| nature e compositionKind | classification e caracterização da entidade |
| definitionSourceId | source da definição |
| names | name, type, language, official e source |
| classifications | classification |
| relationships | relationship/type, substanceDefinitionReference e source |
| externalMatches | Correspondência explícita própria; não é substituição de ID |

`data.nature`, quando conhecida, é `chemical` ou `biological`, conforme a definição
documentada. Pode faltar na autoria; publicação exige sua declaração.
Não é deduzida de um nome ou código. `compositionKind`, opcional, declara
`single` ou `mixture`; assim uma mistura pode continuar tendo natureza
biológica. Campo ausente não significa substância pura ou composição conhecida.
Não exigimos fórmula, CAS ou ChEBI para cadastrar uma entidade biológica.

`definitionSourceId`, quando informado, resolve em sources/id da própria
entidade. Autoria permite sua ausência; publicação exige essa fonte da definição.
Referências específicas de nomes, códigos e relações sempre exigem fonte local.
O validador verifica estrutura e integridade, sem confirmar fatos científicos.

## Nomes E Denominações

Os nomes de apresentação e aliases por idioma ficam no envelope. `data.names`
preserva denominações e nomes sistemáticos contextualizados, sem transformá-los
em aliases livres. Cada entrada contém `system`, `text`, `language` e `sourceId`.

| system | Papel e campos próprios |
| --- | --- |
| IUPAC | Nome sistemático sustentado pela fonte |
| INN | Denominação OMS/DCI; status proposed ou recommended obrigatório |
| INNM | Denominação internacional modificada, com fonte própria |
| DCB | Denominação brasileira, language pt-BR; code opcional com cinco dígitos |

DCI é o nome em português do sistema INN. Não há dois sistemas ou registros
automáticos para essa diferença de idioma. INNM preserva a distinção descrita
pela [OMS](https://www.who.int/teams/health-product-and-policy-standards/inn/guidance-on-inn)
para denominações modificadas de formas como sais. O autor não gera uma INNM
concatenando nomes nem considera sal e base equivalentes.

O número DCB pertence à denominação, é texto e preserva zeros iniciais. Sua
estrutura consta na [Anvisa](https://www.gov.br/anvisa/pt-br/assuntos/farmacopeia/dcb)
e no [artigo 9 da RDC 955/2024](https://anvisalegis-empresa.datalegis.net/action/ActionDatalegis.php?acao=abrirTextoAto&cod_menu=8542&cod_modulo=310&link=S&numeroAto=00000955&orgao=RDC%2FDC%2FANVISA%2FMS&seqAto=000&tipo=RDC&valorAno=2024).
Não se copia esse código para identifiers. Presença de denominação DCB ou INN
não afirma autorização de um produto em uma jurisdição.

language usa um subconjunto explícito de tags BCP 47 no schema, incluindo
idiomas sem região como en/la. Isso permite registrar a linguagem da fonte sem
inventar en-US para uma lista internacional. Não é a lista de traduções do app;
localizedContent continua usando os seis locales do contrato comum. Não existe
tradução, normalização de texto ou nome preferido preenchido automaticamente.

## Identificadores E Correspondências

Os seguintes URIs são namespaces canônicos deste perfil, apontando às autoridades
consultadas. Não são apresentados como URIs canônicos de uma serialização FHIR.

| Sistema | Uso e verificação offline |
| --- | --- |
| https://www.cas.org/cas-data/cas-registry | CAS RN com formato e dígito verificador |
| https://www.ebi.ac.uk/chebi | CHEBI: seguido de inteiro positivo, sem zeros iniciais |
| https://atcddd.fhi.no/atcvet | Classificação ATCvet; não é identificador da substância |

Identificadores externos levam system, value e sourceId, com version opcional.
Outros namespaces de identificação continuam possíveis pelo tipo comum. Os
namespaces de denominação INN/DCB/IUPAC e de ATCvet são recusados em identifiers.
Uma associação aproximada não deve ser cadastrada como identificador.

`data.externalMatches` contém relation (`exact`, `close`, `related`) e identifier
com contexto e fonte. Exact afirma correspondência revisada da entidade; close
e related não fundem identidades. Um alvo externo só aparece uma vez nessa lista.
Uma classe ChEBI mais ampla fica em classifications, sem equivalência indevida.

Dois registros de substância não podem reivindicar o mesmo identificador externo
CAS/ChEBI, mesmo com edições diferentes. Correspondências aproximadas podem
compartilhar um alvo. Nenhum ID interno é calculado ou reatribuído por esses códigos.

O algoritmo CAS e o formato de três blocos seguem a
[documentação da CAS](https://www.cas.org/training/documentation/chemical-substances/checkdig).
Verificar sintaxe/checksum não confirma que o número foi atribuído nem que
identifica a substância descrita. A mesma limitação vale para códigos externos:
não há consulta à rede nem cache obrigatório durante a validação.

[ChEBI](https://www.ebi.ac.uk/chebi/about) inclui entidades, classes e papéis,
com cobertura concentrada em pequenas moléculas; não cobre automaticamente
todos os materiais biológicos. O contexto da fonte distingue identidade,
correspondência e classificação.

## Classificação

As taxonomias descritivas ficam em `taxonomies/mesh/` e `taxonomies/chebi/`,
com conceitos, fontes, edições, resumos e páginas próprios. `data.classifications`
referencia esses conceitos com `conceptId`, `relation` e `sourceId` local:

- `classifiedAs`: conceito MeSH (`substance.mesh-class`).
- `isA`: classe química ChEBI (`substance.chebi-class`, kind chemicalClass).
- `hasRole`: papel ChEBI (`substance.chebi-class`, kind role).

A classificação é múltipla e opcional na autoria. Referências presentes precisam
resolver; publicar o objeto exige selecionar seus conceitos, pais e papéis.
Código e edição pertencem ao conceito; a fonte da atribuição pertence ao objeto.
Conceitos e relações de MeSH/ChEBI não criam equivalência entre substâncias.

O mesmo campo aceita classificação externa ATCvet com `system`, `code`, `version`
e `sourceId`. O código tem prefixo Q, aceita os cinco níveis e a edição é um ano.
Essa entrada não aceita relation e não cria taxonomia local. A estrutura segue o
[WHO Collaborating Centre](https://atcddd.fhi.no/atcvet/atcvet/).

Contrato completo, recorte adotado e direitos:
[taxonomias de substâncias](substance-taxonomies.md). Classificação não determina
dose, indicação para paciente ou disponibilidade regulatória. O validador verifica
a integridade do acervo offline, sem certificar atribuição científica.

## Relações Entre Substâncias

Cada entrada de `data.relationships` contém type, substanceId e sourceId.

| type | Significado e restrição |
| --- | --- |
| saltOf | Forma salina → substância química de referência, ambas chemical |
| hydrateOf | Forma hidratada → substância química de referência, ambas chemical |
| hasComponent | Mistura → componente identificado; compositionKind deve ser mixture |

Não há inversa autoral. Relações presentes resolvem em substance.definition;
auto-referências, alvos repetidos para o mesmo tipo e ciclos são erros. Uma lista
de componentes registra os vínculos conhecidos e não declara completude nem
proporções. Relações de transformação, genética ou equivalência terapêutica
não são aceitas sem um contrato específico.

Papel no produto, quantidade, concentração, fator de conversão de fração ativa,
rota e dose ficam fora deste perfil e recebem contexto na fase 06/08. O mesmo ID
de substância pode ser usado por vários produtos, sem copiar seu conteúdo.

## Referências, Autoria E Publicação

| Campo | Destino e escopo | Ausência/publicação |
| --- | --- | --- |
| definitionSourceId | sources/id local | Opcional em autoria; obrigatório para publicar |
| names/sourceId e identificadores/sourceId | sources/id local | Obrigatório quando o registro existe |
| classifications/conceptId | Conceito MeSH ou ChEBI global | Opcional; presente resolve e entra na seleção |
| relationships/substanceId | substance.definition global | Opcional; presente resolve e entra na seleção |
| relationships/sourceId | sources/id local | Obrigatório por relação |
| classifications/sourceId | sources/id local | Obrigatório por atribuição |

Autoria recusa campos desconhecidos, fontes ausentes quando referenciadas,
IDs duplicados e relações inválidas. Publicação exige a fonte da definição, nome
no locale escolhido e todas as dependências explicitamente selecionadas.
Não há fallback de idioma, deduplicação por nome ou inferência de equivalência.

Schemas não importam aplicação. `tools/substances.py` e
`tools/substance_taxonomies.py` validam regras específicas e retêm somente
metadados compactos para relações, identidade e prontidão.
Os JSON são lidos diretamente; não há corpus intermediário antes do DuckDB.

Modelos mínimos e enriquecidos: `authoring/examples/substances/`.
Gates: `mise run schemas:check`, `mise run check:substances`, `mise run check`.

## Fronteira Regulatória

As condições regulatórias de prescrição, fornecimento e uso são descritas e
referenciadas em products, conforme [regulação de produtos](product-regulatory.md).
Substâncias mantêm seu conteúdo científico, inclusive riscos e toxicologia,
sem outro estado regulatório comercial. A composição não atribui automaticamente
condições aos produtos que a utilizam.
