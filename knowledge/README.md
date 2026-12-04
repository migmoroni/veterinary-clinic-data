# Objetos Oficiais De Conhecimento

`knowledge/` contém os objetos oficiais em `<domínio>/editorial/`. Cada objeto
ocupa uma pasta com `_entity.json`, textos em `_content/` e mídias em `_media/`.
As pastas são livres e os IDs independem de nomes ou caminhos.

As classificações ficam em `../knowledge-taxonomies/`, com seus próprios
manifestos e páginas. Objetos `life.entry` declaram `classification: {id, profile}`
para um táxon de qualquer rank ou o nível geral `breeds`, que aponta ao táxon
científico. Variações editoriais podem declarar `parentEntryId`. Objetos de todos os
domínios referenciam suas classificações pelos campos previstos no perfil.

```text
knowledge/
├── biomedical/{life,substance,conditions}/editorial/
├── catalog/{manufacturers,products}/editorial/
├── clinical/protocol/editorial/
└── geo/places/editorial/
```

Dados desconhecidos podem ser omitidos na autoria. Valores e relações presentes
precisam ser válidos; publicação exige completude por perfil, dependências e idioma.
`clinical` fornece moldes que o app materializa no banco privado com identidade
e estrutura próprias.

```bash
mise run knowledge:check -- --root knowledge --mode authoring
```

O comando lê esta fonte e `knowledge-taxonomies/` como um catálogo único.
O editorial de `knowledge-test/` não participa desta composição.
Consulte [autoria](../knowledge-authoring.md),
[composição](../docs/source-composition.md) e [estado do plano](../docs/plans/knowledge-reform/state.md).
