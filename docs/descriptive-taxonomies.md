# Taxonomias Descritivas

Uma taxonomia descritiva contém entidades classificatórias com identidade,
relações e conteúdo próprios. Cada nível pode ser consultado e apresentado em
uma página pelo seu ID, mesmo sem existir um objeto correspondente em
`editorial/`. `biomedical/life/taxonomies/biological/` aplica esse padrão com o
perfil científico `life.taxon` e a extensão terminal `life.breed-classification`,
conforme o [contrato life](life-contract.md). Os termos Darwin Core pertencem
à definição científica; o nível geral de raças tem semântica própria do catálogo.

## Estrutura De Um Nível

```text
biological/
└── eukaryota/
    ├── _entity.json
    ├── _content/
    │   └── pt-BR.md
    └── animalia/
        ├── _entity.json
        ├── _content/
        │   └── pt-BR.md
        └── chordata/
            ├── _entity.json
            └── _content/
                └── pt-BR.md
```

Cada pasta que representa um nível da taxonomia tem seu `_entity.json` e seus
Markdowns em `_content/`. A raiz `biological/` é um contêiner, não um táxon.
`_content/` e `_media/` são recursos do nível imediato, não níveis taxonômicos.
Organizamos a árvore para acompanhar as relações declaradas; IDs, rank e pai
continuam explícitos no manifesto, sem serem derivados do caminho. Um sinônimo
usa `acceptedNameUsageID`; sua posição física não cria descendência biológica.

| Informação | Local |
| --- | --- |
| Identidade e perfil | `id`, `profile`, `schemaVersion` |
| Nome e aliases traduzidos | `localizedContent.name` e `aliases` |
| Descrição curta, quando conhecida | `localizedContent.summary` por locale |
| Fatos e relação classificatória | `data` conforme o perfil científico ou a classificação de raças |
| Página por idioma | `editorial.documents` → `_content/<locale>.md` |
| Fontes, imagens e outros recursos | Envelope e contrato editorial comum |

O resumo é escrito para listagens e cartões. O Markdown é o texto da página;
não copiamos um no outro nem exigimos que sejam iguais. Não há fallback de idioma,
extração automática do resumo ou herança do texto do pai. As seções iniciais de
`life.taxon` e `life.breed-classification` são `description` e `references`; subtítulos livres permitem detalhar
o táxon. Novas seções estruturadas passam pelo registro editorial.

O campo `editorial` do manifesto descreve documentos e recursos de qualquer
entidade. Ele não determina a pasta `editorial/`: uma entidade classificatória
continua em `taxonomies/`, inclusive quando tem resumo, página e mídia.

## Relação Com Os Objetos

Todo objeto `life.entry` declara `classification: {id, profile}`. O destino
pode ser `life.taxon` em qualquer rank científico, inclusive com descendentes,
ou `life.breed-classification` para o nível geral `breeds`. Esse nível aponta
à espécie/subespécie por `taxonId`. O ID do objeto e o ID de sua classificação
são distintos. A página da classificação explica seu nível; a página do objeto
apresenta seu conteúdo próprio, para qualquer grupo de seres vivos.

```text
taxonomies/biological/.../canis-lupus-familiaris/
├── _entity.json                      life.taxon
├── _content/<locale>.md
└── breeds/
    ├── _entity.json                  life.breed-classification → taxonId
    └── _content/<locale>.md

editorial/.../pug/_entity.json         life.entry → classification de breeds
```

`breeds/` descreve o nível geral de raças, uma extensão do catálogo além dos
ranks científicos. É terminal: raças individuais ficam em `editorial/`, sem
subtáxons duplicados. Cada espécie/subespécie tem no máximo uma definição desse
nível; as fontes incluem as classificações de raças caninas e felinas.
Consulte o [modelo de autoria de breeds](../authoring/models/life-breed-classification.md).

Não mantemos listas inversas de objetos ou descendentes nos manifestos. O
consumidor encontra filhos científicos por `parentNameUsageID`, o nível de
raças por `taxonId` e objetos por `classification.id`. Variações editoriais com
pai conhecido usam `parentEntryId` de objeto da mesma classificação. A consulta
pode percorrer a cadeia de IDs, sem copiar ou herdar conteúdo ou características.

Links textuais usam `entity:<id>` e seguem a seleção fechada de publicação.
Não é necessário escrever esses links para que a relação estruturada exista.
Um táxon pode ser publicado com seus ancestrais sem incluir todos os seus filhos
ou objetos. A página se identifica pelo ID do táxon, sem um segundo ID de página;
o documento mantém seu ID local para revisão e idioma.

## Autoria E Publicação

A autoria aceita fatos e traduções incompletos. Quando o texto não foi escrito,
o Markdown declarado pode conter apenas as seções vazias e ficar `draft`.
Ausência de resumo é informação ainda não fornecida, sem texto fictício no
acervo oficial. Entidades em elaboração também podem ainda não declarar documentos.

Publicar `life.taxon` exige a definição científica, nome no locale e documento
nesse mesmo locale, `reviewed`, com `description` preenchida. O registro de
seções não pode remover esse mínimo. `life.breed-classification` exige nome,
pai científico e o mesmo mínimo de página; não declara nome ou rank científico.
Fontes citadas precisam resolver e estar
em `references`; mídia segue as validações comuns. A publicação não certifica
exatidão científica. O acervo de teste exercita todos os idiomas com conteúdo
ilustrativo; o oficial mantém os rascunhos explícitos.

## Aplicação Nos Outros Domínios

O padrão reutilizável é **entidade por nó + relações tipadas + resumo localizado
+ documentos e recursos do envelope comum**. Não exige um segundo formato, um
campo genérico de atributos ou um corpus intermediário.

Vocabulários compactos continuam adequados para eixos de seleção, como porte.
Sua árvore de conceitos embutida não fornece uma página independente por conceito.
Substance aplica esse padrão em `taxonomies/mesh/` e `taxonomies/chebi/`, com
perfis distintos, múltiplos pais e referências explícitas nos objetos. O
[contrato de taxonomias de substâncias](substance-taxonomies.md) define a
abrangência MeSH e as relações químicas/funcionais ChEBI. A taxonomia principal
de conditions tem tarefa própria. Termos Darwin Core pertencem a life.

Os conceitos regulatórios de products também são descritivos, com identidade,
fontes, edição e páginas próprias. O vínculo ao produto exige jurisdição e
escopo, conforme [regulação de produtos](product-regulatory.md).
