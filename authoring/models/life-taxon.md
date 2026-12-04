# Autoria De Um Táxon Descritivo

Cada nível de `biomedical/life/taxonomies/biological/` tem `_entity.json` e
`_content/<locale>.md`. A raiz `biological/` é um contêiner. Organize os níveis
pela hierarquia para facilitar a navegação, mantendo as relações explícitas.

1. Use um dos [táxons de exemplo](../examples/life/knowledge-taxonomies/biomedical/life/taxonomies/biological/example/).
   Copie o `_entity.json` e o `_content/` do táxon escolhido para a pasta do novo
   nível. Ao iniciar outra raiz, copie também o [registro de seções](../sections.json).
2. Crie um ID estável; mantenha `profile: life.taxon` e `schemaVersion: 1`.
3. Preencha nomes, aliases e `localizedContent.summary` nos idiomas conhecidos.
   O resumo é uma descrição curta para listagens, independente do texto completo.
4. Preencha os fatos Darwin Core conhecidos. Declare o pai em `parentNameUsageID`;
   para sinônimo, use `acceptedNameUsageID` e `taxonomicStatus: synonym`.
5. Escreva a página em `_content/<locale>.md`, com `description` e, ao citar
   fontes, `references`. Subtítulos H3–H6 detalham cada seção.
6. Declare o documento em `editorial.documents`, com ID local, caminho e estado.
   Use `draft` enquanto estiver em elaboração. Resumo e texto não se completam
   automaticamente; fatos desconhecidos e traduções podem continuar ausentes.
7. Fontes e mídias são declaradas no próprio táxon pelo envelope comum. Recursos
   do pai não pertencem ao filho. Valide a raiz antes de publicar a seleção.

Objetos `life.entry` em `editorial/` referenciam esse ID em
`data.classification: {id, profile: "life.taxon"}`, em qualquer rank científico.
Para raças, defina o [nível terminal breeds](life-breed-classification.md);
os objetos o referenciam com perfil `life.breed-classification`. Um gênero ou família pode ter
página própria sem criar objeto editorial correspondente.
Filhos e objetos relacionados podem ser encontrados pelas referências; não
mantenha listas inversas no manifesto. IDs permanecem quando a pasta é movida.

Publicação exige nome, definição científica e documento revisado no idioma
selecionado, com a descrição preenchida e dependências incluídas. O resumo é
opcional e não substitui a página. Não se publica automaticamente um idioma
disponível no lugar do solicitado.

Contrato: [taxonomias descritivas](../../docs/descriptive-taxonomies.md),
[life](../../docs/life-contract.md) e [editorial](../../docs/editorial-contract.md).
