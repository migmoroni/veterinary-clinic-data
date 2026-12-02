# ADR 010 — Identidade Editorial E Recursos Locais

Status: adotado na fase 07.

Seções usam H2 com link CommonMark `## [Título](#sectionKey)`. O título e a
posição não identificam a seção. Um registro local verifica as regras dos perfis
e fornece títulos localizados; HTML não participa da sintaxe.

Documentos e recursos têm IDs locais próprios. Cada recurso é compartilhado ou
possui variantes explícitas por locale. Os arquivos pertencem à entidade imediata;
a ferramenta calcula inventário e não pede hashes ao autor. A publicação valida
locale, revisão, fontes e recursos usados sem fallback ou exclusão de entidades.

O contrato e seus limites estão em [editorial-contract.md](../../../editorial-contract.md).
