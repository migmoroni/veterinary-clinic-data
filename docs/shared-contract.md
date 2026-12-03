# Vocabulários E Localidades

Os perfis vigentes são `knowledge.vocabulary` e `geo.place`, versão 1. São
contratos compartilhados pelos acervos oficial e de teste. Os exemplos desta fase
são sintéticos e não publicam afirmações clínicas.

## Vocabulários

Cada eixo coeso ocupa um `_entity.json` em `taxonomies/` de seu domínio. `data` contém:

- `scope`: perfis que podem selecionar suas opções, registrados no catálogo.
- `purpose`: finalidade editorial; o nome traduzido fica no envelope.
- `structure`: `list` ou `tree`. Não há necessidade demonstrada de múltiplos pais.
- `selection`: `min` e `max` opcional. Omissão de `max` significa vários valores;
  `min` não pode superar `max`. O perfil consumidor define se o campo é obrigatório.
- `concepts`: nós com ID local ao vocabulário, `role` e nomes por locale.

A árvore usa `children`. Não se escreve `parentId`, lista de ancestrais ou
inversa. IDs são opacos: `a.b` não cria parentesco com `a`. Mover ou reordenar
um nó preserva identidade; mudar a pasta não altera o ID do vocabulário.
Colisões de ID, repetição de um ancestral e filhos em uma lista são erros.

`role: concept` representa uma opção selecionável. `role: group` organiza a
navegação, não pode ser selecionado nem receber correspondências semânticas.
Um agrupador corresponde a uma coleção SKOS; não vira um conceito só por ter
filhos. Um conceito pode ter conceitos mais específicos. Não colocar um grupo
sob um conceito: isso confundiria relação conceitual com organização de tela.

Cada nó tem `localizedContent.name` e `aliases` opcional. Autoria permite nomes
incompletos; publicar o vocabulário exige nome no locale solicitado para todos
os seus nós e ao menos uma opção selecionável. Não há fallback de idioma.
Aliases não podem repetir o nome preferencial do mesmo locale.

`matches` é opcional para conceitos. Cada entrada contém `relation`
(`exactMatch`, `closeMatch` ou `relatedMatch`) e `target` com `vocabularyId` e
`conceptId`. A referência resolve em outro vocabulário e em uma opção, sem
copiar rótulos. Não escrevemos a inversa. Correspondência não funde identidades.

O subconjunto se inspira em [SKOS 2009](https://www.w3.org/TR/2009/REC-skos-reference-20090818/).
A representação JSON, cardinalidades e restrição de árvore são do nosso perfil;
não declaramos uma serialização RDF nem conformidade integral com SKOS.

## Matriz Dos Eixos

| Informação encontrada no acervo | Responsabilidade no contrato |
| --- | --- |
| Tipo de produto, substância, condição ou organização | Eixo próprio no domínio; significado e seleção fechados na fase do perfil consumidor |
| Porte | Eixo veterinário de life, com contexto definido na fase 03 |
| Via de administração | Eixo distinto de forma farmacêutica e tipo comercial |
| Forma farmacêutica, origem terapêutica, finalidade, categoria comercial | Eixos distintos; aplicação ao produto/formulação definida na fase 06 |
| Classificação por jurisdição | Preserva contexto geográfico; não vira regra regulatória automática |
| `baseGroup`, `gtinEan`, nomes de campos | Rótulos de interface/esquema, não opções selecionáveis |
| Grupos de navegação | Nós `group`, separados de opções |
| Classificação biológica de life | Definições `life.taxon` em `life/taxonomies/biological/`, referenciadas pelos objetos |

A matriz executável desta fase usa os eixos **sintéticos**
`administration-routes` (0..N) e `pharmaceutical-forms` (0..1), ambos no escopo
`test.consumer`. Os campos desse perfil fixam o ID do eixo permitido; não basta
um conceito homônimo de qualquer vocabulário. Não atribuímos cardinalidades
clínicas ao acervo antes de definir seus perfis nas fases 03–08.

O contrato de seleção é `{ "vocabularyId": "…", "conceptIds": ["…"] }`.
Ele verifica eixo, escopo, existência, papel e cardinalidade. Seus campos ficam
no domínio onde têm significado; não existe lista genérica de relações no
cabeçalho. `selection.min/max` são metadados explícitos do eixo, sem expressões,
queries ou linguagem de regras em JSON.

## Localidades E Identificação Externa

Localidades são objetos em `geo/places/editorial/`, com organização livre.
O parentesco geográfico usa IDs, independentemente das pastas.

`geo.place.data` contém `kind` (`country`, `subdivision` ou `region`),
`parentId` quando aplicável e `centroid` opcional.

Códigos ISO são escritos uma única vez em `identifiers`:

| Sistema | Valor | Aplicação |
| --- | --- | --- |
| `urn:iso:std:iso:3166` | Alpha-2 maiúsculo, como `BR` | Exatamente um para `country` |
| `urn:iso:std:iso:3166:-2` | Código como `BR-SP` | Exatamente um para `subdivision` |

Esses URIs são documentados pelo
[HL7 para ISO 3166](https://terminology.hl7.org/5.0.0/ISO3166.html) e
[ISO 3166-2](https://terminology.hl7.org/5.4.0/NamingSystem-ISO3166Part2.html).
Identificam sistemas de códigos; isso não torna o registro um recurso FHIR.

O ID interno `br` permanece distinto do código `BR`. Um país/território da
lista ISO não implica uma afirmação de soberania. `country` não recebe pai;
subdivisões têm pai country/subdivision e terminam no país do prefixo ISO;
regiões podem ter pai country/subdivision/region. Não deduzimos país de idioma, nome ou
coordenadas. Ciclos e duas localidades com o mesmo código ISO são erros.

O subconjunto revisado em `common/iso3166.schema.json` contém os 70 códigos de
país/território usados pelo acervo e `BR-SP`, das fixtures. Verifica atribuição,
além de sintaxe. Fontes de revisão: [ISO](https://www.iso.org/iso-3166-country-codes.html),
[UNSD](https://unstats.un.org/unsd/methodology/m49/overview/) e
[enumeração HL7 R5](https://hl7.org/fhir/R5/valueset-iso3166-1-2.html).
Ampliar o subconjunto exige revisão explícita e testes. Não há lista mundial
importada nem código `ZZ` para país desconhecido.

`centroid` possui `latitude` e `longitude`, ambos presentes ou ambos ausentes,
em graus decimais WGS 84. Latitude está em [-90, 90], longitude em [-180, 180];
zero é válido. O sistema é fixado pelo perfil, sem repetir unidade/CRS em cada
registro. A referência é a [seção 4 da RFC 7946](https://www.rfc-editor.org/rfc/rfc7946#section-4);
os campos nomeados locais não são uma geometria GeoJSON.

## Origem, Cobertura E Jurisdição

Origem usa o tipo comum `origin`: `status: known` exige `placeIds` não vazios;
`status: variable` e `status: unknown` não aceitam uma lista de localidades.
Ausência do campo continua significando informação não declarada. `varied`
não é um tipo nem um ID de lugar. O consumidor decide suas exigências editoriais.

Cobertura comercial e jurisdição regulatória são referências distintas escritas
em campos próprios. Uma origem não define onde o produto é comercializado;
uma cobertura não concede autorização. Esta fase resolve destinos geográficos,
sem inferir regras clínicas, comerciais ou legais.

| Campo/relação | Destino/escopo | Ausência e publicação |
| --- | --- | --- |
| Nó/children | Mesmo vocabulário | Lista proíbe filhos; árvore proíbe repetição/ciclo |
| matches/target | Conceito em outro vocabulário | Opcional; presente resolve, publicação inclui vocabulário destino |
| Seleção de conceito | Vocabulário + ID local | Perfil decide ausência; presente obedece escopo e min/max |
| parentId geográfico | `geo.place`, global | Obrigatório em subdivision; proibido em country; opcional em region |
| origin/placeIds | `geo.place`, global | Apenas known; destinos entram na seleção publicada |
| Cobertura/jurisdição | `geo.place`, global | Campo consumidor define exigência e finalidade |

## Implementação E Autoria

Schemas e perfis não importam aplicações. `tools/model.py` contém tipos comuns;
`tools/shared.py` implementa regras específicas e índices temporários compactos;
`tools/validation.py` coordena validação. Os índices retêm identidade, rótulos
presentes, conceitos e relações necessários, sem textos longos ou bytes de mídia.
Não existe conversão do acervo antes do DuckDB nem arquivo derivado de preparação.

Modelos mínimos ficam em `authoring/examples/`. O registro extra de perfis
sintéticos é usado só pela API dos testes; a CLI carrega o registro de produção.
A ampliação dos perfis exige também suas regras; schema sozinho não habilita uso.

Gates: `mise run schemas:check`, `mise run check:shared` e `mise run check`.
