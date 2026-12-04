# Autoria De Um Objeto De Life

Todos os objetos em `biomedical/life/editorial/` usam `life.entry`, de qualquer
grupo biológico e em qualquer posição classificatória pertinente.

1. Copie um [objeto de exemplo](../examples/life/knowledge/biomedical/life/editorial/)
   e crie seu ID estável. Preencha nomes e fatos conhecidos.
2. Declare `data.classification` com o ID e o perfil da definição em
   `knowledge-taxonomies/`. Use `life.taxon` para um táxon científico em
   qualquer rank, incluindo táxons com descendentes. Use
   `life.breed-classification` para o nível descritivo `breeds`.
3. Quando houver uma variação editorial com pai conhecido, declare
   `parentEntryId`. Ambos os objetos referenciam a mesma classificação.
   Relações desconhecidas permanecem ausentes; pastas não estabelecem pais.
4. Acrescente características e seleções de vocabulários quando aplicáveis.
   Inclua fontes, páginas em `_content/` e mídias em `_media/` pelo envelope comum.
5. Valide o editorial junto à fonte compartilhada. A publicação precisa incluir
   todas as dependências e o conteúdo exigido no idioma selecionado.

```json
{
  "id": "entry-id",
  "profile": "life.entry",
  "schemaVersion": 1,
  "localizedContent": {"name": {"pt-BR": "Nome do objeto"}},
  "data": {
    "classification": {"id": "taxon-id", "profile": "life.taxon"}
  }
}
```

A definição científica pertence ao táxon. O objeto mantém identidade, conteúdo
e características próprios; não repete rank nem ancestrais. As pastas têm
organização livre, convencionalmente seguindo a classificação.

Contrato: [life](../../docs/life-contract.md).
