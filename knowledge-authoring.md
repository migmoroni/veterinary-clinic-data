# Autoria De Conhecimento

Edite `knowledge-taxonomies/` para classificações compartilhadas, `knowledge/`
para objetos oficiais e `knowledge-test/` para objetos de teste. A validação
combina as taxonomias com um único editorial, sob o mesmo contrato. JSON, Markdown e
mídia são sincronizados integralmente com a máquina que executará o pipeline.

1. Copie o modelo do perfil em `authoring/examples/`: objetos em `editorial/`,
   classificações em `knowledge-taxonomies/<domínio>/taxonomies/`.
2. Crie um ID estável e preencha os nomes e fatos conhecidos no `_entity.json`.
3. Declare relações e classificações por ID nos campos próprios. A organização
   de pastas é livre. Em life, usamos a hierarquia biológica como convenção,
   com as definições científicas em `taxonomies/biological/`.
4. Omita fatos desconhecidos. Nome científico, rank, status taxonômico, natureza
   da substância e fontes podem estar em elaboração, conforme o perfil. Relações,
   unidades e identificadores presentes continuam sujeitos à integridade.
5. Adicione textos em `_content/<locale>.md`, com headings como
   `## [Descrição](#description)`, e registre os documentos em `editorial.documents`.
6. Coloque mídia em `_media/` e declare recursos, variantes, direitos, autores e
   textos alternativos/legendas. Não faça inventário manual de bytes ou hashes.
7. Valide a composição escolhendo o editorial com `--root`. Ao editar uma
   taxonomia compartilhada, valide os dois editoriais. Para publicar, informe explicitamente os IDs da seleção
   e suas dependências, além do locale.

```bash
mise run knowledge:check -- --root knowledge --mode authoring
mise run knowledge:check -- --root knowledge-test --mode authoring
mise run knowledge:check -- --root knowledge --mode publication --id br --locale pt-BR
```

Todos os mapas usam locales explícitos: `pt-BR`, `pt-PT`, `gn-PY`, `en-US`,
`es-ES` e `fr-FR`. Não há fallback. Nomes científicos, códigos e fatos neutros
não precisam ser repetidos como traduções. Publicação exige os textos necessários
no idioma selecionado e revisão editorial quando o perfil a exige.

Em `life/taxonomies/biological/`, cada nível tem seu manifesto e `_content/`.
Escreva o resumo curto em `localizedContent.summary` e a página no Markdown.
Não é preciso criar objeto em `editorial/` para dar uma página à classificação.
Pais e nomes aceitos permanecem referências explícitas. O
[modelo de táxon](authoring/models/life-taxon.md) detalha o procedimento.
O [modelo de breeds](authoring/models/life-breed-classification.md) define o nível
terminal geral de raças e aponta ao táxon científico por `taxonId`.
Objetos `life.entry` usam `classification: {id, profile}` para esse nível ou
para um táxon científico de qualquer rank, inclusive com descendentes.
O [modelo de objeto](authoring/models/life-entry.md) detalha a autoria.
Raças individuais ficam em editorial.

Em substance, os conceitos ficam em `taxonomies/mesh/` e `taxonomies/chebi/`.
Conditions usa `taxonomies/mesh/`, compartilhando o perfil knowledge.mesh-concept
e a identidade por código com substance. Objetos de condições admitem múltiplos
vínculos meshClassifications com fonte; confira o [contrato](docs/conditions-taxonomy.md).
Cada um tem manifesto e página; objetos em `editorial/` usam `classifications`.
Informe conceptId, relation e a fonte da atribuição. Uma classe pode ter múltiplos
pais; organize a pasta por um deles e declare todos no manifesto. Consulte o
[modelo de classificação](authoring/models/substance-classification.md).

Rótulos de campos ficam em `authoring/field-labels.json`; não são conceitos
selecionáveis do catálogo. Os vocabulários de domínio ficam em `taxonomies/`.
Via e forma farmacêutica usam eixos distintos. Origem variável usa o estado de
`origin`; não é uma localidade. O registro único de seções fica em `knowledge-taxonomies/_standards/sections.json`.

`clinical/protocol/editorial/` fornece moldes de sequência e períodos. Seus IDs organizam
a autoria; o uso no app materializa estrutura e relações próprias no banco privado.

A preservação da reforma tem evidência específica no plano. Ela não é inventário
manual de autoria nem entrada do build. DuckDB lerá os `_entity.json` diretamente;
a adaptação do pipeline Rails e do app ocorre após concluir o contrato da fonte.

Referências: [padrões](docs/knowledge-standards.md), [contrato comum](docs/common-contract.md),
[editorial](docs/editorial-contract.md), [protocolos](docs/protocols-contract.md)
e [plano](docs/plans/knowledge-reform/README.md).

Condições de prescrição, fornecimento e restrições regulatórias são registradas
nos produtos, com fonte e contexto explícitos. Consulte o
[modelo de autoria regulatória](authoring/models/product-regulatory.md).
