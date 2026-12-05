# ADR 014 — Taxonomias Descritivas

Estado: adotada.

## Contexto

Uma classificação também pode ser consultada como assunto: família, gênero ou
espécie têm definição, descrição curta, fontes e conteúdo amplo próprios.
Sua identidade e localização pertencem à taxonomia, mesmo quando possuem página.

## Decisão

Biological usa uma entidade `life.taxon` por nível científico representado. `_entity.json`
declara identidade e relações Darwin Core; `localizedContent.summary` descreve
o nível brevemente; `editorial.documents` aponta para `_content/<locale>.md`.
Fontes e mídias usam o envelope comum. A página se identifica pelo ID do táxon.
Objetos `life.entry` referenciam esse ID em `classification`, com perfil `life.taxon`. A extensão terminal
`life.breed-classification` define `breeds`, com pai científico em `taxonId` e
conteúdo próprio, sem rank científico. Há no máximo uma definição por espécie
ou subespécie. Raças e variedades concretas ficam em editorial e apontam ao nível
por `classification` com perfil `life.breed-classification`, sem duplicar o táxon.
Uma variação editorial pode declarar `parentEntryId` de objeto da mesma classificação. Não são criados subtáxons para raças individuais.

A autoria aceita rascunhos e traduções incompletas. A publicação do táxon exige
documento revisado no locale escolhido com `description` preenchida, além dos
fatos científicos e nomes exigidos pelo perfil. Resumo é opcional. Não há herança
de textos ou mídias nem inferência de relações pelo caminho.

## Consequências

Uma página de família ou gênero dispensa outro registro em `editorial/`.
O envelope basta: não há um tipo separado de página ou serialização intermediária.
Vocabulários compactos continuam servindo a eixos de seleção. Taxonomias principais
de conditions e substance seguirão o padrão de entidades descritivas, com seus
próprios perfis e termos definidos nas respectivas tarefas.

O consumidor futuro deve aceitar documentos em taxonomies, construir páginas por
ID e consultar relações explícitas. Esta decisão não implementa a renderização
do app nem o produtor completo. Contrato: [taxonomias descritivas](../../../descriptive-taxonomies.md).
