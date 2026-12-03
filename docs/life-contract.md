# Life: Objetos E Classificações

Os perfis vigentes são `life.taxon`, `life.animal` e `life.breed`, versão 1.
Cada entidade tem ID estável e manifesto próprio. As duas fontes usam os mesmos
contratos; fatos desconhecidos podem permanecer ausentes na autoria.

## Responsabilidades E Organização

| Local | Conteúdo | Relações canônicas |
| --- | --- | --- |
| `biomedical/life/taxonomies/biological/` | Definições `life.taxon` | Pai taxonômico ou nome aceito |
| `biomedical/life/taxonomies/<eixo>/` | Vocabulários de porte, conformação e condição racial | Conceitos e seleções por ID |
| `biomedical/life/editorial/` | Objetos `life.animal` e `life.breed` | `taxonId` e classificações declaradas |

`editorial/` contém objetos do catálogo. Um `life.animal` descreve um animal
identificado no catálogo por espécie/subespécie; não representa um paciente
individual do app. Raças e variedades concretas usam `life.breed`. Um nível
classificatório, como família ou gênero, é uma definição em `taxonomies/`.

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
| `localizedContent` | Nomes e aliases por locale |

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
sem `parentNameUsageID`. Não criam animais nem descendência biológica. Sua
pasta é livre dentro da taxonomia. Nome popular traduzido não é sinônimo
científico. Características veterinárias pertencem aos objetos, não à definição
taxonômica.

Identificadores externos do táxon exigem `sourceId`. Correspondências ficam em
`externalMatches`, com relação `exact`, `close` ou `related` e identificador
com fonte local. Correspondência não funde identidades. Nenhum serviço externo
é consultado durante a validação.

## Objetos De Animais E Raças

`life.animal.data.taxonId` é obrigatório e aponta a `life.taxon`.
`life.breed.data` contém `kind: breed` ou `kind: variety` e o mesmo vínculo
`taxonId`. Uma variedade concreta exige `parentBreedId`; uma raça não recebe
esse campo. Pai e variedade apontam ao mesmo táxon, sem ciclos. Variedade não
é um rank científico nem um agrupamento por uma característica isolada.

O táxon do objeto deve ser aceito e ter rank species/subspecies quando esses
fatos estão declarados. A autoria permite referenciar um táxon em elaboração;
a publicação exige sua definição completa e inclusão na seleção.

Exemplo estrutural de objeto:

```json
{
  "id": "animal-id",
  "profile": "life.animal",
  "schemaVersion": 1,
  "localizedContent": {"name": {"pt-BR": "Nome do animal"}},
  "data": {"taxonId": "taxon-id"}
}
```

## Características E Classificações

Os objetos podem selecionar eixos de `knowledge.vocabulary` em
`data.classifications`: cada entrada tem `vocabularyId` e `conceptIds`.
O conjunto verifica existência, escopo do perfil, cardinalidade e se cada ID
é um conceito selecionável. Um eixo aparece uma única vez no objeto, incluindo
o eixo de porte selecionado em `features.size`. Agrupadores de navegação
(`role: group`) não são opções selecionáveis.

Braquicefalia pertence ao eixo de conformação craniana. A classificação é
selecionada por um objeto pertinente, como uma raça, sem criar um animal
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
| `taxonId` do objeto | `life.taxon` aceito species/subspecies |
| `parentBreedId` | `life.breed` com o mesmo `taxonId` |
| `classifications`, `features.size` | Vocabulário e conceitos existentes, no escopo e cardinalidade |
| `features.origin.placeIds` | `geo.place` |
| `sourceId` e `nameAccordingToSourceId` | Fontes locais da entidade |

Publicação exige dependências explícitas e nomes/rótulos no locale selecionado.
Textos e mídias seguem o [contrato editorial](editorial-contract.md).
O validador retém apenas metadados compactos; não agrega documentos ou mídia
nem produz corpus intermediário antes do DuckDB.

Gates: `mise run schemas:check`, `mise run check:life`, `mise run check`.
