# Taxonomia MeSH De Condições

## Conceitos E Objetos

`knowledge.mesh-concept`, versão 1, representa um descritor oficial MeSH com
`data.code`, `version` e `sourceId` obrigatórios. `broaderIds` referencia conceitos
MeSH imediatamente mais amplos; admite múltiplos pais e não admite ciclos.
`treeNumbers` registra posições oficiais opcionais, sem controlar as referências.
Há uma entidade por código e uma única edição MeSH no catálogo composto.

Cada conceito ocupa uma pasta em `knowledge-taxonomies/biomedical/conditions/taxonomies/mesh/`
ou `knowledge-taxonomies/biomedical/substance/taxonomies/mesh/`. As pastas são
livres; nós não são duplicados por posição, nome ou domínio. O perfil compartilhado
permite referenciar D065606, pertencente a C25 e D27, da pasta canônica de substance.
Os ramos preservados neste recorte são C/F/G e os ramos D de substance.

`condition.monograph.data.meshClassifications` é opcional; quando presente,
é uma lista não vazia de `{conceptId, relation: "classifiedAs", sourceId}`.
O conceito deve resolver em knowledge.mesh-concept. A fonte da atribuição é local
ao objeto; não se repete a edição do conceito na atribuição. Um mesmo conceito
não aparece duas vezes no objeto, mesmo mudando a fonte. Vários conceitos são
permitidos. Ausência significa informação ainda não fornecida.

Classificação não afirma equivalência. `externalMatches` declara separadamente
exact, close, broader, narrower ou related. Para MeSH usa sistema
`http://id.nlm.nih.gov/mesh`, Descriptor UI e edição anual. Um código externo
não substitui o ID interno. Códigos MeSH/SNOMED da monografia não são identificadores
próprios no envelope. O verificador confirma formato e resolução local, não
certifica equivalência clínica nem consulta a NLM.

## Páginas E Idiomas

Cada conceito pode ter resumo e documentos `_content/<locale>.md` pelo envelope
editorial comum. Autoria aceita documentos/traduções incompletos. Publicação exige
nome no locale, documento reviewed, descrição com fonte associada, referências
válidas e seleção explícita de todos os conceitos/pais referenciados.

Os nomes canônicos e ScopeNotes distribuídos pela NLM são originais em inglês.
As páginas indicam a língua de origem quando incorporam esses textos; não são
apresentados como tradução oficial. Revisão da transcrição não certifica uma
tradução nem valida as monografias veterinárias ilustrativas de knowledge-test.
Aliases usam apenas termos equivalentes do conceito preferido, não nomes de
conceitos relacionados ou mais estreitos contidos no mesmo descritor.

## Recorte Fixado

Fonte: [MeSH 2026, XML de descritores](https://nlmpubs.nlm.nih.gov/projects/mesh/MESH_FILES/xmlmesh/desc2026.gz).
SHA-256: `ccd4d0d33bebfd4c836a59e7dd0c635b1d4e20c4f5a6abc55e2eb0ba4c8716dd`.

Sementes:

- Todos os descritores dos ramos C22 (Animal Diseases), C23 (Pathological
  Conditions, Signs and Symptoms), C25 (Chemically-Induced Disorders) e C26
  (Wounds and Injuries), incluindo descendentes.
- Todos os descritores com uma posição C de um ou dois níveis, preservando
  a organização geral de doenças infecciosas, genéticas, neoplásicas e por sistema.
- D011247 (Pregnancy), D011270 (Pregnancy, Animal), D007774 (Lactation),
  D004971 (Estrus), D000375 (Aging), D001007 (Anxiety), D000374 (Aggression),
  D013239 (Stereotyped Behavior), D012893 (Sleep Wake Disorders), D011555
  (Pseudopregnancy), D011818 (Rabies), D014120 (Toxocariasis), D011711 (Pyoderma)
  e D013577 (Syndrome).

O fechamento adiciona recursivamente todos os pais imediatos em C/F/G, por todas
as posições dos descritores escolhidos. Os pais D do conceito compartilhado com
substance também permanecem. Categorias de topo como C não têm Descriptor UI
próprio: são contêineres de navegação, não entidades fabricadas.
O recorte não afirma que cada conceito se aplique a todos os animais ou que cubra
integralmente toda medicina veterinária. Expansão usa a mesma edição, fontes e
relações explícitas; seleção por nome não autoriza equivalência.

## Fontes E Distribuição

[Organização oficial MeSH](https://www.nlm.nih.gov/mesh/intro_trees.html): descritores
podem ocupar várias posições, e os números de árvore podem mudar entre edições.
As relações são mais amplo/mais específico para indexação; não se convertem em
subtipos clínicos ou relações etiológicas por inferência.

Courtesy of the U.S. National Library of Medicine. Este recorte usa 2026 e não
representa necessariamente os dados mais recentes disponíveis na NLM. O catálogo
não é endossado pela NLM. A atribuição e a indicação da edição devem acompanhar
as distribuições, conforme os [termos NLM](https://www.nlm.nih.gov/databases/download/terms_and_conditions.html).

Não se usa UMLS, traduções de terceiros ou conteúdo SNOMED para montar esta base.
Os JSON e Markdown são as fontes diretas para o futuro pipeline DuckDB/SQLite;
preparar a autoria com o XML oficial não acrescenta uma etapa de conversão ao build.
