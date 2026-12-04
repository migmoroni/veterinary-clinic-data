# Acervo De Teste De Conhecimento

Esta fonte permite experimentar autoria, relações, idiomas, documentos, mídias e
integração futura com DuckDB/SQLite. As entidades têm nomes e contextos concretos;
os fatos são ilustrativos, sem conferência científica ou regulatória nesta etapa.
Os mesmos schemas validam os objetos oficiais e de teste. Referências resolvem
neste editorial e em `../knowledge-taxonomies/`, compondo um catálogo único.

## Organização

Todos os objetos ficam em `editorial/` do domínio; as classificações ficam
em `../knowledge-taxonomies/<domínio>/taxonomies/`. A organização interna é
livre, com relações explícitas por ID. Os caminhos taxonômicos abaixo pertencem
à fonte compartilhada.

Em life, `taxonomies/biological/` contém 18 táxons científicos e dois níveis
terminais `breeds`, de cães e gatos. São entidades descritivas: cada uma tem manifesto, resumo e página em
`_content/` nos seis idiomas. O conteúdo pertence ao próprio táxon, incluindo
os níveis superiores, que podem ter página sem objeto editorial.
`editorial/eukaryota/animalia/` organiza cães, gatos, lobo, Toxocara canis e
raças como convenção de navegação. Os níveis intermediários são apenas pastas;
seus dados taxonômicos pertencem às definições em taxonomies.
Todos esses objetos usam `life.entry`, com `classification: {id, profile}`
para um táxon científico de qualquer rank ou o nível geral `breeds`, que
referencia a espécie/subespécie por `taxonId`. A variedade de Poodle declara
seu pai em `parentEntryId`.
Raças individuais existem somente em editorial. `Canis familiaris` consta nos
aliases do táxon do cão doméstico.

`taxonomies/skull-conformations/` define braquicefalia, selecionada pelo objeto
Pug. `taxonomies/breed-status/` define condição racial; “sem raça definida”
não cria raça ou objeto que represente uma espécie inteira. Porte usa seu eixo
próprio em `taxonomies/sizes/`.

`catalog/products/editorial/medications/` contém quatro produtos individuais:

- `antiparasitics/drontal-plus/`: comprimidos com três substâncias ativas.
- `antiparasitics/drontal-puppy/`: suspensão oral com identidade própria.
- `vaccines/defensor/`: vacina relacionada à raiva.
- `antibiotics/synulox-50-mg/`: uma formulação antimicrobiana.

Os componentes apontam para substâncias; caixas e frascos são apresentações do
produto. `biomedical/substance/` demonstra bases, sais, hidratos, antígeno e uma
mistura química. `biomedical/conditions/` reúne toxocaríase, raiva e piodermite,
com hospedeiros e agentes etiológicos em relações distintas. Também demonstra
febre, gestação, fratura, síndrome vestibular e comportamento estereotipado.
Classificações MeSH admitem vários conceitos e correspondências externas
permanecem explícitas. As atribuições destes exemplos são ilustrativas.

`catalog/manufacturers/` contém organizações com nomes próprios. Em
`catalog/manufacturers/editorial/zoetis/`, arquivos PNG, WAV, MP4 e PDF servem
como controles de mídia, com autoria, direitos, legendas e referências no texto.
Não representam fotografias, publicidade ou documentos oficiais do fabricante.

`clinical/protocol/editorial/` contém moldes de vermifugação canina e vacinação antirrábica,
com produtos correspondentes, etapas, períodos e encerramento explícitos. Os
períodos testam a estrutura; não constituem calendários clínicos certificados.

## Verificação

```bash
mise run knowledge:check -- --root knowledge-test --mode authoring
mise run check:publication
```

O gate de publicação inclui este editorial e toda a base compartilhada nos seis idiomas. Novos exemplos
entram sem manter uma lista manual de IDs. O acervo oficial registra separadamente
sua seleção publicável e suas lacunas; o build escolhe um editorial e combina
com a taxonomia compartilhada. Consulte o [contrato de composição](../docs/source-composition.md).

Consulte a [política de organização](../docs/knowledge-test-organization.md),
[autoria](../knowledge-authoring.md) e a [ADR 013](../docs/plans/knowledge-reform/adr/013-authoring-and-test-corpus.md).
