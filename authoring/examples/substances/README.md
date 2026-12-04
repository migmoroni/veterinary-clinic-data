# Modelos De Substâncias

`minimal/knowledge/` contém um rascunho válido, sem exigir códigos externos.
Para publicar, preencha o nome no idioma e definitionSourceId com uma fonte local.

`enriched/knowledge/` demonstra nomes contextualizados, CAS/ChEBI, classificação,
sal, hidrato, material biológico e mistura, além de conceitos MeSH/ChEBI com páginas. Tudo é sintético, inclusive nomes,
códigos e associações; não constitui informação científica ou clínica.

Copie apenas o manifesto apropriado, defina um ID novo e estável, remova os
enriquecimentos que não conhece e preencha as referências e fontes verdadeiras.
Não repita a definição da substância em cada produto. Quantidade, concentração
e papel pertencem ao componente do produto.

Contrato e matriz: [substances-contract.md](../../../docs/substances-contract.md).

Os exemplos de conceitos testam estrutura, não atribuição científica. Para autoria
real, use o código, a edição e as relações conferidos na fonte. Consulte o
[modelo de classificação](../../models/substance-classification.md) e o
[contrato de taxonomias](../../../docs/substance-taxonomies.md).

Cada exemplo completo usa um par de pastas irmãs: `knowledge/` para objetos
e `knowledge-taxonomies/` para classificações e registro de seções. Valide
com `--root <exemplo>/knowledge`; mantenha o par ao copiar um exemplo.
