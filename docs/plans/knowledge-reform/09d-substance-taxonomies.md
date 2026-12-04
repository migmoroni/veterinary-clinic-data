# 09d — Taxonomias Descritivas De Substâncias

## Invariantes E Fronteiras

`substance.definition` representa um objeto em `editorial/`. MeSH e ChEBI têm
conceitos próprios em `taxonomies/mesh/` e `taxonomies/chebi/`, cada um com
manifesto, resumo opcional e documentos do envelope. IDs oficiais, edição e fonte
são explícitos. Pastas organizam a autoria; relações declaradas determinam o grafo.

MeSH usa relações de abrangência (`broaderIds`); ChEBI distingue classes químicas,
papéis, `parentIds` (is_a) e `roleIds` (has_role). Substâncias apontam a conceitos
por `classifications`: classifiedAs para MeSH, isA/hasRole para ChEBI. Classificação
ATCvet externa permanece contextualizada por edição e fonte, sem taxonomia local.

Contratos → validadores → gates. O servidor e o app recebem o contrato na fase 10.
Sem dependência nova, rede na validação, duplicação de substâncias, inferência
clínica, fallback, migrations ou corpus intermediário para o DuckDB.

## Ciclo De Execução

1. Especificação: contrato de conceitos, vínculos, fontes, edições e publicação.
2. Schema: registrar os dois perfis e as referências locais de substâncias.
   Gate: `mise run schemas:check`.
3. Testes: múltiplos pais, ciclos, namespaces, identidade, fontes, idiomas,
   autoria incompleta, páginas e fechamento da seleção de publicação.
4. Implementação: índice compacto, integridade e revisão dos dois acervos,
   exemplos, modelos, documentação e consumidores atuais do contrato.
5. Gate: `mise run check:substance-taxonomies`, `mise run check:substances`,
   `mise run check`, `mise run check:corpus`, `mise run check:publication` e
   skill validate-workspace. Registrar resultados e atualizar state.md.

## Cobertura E Autoria

O acervo adota um recorte explícito das referências oficiais, com os ancestrais
necessários e sem alegar reprodução integral das ontologias. Conceitos e ligações
são conferidos nas fontes; correspondência aproximada não se torna equivalência.
O oficial admite páginas/traduções pendentes; knowledge-test exercita documentos
publicáveis e relações completas com finalidade de teste. Mapeamento e cobertura
ficam documentados no contrato de taxonomias de substâncias.

## Estado

Concluída. Contratos, 28 testes específicos, 477 testes dos dados e as 14
verificações de validate-workspace passaram. Evidência:
[validação 09d](validation-09d.md).
