# Acervo Oficial De Conhecimento

`knowledge/` é a fonte oficial de autoria. Cada entidade ocupa uma pasta com
`_entity.json`; textos por idioma ficam em `_content/` e mídias em `_media/`.
Objetos ficam em `editorial/`, classificações em `taxonomies/` de cada domínio.
As pastas são livres. Em life, usamos a hierarquia biológica como convenção;
as definições científicas ficam em `taxonomies/biological/`. Animais declaram
`taxonId`; raças declaram `classificationId` do nível geral `breeds`, que aponta
ao táxon científico. IDs não dependem de nomes ou caminhos.

```text
knowledge/
├── _standards/sections.json
├── biomedical/
│   ├── life/{editorial,taxonomies}/
│   ├── substance/{editorial,taxonomies}/
│   └── conditions/{editorial,taxonomies}/
├── catalog/
│   ├── manufacturers/{editorial,taxonomies}/
│   └── products/{editorial,taxonomies}/
├── clinical/protocol/editorial/<molde>/
└── geo/places/editorial/<lugar>/
```

Cada nível de `life/taxonomies/biological/` tem `_entity.json` e `_content/`.
As páginas oficiais ainda não escritas são rascunhos em português; resumos e
traduções podem ser acrescentados quando disponíveis. A página pertence à
classificação, com identidade própria, mesmo sem objeto editorial correspondente.

Dados científicos desconhecidos podem ficar omitidos na autoria. Valores e
relações presentes sempre precisam ser válidos. Publicação exige completude
por perfil, dependências e idioma. O acervo contém registros em elaboração;
procedência editorial não certifica revisão científica ou disponibilidade atual.

Todo `clinical` fornece moldes. O app materializa o uso no banco privado, com
identidade e estrutura próprias, editáveis conforme o fluxo do consumidor.

`knowledge-test/` é uma fonte independente de exemplos completos para testes.
Ela usa os mesmos contratos e não participa da resolução de referências daqui.
Nenhum exemplo demonstrativo precisa permanecer no acervo oficial.

A partir da raiz do repositório:

```bash
mise run knowledge:check -- --root knowledge --mode authoring
```

Consulte [autoria](../knowledge-authoring.md), [contratos e padrões](../docs/knowledge-standards.md)
e [estado do plano](../docs/plans/knowledge-reform/state.md).
