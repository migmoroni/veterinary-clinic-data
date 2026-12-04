# ADR 015 — MeSH E ChEBI Como Taxonomias Descritivas

## Decisão

MeSH e ChEBI são referências independentes em substance/taxonomies. Os perfis
knowledge.mesh-concept e substance.chebi-class usam o envelope descritivo comum,
código oficial, edição, fonte e relações próprias. Objetos substance.definition
permanecem em editorial e referenciam conceitos locais em classifications.

MeSH usa abrangência; ChEBI diferencia is_a e has_role. A representação admite
múltiplos pais, preserva cada conceito uma vez e permite organizar pastas por uma
cadeia sem perder o restante do grafo. Hierarquia não cria equivalência de identidade.

## Consequências

Validação offline verifica códigos, fonte local, unicidade, edição única por
taxonomia, tipo de destino, ciclos, diretórios e seleção fechada de publicação.
Páginas precisam de nome, revisão e description no idioma publicado. Autoria
aceita conteúdo/traduções pendentes e objetos sem classificação desconhecida.

O acervo é um recorte versionado de MeSH 2026 e ChEBI 257, com ancestrais e fontes.
Identidade de substâncias é preservada. Definições amplas não recebem IDs de
objetos moleculares nem são tratadas como evidência clínica individual. ATCvet
continua código externo contextualizado, sem reprodução de taxonomia licenciada.

Os mesmos manifestos alimentam o DuckDB diretamente. Não há biblioteca nova,
serviço de ontologias em runtime, corpus intermediário, legado ou migrations.
O [contrato](../../../substance-taxonomies.md) registra os detalhes e atribuições.
