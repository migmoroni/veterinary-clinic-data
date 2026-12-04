# Life: Objetos E Classificações

Os perfis vigentes são `life.taxon`, `life.breed-classification` e `life.entry`,
versão 1.
Cada entidade tem ID estável e manifesto próprio. As duas fontes usam os mesmos
contratos; fatos desconhecidos podem permanecer ausentes na autoria.

## Responsabilidades E Organização

| Local | Conteúdo | Relações canônicas |
| --- | --- | --- |
| `biomedical/life/taxonomies/biological/` | Táxons científicos e o nível terminal descritivo `breeds` | Relações científicas ou `taxonId` da classificação de raças |
| `biomedical/life/taxonomies/<eixo>/` | Vocabulários de porte, conformação e condição racial | Conceitos e seleções por ID |
| `biomedical/life/editorial/` | Objetos `life.entry` | `classification` tipada e demais eixos declarados |

`editorial/` contém objetos do catálogo no perfil neutro `life.entry`.
Life abrange seres vivos de qualquer grupo biológico. A posição classificatória
do objeto é declarada em `data.classification`, independentemente do perfil.
Um objeto pode referenciar qualquer rank científico ou o nível descritivo de
raças; o táxon pode ter descendentes. Nenhum objeto representa um paciente
individual do app. As definições classificatórias ficam em `taxonomies/`.

A organização interna das pastas é livre. Por convenção, o acervo de life usa
a hierarquia biológica para facilitar a navegação. A pasta não determina
classificação, pai, rank ou aplicabilidade; o validador não exige concordância
entre caminho e parentesco. Mover qualquer objeto ou definição preserva relações
sem editar IDs. Cada perfil deve apenas permanecer na sua raiz de responsabilidade.

Não é obrigatório criar objeto editorial para cada táxon definido. Um táxon pode
existir somente para classificar outros registros. A definição científica é
escrita uma vez; o objeto aponta para ela, sem copiar a cadeia de ancestrais.
Nomes de apresentação do objeto e rótulos da classificação têm funções próprias.
Não há sincronização automática entre esses textos.

## Taxonomia Descritiva

Cada nível biológico é uma entidade classificatória consultável por ID. Sua
pasta em `taxonomies/biological/` contém `_entity.json` e `_content/<locale>.md`.
`localizedContent.summary` oferece uma descrição curta; `editorial.documents`
declara os textos completos. O mesmo envelope admite fontes e mídias próprias.
A página pertence ao táxon, inclusive família ou gênero, sem criar outro
objeto em `editorial/`. Quando há objeto editorial, sua `classification`
aponta à definição científica ou ao nível terminal `breeds`, que por sua vez
aponta ao táxon científico. A existência da definição não exige um objeto.

A autoria permite textos em elaboração e traduções ausentes. A publicação do
táxon exige uma página revisada no locale selecionado, com `description`
preenchida; `references` registra as fontes utilizadas. Resumo não substitui
página, e conteúdo do pai não é herdado pelo filho. A fonte oficial mantém
rascunhos; o teste exemplifica os seis idiomas.

Consulte [taxonomias descritivas](descriptive-taxonomies.md) e o
[modelo de autoria](../authoring/models/life-taxon.md).

## Definição Biológica E Darwin Core

Adotamos os termos selecionados da classe Taxon do
[Darwin Core](https://dwc.tdwg.org/terms/#taxon), conforme a referência fixada em
`standards.lock.json`. É um perfil JSON próprio, não um Darwin Core Archive.

| Campo em `life.taxon` | Significado |
| --- | --- |
| `id` do envelope | Identidade do registro, mapeada a `taxonID` |
| `data.scientificName` | Nome científico completo, incluindo autoria quando conhecida |
| `data.taxonRank` | Rank explícito, independente da profundidade da pasta |
| `data.taxonomicStatus` | `accepted` ou `synonym` |
| `data.parentNameUsageID` | Pai aceito mais próximo representado no recorte |
| `data.acceptedNameUsageID` | Nome aceito de um sinônimo |
| `data.nameAccordingToSourceId` | Fonte local da interpretação taxonômica |
| `data.nomenclaturalCode` | Código nomenclatural opcional |
| `localizedContent` | Nomes, aliases e resumo por locale |
| `editorial` | Documentos e recursos próprios do táxon |

Nome científico, rank, status e fonte são obrigatórios na publicação. Na autoria,
eles podem faltar; quando presentes são validados. Fontes resolvem no próprio
envelope. O título contextualiza `nameAccordingTo`; URL, quando existente,
corresponde a `nameAccordingToID`. Não inventar URL de uma fonte impressa.

Pais podem pular ranks, mas o rank conhecido do pai deve ser superior ao do
filho. Uma raiz sem pai representa o recorte, sem afirmar uma raiz universal.
Nomes de espécie e infraespecíficos recebem verificação mínima de forma, sem
certificar a nomenclatura. O conjunto rejeita ciclos e referências inexistentes
ou de perfil incorreto.

Sinônimos exigem `acceptedNameUsageID` e apontam diretamente ao nome aceito,
sem `parentNameUsageID`. Não criam objetos editoriais nem descendência biológica. Sua
pasta é livre dentro da taxonomia. Nome popular traduzido não é sinônimo
científico. Características veterinárias pertencem aos objetos, não à definição
taxonômica.

Identificadores externos do táxon exigem `sourceId`. Correspondências ficam em
`externalMatches`, com relação `exact`, `close` ou `related` e identificador
com fonte local. Correspondência não funde identidades. Nenhum serviço externo
é consultado durante a validação.

Nomes alternativos usados para localizar o mesmo táxon podem constar em
`localizedContent.aliases`. No acervo, `Canis familiaris` é um alias de
`Canis lupus familiaris`, com a mesma identidade e página do cão doméstico.

## Nível Terminal De Raças

`life.breed-classification` define o nível geral de raças de uma espécie ou
subespécie. Por convenção ele fica em `<táxon>/breeds/`, com `_entity.json` e
`_content/<locale>.md`. É uma extensão classificatória do catálogo: não recebe
`scientificName`, `taxonRank`, `taxonomicStatus` ou outras afirmações Darwin Core.
Seu `data.taxonId` obrigatório identifica o pai científico aceito, em rank
species/subspecies quando conhecido. Há no máximo uma classificação de raças
por táxon na fonte. A relação é explícita, independente do nome da pasta.

Esse nível é terminal na taxonomia. Raças individuais e suas variedades são
objetos em `editorial/`; não criamos definições taxonômicas duplicadas para elas.
Os objetos o referenciam por `classification: {id, profile}` com perfil
`life.breed-classification`. A consulta objeto → classificação
→ táxon recupera a linhagem, sem repetir o táxon em cada raça nem manter listas
inversas. Resumo, fontes e documentos usam o envelope comum. A publicação exige
o nome e uma página revisada com `description` no locale solicitado; autoria
aceita páginas e fatos ainda em elaboração.

## Objetos Editoriais De Life

Todo objeto usa `life.entry`. `data.classification` é obrigatória e contém
`id` e `profile` do destino: `life.taxon` ou `life.breed-classification`.
O perfil declarado deve corresponder ao manifesto referenciado. A referência
científica exige um táxon aceito quando seu status é conhecido. A autoria
permite que essa definição ainda esteja em elaboração; a publicação exige
sua definição completa e inclusão de toda a cadeia de dependências.

A classificação determina a posição do objeto. Não há tipo editorial por
reino, espécie, subespécie, raça ou variedade, nem restrição a folhas da árvore.
Rank e parentesco científico pertencem à definição em taxonomies. O nível
`breeds` mantém sua natureza de extensão classificatória, sem rank científico.

Quando uma variação editorial tem outro objeto como pai, `parentEntryId`
declara essa relação. Pai e filho usam `life.entry`, apontam à mesma
classificação e não formam ciclos. O campo é opcional: sua ausência não infere
pai pela pasta nem afirma uma relação desconhecida. Ancestralidade taxonômica
é obtida da classificação; não se repete em uma cadeia de objetos.

Exemplo estrutural de objeto, válido para qualquer rank científico:

```json
{
  "id": "entry-id",
  "profile": "life.entry",
  "schemaVersion": 1,
  "localizedContent": {"name": {"pt-BR": "Nome do objeto"}},
  "data": {
    "classification": {"id": "taxon-id", "profile": "life.taxon"}
  }
}
```

Para um objeto de raça, a mesma estrutura usa
`classification: {"id": "breeds-id", "profile": "life.breed-classification"}`.
Características conhecidas, fontes, documentos e mídias permanecem no próprio
objeto. O [modelo de autoria](../authoring/models/life-entry.md) detalha o preenchimento.

## Características E Classificações

Os objetos podem selecionar eixos de `knowledge.vocabulary` em
`data.classifications`: cada entrada tem `vocabularyId` e `conceptIds`.
O conjunto verifica existência, escopo do perfil, cardinalidade e se cada ID
é um conceito selecionável. Um eixo aparece uma única vez no objeto, incluindo
o eixo de porte selecionado em `features.size`. Agrupadores de navegação
(`role: group`) não são opções selecionáveis.

Braquicefalia pertence ao eixo de conformação craniana. A classificação é
selecionada por um objeto pertinente, como uma raça, sem criar um objeto editorial
chamado “cães braquicefálicos”. Condição racial, incluindo “sem raça definida”,
é um eixo próprio. Isso não cria uma raça e não caracteriza todos os indivíduos
de uma espécie. O app pode usar esse vocabulário para classificar seus pacientes.

`data.features` permite:

- `origin`: estado known/variable/unknown; lugares de known resolvem em `geo.place`.
- `size`: zero ou um conceito de `life-sizes`, com escopo validado.
- `measurements`: faixas de massa, altura na cernelha e comprimento, com unidade
  e `sourceId` local.

As faixas têm min e/ou max, limites positivos e min <= max. Massa usa kg/g/mg;
comprimento e altura usam m/cm/mm. Contexto opcional declara sexo, estágio e
faixa etária, somente quando conhecidos. Idade usa o
[contrato temporal](protocols-contract.md); calendário e tempo decorrido são
distintos. Não há herança automática, limiares universais ou conversão implícita.

## Referências E Publicação

| Origem | Destino exigido |
| --- | --- |
| `parentNameUsageID` | `life.taxon` aceito e mais amplo |
| `acceptedNameUsageID` | `life.taxon` aceito |
| `classification` do objeto | `life.taxon` aceito de qualquer rank ou `life.breed-classification`, conforme perfil declarado |
| `taxonId` da classificação de raças | `life.taxon` aceito species/subspecies |
| `parentEntryId` | `life.entry` com a mesma `classification` |
| `classifications`, `features.size` | Vocabulário e conceitos existentes, no escopo e cardinalidade |
| `features.origin.placeIds` | `geo.place` |
| `sourceId` e `nameAccordingToSourceId` | Fontes locais da entidade |

Publicação exige dependências explícitas e nomes/rótulos no locale selecionado.
Textos e mídias seguem o [contrato editorial](editorial-contract.md).
O validador retém apenas metadados compactos; não agrega documentos ou mídia
nem produz corpus intermediário antes do DuckDB.

Gates: `mise run schemas:check`, `mise run check:life`, `mise run check`.
