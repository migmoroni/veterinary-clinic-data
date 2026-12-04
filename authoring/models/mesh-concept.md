# Autoria De Conceitos MeSH Compartilhados

1. Consulte a distribuição oficial da edição adotada. Confira Descriptor UI,
   nome, definição, conceitos e todos os pais pertinentes ao recorte.
2. Procure o código em toda knowledge-taxonomies. Se já existir em conditions
   ou substance, reutilize seu ID e mantenha uma única entidade.
3. Crie pasta legível sob um dos dois taxonomies/mesh. A posição física é livre;
   declare as relações reais em broaderIds, incluindo pais de outros domínios.
4. Use knowledge.mesh-concept, schemaVersion 1, data.code/version/sourceId.
   TreeNumbers são posições auxiliares; não são identidade nem caminho obrigatório.
5. Acrescente nomes/traduções e aliases equivalentes. Termos de conceitos mais
   estreitos ou relacionados não são sinônimos do conceito preferido.
6. Escreva resumo opcional e página com description e references. Cite a fonte
   da descrição, identifique texto original/traduzido e registre estado editorial.
   Autoria admite páginas ausentes ou draft; publicação exige revisão no locale.
7. No objeto condição, use meshClassifications com classifiedAs e fonte local.
   Atribua equivalência externa somente por externalMatches com relação explícita.

Veja o [contrato de condições](../../docs/conditions-taxonomy.md) e as
[taxonomias de substâncias](../../docs/substance-taxonomies.md). O recorte oficial
não certifica as afirmações clínicas das monografias que o referenciam.
