# Modelos De Organizações E Produtos

`minimal/knowledge` demonstra rascunhos sem campos inventados. O produto comum
não exige campos medicinais. `enriched/knowledge` reúne organizações reutilizadas,
produto comum sem GTIN, medicamento combinado, outra concentração e embalagens
diferentes. São dados fictícios; os números GS1 demonstram sintaxe/checksum e
não atribuição real aos produtos do exemplo.

Validar com `mise run knowledge:check -- --root authoring/examples/catalog/enriched/knowledge --mode authoring`.
Consulte [o contrato](../../../docs/catalog-contract.md). Condições referenciadas
exigem documento revisado no idioma solicitado para publicação.

Cada exemplo completo usa um par de pastas irmãs: `knowledge/` para objetos
e `knowledge-taxonomies/` para classificações e registro de seções. Valide
com `--root <exemplo>/knowledge`; mantenha o par ao copiar um exemplo.
