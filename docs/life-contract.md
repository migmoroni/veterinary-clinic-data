# Life: Taxonomia E Conhecimento Veterinário

Perfis vigentes: `life.taxon`, `life.breed` e `life.group`, versão 1. Cada nó
tem um `_entity.json` em `knowledge/biomedical/life/editorial/`. Diretórios
organizacionais sem manifesto são permitidos. Os perfis são usados pelos
acervos oficial e de teste; modelos de autoria e fixtures são sintéticos.

## Taxon E Darwin Core

Adotamos termos da classe Taxon do [Darwin Core 2026-10-13](https://dwc.tdwg.org/list/).
O vocabulário define relações distintas para pai e nome aceito. Nosso contrato
JSON seleciona esses termos; não declara um Darwin Core Archive completo.

| Campo autoral | Significado/mapeamento |
| --- | --- |
| `id` do envelope | `taxonID`; não existe uma segunda cópia em data |
| `data.scientificName` | Nome científico completo, com autoria quando conhecida |
| `data.taxonRank` | Rank explícito de uma lista fechada; não é profundidade |
| `data.taxonomicStatus` | `accepted` ou `synonym` na classificação documentada |
| `data.parentNameUsageID` | Pai aceito mais próximo representado no recorte |
| `data.acceptedNameUsageID` | Destino aceito do sinônimo; não é pai |
| `data.nameAccordingToSourceId` | Fonte local da interpretação taxonômica |
| `data.nomenclaturalCode` opcional | Código nomenclatural declarado pela fonte |
| `localizedContent.name` e aliases | Nomes populares e variantes por locale |

Nome, rank, status e fonte da interpretação podem faltar na autoria e são
obrigatórios na publicação. Ausência não autoriza inferência. O `sourceId`
resolve em `sources` da própria entidade. O título da fonte fornece o contexto
de `nameAccordingTo`; seu URL, se houver, corresponde a `nameAccordingToID`.
Isso evita copiar uma citação no corpo e novamente no envelope. Ausência de URL
não autoriza inventar um; uma fonte impressa pode ser identificada por citação.

Os ranks permitidos estão no schema. Pai e filho podem pular ranks; se ambos
estão na lista ordenada, o pai deve ser mais amplo. Um nó sem pai representa
uma raiz do recorte, sem afirmar que é raiz universal. Não se escreve kingdom,
family, genus e uma lista de ancestrais novamente em cada descendente.

O teste estrutural recusa um nome de espécie com apenas um termo, como
`Cachorro`. Ele verifica a forma mínima gênero/epíteto, sem certificar validade
nomenclatural ou existência do táxon. A fonte e a revisão editorial continuam
necessárias. Não inferimos a classificação científica dos dados atuais.

Um sinônimo exige `acceptedNameUsageID`, não aceita `parentNameUsageID` nem
características próprias e aponta diretamente para um táxon `accepted`.
Sua pasta fica dentro do táxon aceito, podendo usar um diretório organizacional
`synonyms/`. Essa proximidade é editorial: não cria descendência taxonômica.
Sinônimos em cadeia, referência a si e ciclos são erros.

Identificadores externos do táxon exigem `sourceId`, além de sistema e valor.
Eles identificam o próprio registro. Correspondências com outros conceitos
ficam em `data.externalMatches`: `relation` (`exact`, `close` ou `related`) e
`identifier`, também com fonte local. `exact` declara circunscrição equivalente
após revisão; não funde IDs nem implica equivalência de outros registros com
nome igual. Não consultamos GBIF ou outros serviços durante a validação.

## Raças E Grupos

`life.breed.data` contém `kind: breed` ou `kind: variety` e `taxonId` apontando
para táxon em rank species/subspecies. Na autoria, status e rank do destino podem
estar ausentes; se declarados, devem cumprir essas regras. Publicação exige táxon
aceito com definição completa. `variety` exige `parentBreedId`;
`breed` não aceita esse campo. Pai e variedade devem apontar ao mesmo táxon.
Variedades podem ter variedades, mantendo a semântica veterinária e sem ciclos.

`life.group.data` contém `kind: mixed-breed` ou `kind: veterinary`, `taxonId`
aceito e `parentGroupId` opcional. Subgrupos usam o mesmo táxon. Um grupo “sem
raça definida” não é uma raça ou um rank científico. Estes perfis não aceitam
`scientificName`, `taxonRank` ou relação de sinônimo.

A entidade de raça ou grupo recebe nomes por locale. O contrato não exige nome
latino inventado. Alterar nome ou tradução não altera ID nem referências de
produto/protocolo. Este modelo representa grupos dentro de um táxon; não afirma
filiação genética, cruzamento ou reconhecimento por uma associação de criadores.

## Coerência Das Pastas

O validador encontra o manifesto ancestral mais próximo, ignorando apenas
diretórios organizacionais sem manifesto. Não usa o nome de uma pasta como ID.

| Nó | Ancestral editorial exigido |
| --- | --- |
| Táxon aceito com pai | Entidade de `parentNameUsageID`, também aceita |
| Táxon aceito sem pai | Nenhuma entidade ancestral; raiz do recorte |
| Sinônimo | Entidade de `acceptedNameUsageID` |
| Raça | Entidade de `taxonId` |
| Variedade | Entidade de `parentBreedId` |
| Grupo sem pai | Entidade de `taxonId` |
| Grupo com pai | Entidade de `parentGroupId` |

Um manifesto de outro perfil também conta como ancestral: não é ignorado para
aprovar um caminho incorreto. Divergência informa ID declarado, ID esperado e
os caminhos envolvidos. Referências ausentes ou de perfil errado são erros.
Mover uma pasta com seu nó preserva IDs; ao reclassificar, atualizar a relação
canônica. O validador não move arquivos ou corrige pais automaticamente.

## Características Veterinárias

Táxons aceitos, raças e grupos podem conter `data.features`:

- `origin`: o tipo comum known/variable/unknown; lugares resolvem em `geo.place`.
- `size`: seleção de zero ou um conceito do eixo `life-sizes`. O próprio eixo
  deve permitir os perfis life; porte não determina medidas numéricas.
- `measurements`: faixas de massa corporal, altura na cernelha ou comprimento
  corporal, cada uma com `kind`, `range` e `sourceId` local obrigatório.

Massa usa kg/g/mg; comprimento/altura usam m/cm/mm. A faixa tem ao menos min ou
max, limites positivos e min <= max. Valores parciais são válidos: um limite
omitido não equivale a zero, ilimitado ou desconhecimento universal.

`context`, quando informado, tem campos tipados `sex` (male/female/all),
`lifeStage` (neonate/juvenile/adult/senior) e `age` (faixa temporal não negativa
com `basis` e unidade explícitos). Pode informar apenas o que a fonte sustenta. `all` é informação
afirmada pela fonte, nunca preenchimento automático. Não há conversão automática
de unidade, limiar etário universal nem herança de características entre nós.
Sem contexto declarado, o consumidor não pode apresentar a faixa como específica
de sexo, idade ou estágio. A idade usa o tipo temporal canônico descrito em
[protocols-contract.md](protocols-contract.md): calendário e tempo decorrido
são distintos, sem conversão automática. Não se deriva expectativa de vida
de uma faixa etária contextual.

Textos longos e mídias seguem o [contrato editorial](editorial-contract.md). Nomes,
aliases e resumo do nó já usam o envelope, inclusive nos ancestrais. Não é
preciso criar um segundo nó de conteúdo para acrescentar conhecimento ao táxon.

## Matriz De Referências E Publicação

| Campo | Destino | Ausência e publicação |
| --- | --- | --- |
| parentNameUsageID | life.taxon accepted, rank superior | Ausente só em raiz; presente entra na seleção |
| acceptedNameUsageID | life.taxon accepted | Obrigatório em synonym; destino entra na seleção |
| taxonId | life.taxon accepted species/subspecies | Obrigatório em raça/grupo; destino entra na seleção |
| parentBreedId | life.breed, mesmo táxon | Obrigatório em variety; destino entra na seleção |
| parentGroupId | life.group, mesmo táxon | Opcional; presente entra na seleção |
| nameAccordingToSourceId, sourceId | sources/id da própria entidade | Presente sempre resolve, sem dependência global |
| features/origin/placeIds | geo.place | Apenas known; destinos entram na seleção |
| features/size | knowledge.vocabulary life-sizes + conceito local | Opcional; eixo, conceito, escopo e cardinalidade são verificados |

Publicação exige nome no locale para cada entidade e rótulos dos vocabulários
selecionados. Sinônimo não recebe fallback de nome ou relações do registro aceito.
O autor seleciona explicitamente todas as dependências; o validador não completa
o pacote. Fontes e medidas são verificadas estruturalmente, sem certificar fatos.

`tools/life.py` retém só metadados necessários de identidade, caminhos, rank,
status e referências. Não agrega textos/mídias nem gera outro corpus antes do
DuckDB. Gates: `mise run schemas:check`, `mise run check:life`, `mise run check`.
