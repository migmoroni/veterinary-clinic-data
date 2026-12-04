# Contrato De Organizações E Produtos

## Exemplos Que Definem A Identidade

| Caso sintético | Identidade e autoria |
| --- | --- |
| Organização Alfa fabrica e distribui | Um `catalog.organization`, dois vínculos de papéis no produto |
| Alfa fabrica um acessório e um medicamento | Dois produtos referenciam a mesma organização |
| Organização Beta é titular da marca | Vínculo brandOwner distinto do fabricante Alfa |
| Acessório com uma caixa, sem GTIN | `catalog.product` general, apresentação local, sem campos medicinais |
| Solução A + B, frascos de 20 e 50 mL | Um produto medicinal e uma formulação; duas apresentações com IDs locais |
| Solução A + B com concentração diferente | Outro produto/ID; pode ocupar pasta irmã sob agrupamento legível sem manifesto |
| Outra forma farmacêutica ou composição | Outro produto/ID, não texto alternativo de embalagem |
| Autorizações no Brasil e nos EUA | Entradas contextualizadas por autoridade, jurisdição, titular e código; nenhum campo específico de país |

Uma entidade medicinal representa uma preparação/formulação comercial definida.
Seu nome pode coincidir com outro produto; nomes e pastas não unem identidades.
A formulação é única e inline em `data.formulation`; seu escopo é o ID do produto.
Não há uma entidade de formulação separada sem necessidade de compartilhá-la.
Trocar uma embalagem não duplica monografia ou ingredientes. Formulação diferente
exige novo produto, não reutilização silenciosa de IDs. Correção editorial de
um fato sobre a mesma preparação preserva seu ID. A distinção entre correção e
novo produto requer revisão da fonte; um validador de estado único não compara
revisões para inferir mudança de identidade física.

## Padrões E Fronteiras

Os perfis próprios selecionam conceitos de
[Schema.org Organization](https://schema.org/Organization) e
[Product](https://schema.org/Product), referência 30.1, de
[GS1 Product](https://ref.gs1.org/voc/Product) e de
[FHIR R5 Medication Definition](https://hl7.org/fhir/R5/medication-definition-module.html).
[FHIR Ingredient](https://hl7.org/fhir/R5/ingredient.html) orienta a distinção entre
substância, papel e força no produto. Não se implementa serialização FHIR,
conformidade integral GS1/IDMP, estoque, venda, lote ou prescrição.

Os dados continuam JSON autoral lido diretamente pelo DuckDB na fase 10.
As ferramentas não geram um corpus intermediário. `knowledge/` é a fonte oficial;
`knowledge-test/` contém exemplos completos sem certificação factual. Documentos e mídia seguem o [contrato editorial](editorial-contract.md).

## Organização

`catalog.organization` versão 1 ocupa pasta própria sob
`catalog/manufacturers/editorial/`, mesmo quando sua participação é como marca,
distribuidor, autoridade ou titular de autorização. Não há lista inversa de produtos.
`data: {}` é um rascunho válido. Campos opcionais: `definitionSourceId`,
`website` HTTP(S), `contacts`, `locations`, `serviceAreas`, `categories` e
`classifications`. Contatos têm finalidade, fonte e ao menos email ou telefone;
a verificação de email é sintática e não confirma entrega. Localização contém
lugar, fonte e endereço textual opcional; área atendida é outra relação.

Categorias usam `manufacturer-types`, exatamente um conceito quando presentes.
Classificações usam `manufacturer-classifications`, com fonte e contexto geral
ou de jurisdição. Jurisdição exige lugares e `asOf` como data completa. A estrutura
não confirma certificação, licença ou classificação regulatória da organização.
Papéis no produto não são deduzidos da categoria, do nome nem de capacidades
repetidas na organização. Uma mesma organização pode exercer vários papéis.

Identificadores exigem fonte local. GLN de parte, quando disponível, usa sistema
`https://ref.gs1.org/ai/417`, 13 dígitos e checksum GS1; é opcional. Um GLN de
local físico não é automaticamente identificação da organização. Consulta:
[GS1 AI 417](https://ref.gs1.org/ai/417).

## Produto E Papéis

`catalog.product` versão 1 ocupa pasta própria sob `catalog/products/editorial/`.
`data.kind` é `general` ou `medicinal`; é o mínimo obrigatório de autoria.
`definitionSourceId`, `contentUnit`, categorias, classificações, organizações,
aplicabilidade, alvos, apresentações e autorizações são enriquecimentos.
`formulation` pertence somente a medicinal. Não se exige forma ou ingredientes
em um produto comum. Rascunho pode não conhecer a formulação, sem inventá-la.

Categorias selecionam exatamente um conceito de `product-types` quando presentes.
Classificações selecionam `product-classifications`, com fonte e contexto explícitos.
Forma e via são eixos distintos; não cabem nesse campo de classificações.

`organizations` contém `organizationId`, `role` e `sourceId`. Papéis permitidos:
manufacturer, brandOwner e distributor. Titular e autoridade são declarados no
contexto de cada autorização, evitando outra afirmação duplicada no produto.
O schema rejeita papel regulatório usado como vínculo comercial genérico.
Não se exige fabricante conhecido para iniciar autoria.

## Formulação, Composição E Medidas

`formulation` tem `form` (um conceito de `pharmaceutical-forms`), `routes`
(conceitos de `administration-routes`) e `components`. Campos podem faltar no
rascunho. Cada componente tem `id` local ao produto, `substanceId`, `role`
(active, excipient ou adjuvant) e `sourceId`. `strength` é opcional; quando existe,
é uma razão com `numerator` e `denominator`, ambos quantidade positiva e unidade.
A força pertence à substância declarada: não converter sal em base por nome.
O mesmo substanceId não se repete com outro papel ou outra força na preparação;
materiais distintos usam identidades distintas, sustentadas pelas fontes.

`contentUnit` fixa o tipo de conteúdo da preparação comercial: massa, volume
ou contagem de itens. As unidades aceitas são kg/g/mg/ug, L/mL e UCUM `1`,
respectivamente. Não é uma dose. O denominador da razão deve ter a mesma dimensão
de `contentUnit`; a apresentação também. Não há conversão numérica implícita;
mg e g são reconhecidos como massa, mas o texto autoral não é reescrito.
`1` representa itens no conteúdo da embalagem; nesse contexto, o valor é inteiro.
Um percentual sem base massa/massa, massa/volume ou volume/volume não substitui
a razão explícita. Tempo, comprimento e percentuais não são quantidade de pacote.

Razões descrevem a preparação comercial como fornecida, não dose administrada,
diluição ou concentração após preparo. Se a fonte não permite essa interpretação,
a força estruturada fica ausente; informação com outro contexto permanece no
texto editorial com a fonte. Não deduzir unidades, potência ou preparo de valores.
Unidades fora do subconjunto UCUM precisam de revisão explícita do contrato,
sem números ou unidades fictícias para aprovar um registro.

## Apresentações E Identificadores Comerciais

`presentations` contém `id`, `localizedContent` (nome por locale), `packageCount`,
`content` e `sourceId`; GTIN e `availability` são opcionais. `packageCount` é o
número de embalagens primárias na unidade comercial, inteiro positivo. `content`
é a quantidade por embalagem primária. Exemplo: 10 ampolas de 2 mL são count 10
e content 2 mL; um frasco de 20 mL é count 1 e content 20 mL. O total pode ser
derivado; não é outro campo autoral. Embalagens aninhadas e kits com preparações
heterogêneas não são inventados como uma única concentração.

Cada apresentação pertence à única formulação do produto. Não contém outra
composição, forma, formulação ou ID de outro produto para sobrescrevê-la.
Declarar apresentações ou razões exige `contentUnit`; dimensões incompatíveis
são erros. IDs locais de apresentações e componentes têm espaços de nomes
separados. Reordenar, renomear pasta ou traduzir não troca o ID. A identidade
externa é a tupla `(productId, presentationId)` ou `(productId, componentId)`;
não concatenar IDs opacos com separadores arbitrários nem usar índices da lista.
Os schemas de referência e `product_item_facts` verificam o proprietário e o
subitem, para uso pelos consumidores de contrato. O banco de saída pode usar
chaves compostas; sua implementação pertence ao servidor após a reforma.

GTIN é texto de 8, 12, 13 ou 14 dígitos com checksum GS1. Fica apenas na unidade
comercial, nunca no cabeçalho do produto. Para verificar colisões, a chave
comparável é preenchida à esquerda até 14 dígitos, sem alterar o valor autoral:
formas com zeros de preenchimento identificam o mesmo GTIN. Um GTIN não pertence
a duas apresentações em todo o acervo, inclusive produtos/jurisdições distintos.
Validação de formato/checksum não comprova atribuição a uma empresa ou produto.
Referências: [formatos GS1](https://support.gs1.org/support/solutions/articles/43000734355-what-is-the-required-format-of-gtin-in-gs1-edi-standards-),
[exemplos GS1](https://ref.gs1.org/guidelines/2d-in-retail/) e
[GTIN Management](https://ref.gs1.org/standards/gtin-management/1.1.0/).

`availability` pertence à apresentação: lugar, status marketed/discontinued/unavailable,
`asOf` e fonte. Não implica autorização, estoque ou disponibilidade clínica atual.
A mesma apresentação pode ter afirmações em datas/lugares diferentes; não repetir
um lugar/data com status conflitante. Idioma não determina mercado.

## Autorizações E Aplicabilidade

Uma autorização tem `id` local estável, único dentro do produto, e `identifier` (system/value/version opcional), `authorityId`,
`holderId`, `jurisdictionId` e `sourceId`. O identificador não leva outra fonte
aninhada. `presentationIds`, quando presente, restringe o escopo a apresentações
existentes do próprio produto; ausente significa escopo do produto. Não repetir
a mesma autoridade/sistema/código/jurisdição/edição em entradas separadas; reunir
as apresentações no mesmo vínculo. Não inferir validade ou situação legal a
partir de um número, da disponibilidade comercial ou da mera presença do vínculo.

`applicableTaxa` contém taxonId e fonte. Destinos são `life.taxon` aceitos; não
se expande automaticamente para descendentes nem se aceita sinônimo silenciosamente.
`marketAreas` contém lugar e fonte de cobertura comercial declarada para o produto.
Não significa disponibilidade atual de uma apresentação, estoque ou autorização.
`applicableLifeStages` contém `stage` (neonate/juvenile/adult/senior) e fonte por
entrada. `therapeuticSpectrum`, opcional em medicinal, contém `kind` (broad/narrow)
e fonte; não determina dose, equivalência ou indicação individual.

`targets` contém `target`, `purpose` (prevents/treats/controls) e fonte.
`purpose` pode faltar na autoria quando desconhecido; a publicação exige o campo. `target`
é referência explícita a `condition.monograph` ou `life.taxon`, ou seleção de
conceitos de `product-targets`. Grupo de busca não se transforma em doença ou
agente. Táxon-alvo não é a espécie que pode receber o produto.

## Regulação De Produtos Medicinais

`data.regulatory` referencia conceitos descritivos de
`catalog/products/taxonomies/regulatory/`, perfil `catalog.regulatory-concept`.
Cada vínculo exige conceito, jurisdição, autoridade, fonte própria, data da
verificação e escopo explícito de produto/apresentações. Vigência, notas e
`authorizationId` são opcionais; referências presentes precisam resolver.
Autorizações têm IDs locais; apresentações e jurisdição limitam seu escopo.

Conteúdo regulatório comercial pertence a products. Substâncias não recebem
esse estado; a composição não gera inferências de venda, prescrição ou permissão.
Classificações comerciais de product-classifications continuam em seu eixo.
Conceitos regulatórios têm códigos/edições e páginas próprios. Dados ausentes
permanecem desconhecidos. Contrato e referências:
[product-regulatory.md](product-regulatory.md). Guia:
[autoria regulatória](../authoring/models/product-regulatory.md).

## Matriz De Referências

| Origem | Destino/escopo | Cardinalidade quando presente |
| --- | --- | --- |
| Fontes em fatos, identificadores e componentes | sources da própria entidade | 1 por afirmação |
| Produto organizations | catalog.organization | 1 por vínculo de papel |
| Localização/área, contexto, disponibilidade e jurisdição | geo.place | 1 por vínculo, ou lista não vazia no contexto |
| Autorização authorityId/holderId | catalog.organization | 1 de cada por autorização |
| Autorização presentationIds | Apresentações do mesmo produto | Lista única não vazia; ausência significa produto |
| Componente substanceId | substance.definition | 1 por componente |
| applicableTaxa e alvo life | life.taxon aceito | 1 por afirmação |
| Alvo condição | condition.monograph | 1 por afirmação |
| Categorias/classificações/forma/via/alvos | knowledge.vocabulary, eixo fixado no campo | Cardinalidade local e do vocabulário |
| Referência de apresentação/componente | catalog.product + ID local do tipo correto | Exatamente um proprietário e um subitem |

Referências sempre resolvem na autoria. Publicação exige fechamento explícito
de entidades e nomes no idioma escolhido, incluindo nomes das apresentações.
Organização exige fonte da definição. Produto exige fonte da definição, ao menos
uma apresentação e contentUnit; medicinal exige forma, vias, componentes e ao
menos um active. Força pode continuar ausente quando desconhecida, sem insinuar
que um catálogo é uma tabela de prescrição. Dependência de uma condição continua
sujeita à comprovação do documento revisado pelo gate editorial.
Integridade/publicação estrutural não certifica revisão clínica ou regulatória.
