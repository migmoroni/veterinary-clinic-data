# Taxonomias Descritivas De Substâncias

`biomedical/substance/taxonomies/mesh/` e `chebi/` contêm conceitos
classificatórios. Cada conceito tem identidade, relações, resumo opcional e
páginas próprias. Objetos `substance.definition` ficam em `editorial/` e apontam
a esses conceitos. A organização física segue uma cadeia de pais por convenção;
todos os vínculos estão explícitos nos manifestos, inclusive os pais adicionais.

## Padrões Adotados

**MeSH, National Library of Medicine:** vocabulário biomédico hierárquico para
indexação e navegação. Usamos descritores, identificados por códigos `D…`, com
relações de abrangência. Os números de árvore são posições na edição, não IDs.
Um descritor pode ocupar várias posições. O vínculo `classifiedAs` associa um
objeto a um grupo MeSH; não afirma identidade, indicação para paciente ou
equivalência terapêutica. Os arquivos de ações farmacológicas incluem alguns
ancestrais úteis para recuperação de informação.

Referências: [árvores](https://www.nlm.nih.gov/mesh/intro_trees.html),
[ações e substâncias](https://www.nlm.nih.gov/mesh/pa_abt.html),
[distribuições](https://www.nlm.nih.gov/databases/download/mesh.html).

**ChEBI, EMBL-EBI:** ontologia química, com cobertura concentrada em pequenas
moléculas. Separamos classes químicas (`chemicalClass`) de papéis (`role`).
`isA` expressa pertencimento a classe química; `hasRole` expressa função. A
hierarquia de cada ramo usa `is_a`, inclusive entre papéis. Não se deduz a
estrutura de um sal/hidrato a partir da base, nem se copiam automaticamente
suas funções. Nem todo material biológico tem correspondência ChEBI.

Referências: [escopo](https://www.ebi.ac.uk/chebi/about),
[semântica](https://www.ebi.ac.uk/training/online/courses/chebi-quick-tour/the-chebi-ontology/),
[edição](https://www.ebi.ac.uk/ols4/ontologies/chebi).

## Perfis E Relações

Ambos os perfis usam `schemaVersion: 1` e o envelope comum. Em `data`, `code`,
`version` e `sourceId` são obrigatórios; a fonte resolve no próprio manifesto.
O código identifica o conceito oficial, enquanto `id` é a referência global
do catálogo. MeSH compartilha seu perfil e identidade com conditions: um código
aparece uma vez, mesmo quando suas relações atravessam os dois domínios. Há uma entidade por código dentro de cada taxonomia e uma única
edição de cada referência por acervo. A edição não faz parte do ID interno.

| Perfil | Campo | Semântica |
| --- | --- | --- |
| `knowledge.mesh-concept` | `code` | Descriptor UI MeSH: D seguido de seis ou nove dígitos |
| | `version` | Edição anual |
| | `broaderIds` | Conceitos locais MeSH imediatamente mais amplos; admite múltiplos pais |
| | `treeNumbers` | Posições oficiais opcionais; o recorte de substance usa D, e conceitos compartilhados também preservam posições de conditions |
| `substance.chebi-class` | `code` | CHEBI: seguido de inteiro positivo |
| | `version` | Número positivo da edição da ontologia, como texto |
| | `kind` | `chemicalClass` ou `role`, obrigatório |
| | `parentIds` | Pais locais ChEBI por `is_a`, todos do mesmo kind |
| | `roleIds` | Papéis ChEBI de uma classe química, por `has_role` |

Listas opcionais são omitidas quando não há vínculos declarados. Quando presentes,
não são vazias e não repetem IDs. Pais/papéis resolvem no mesmo perfil, sem ciclos.
Os contêineres `mesh/` e `chebi/` não são conceitos. Cada conceito ocupa uma pasta
própria abaixo do contêiner correspondente. Mudar o nome ou o local dessa pasta
dentro da taxonomia não altera nenhuma relação.

Uma classe ampla não identifica uma substância específica. O validador recusa um
objeto que reivindique como identidade ChEBI um código ocupado por uma classe
local. Correspondências aproximadas continuam explícitas em `externalMatches`.

## Vínculos Dos Objetos

`substance.definition.data.classifications` admite referências locais:

```json
{
  "conceptId": "mesh-d000871",
  "relation": "classifiedAs",
  "sourceId": "mesh-classification"
}
```

```json
{
  "conceptId": "chebi-35443",
  "relation": "hasRole",
  "sourceId": "chebi-classification"
}
```

`classifiedAs` resolve em `knowledge.mesh-concept`, inclusive em outro domínio; `isA` em uma classe química
ChEBI; `hasRole` em um papel ChEBI. A fonte da atribuição pertence ao objeto e é
distinta da fonte que define o conceito. Não é necessário repetir o código e a
edição em cada objeto: eles pertencem ao conceito referenciado.

Uma substância pode ter várias classificações em cada referência. Nenhuma delas
é obrigatória quando desconhecida. A ausência de um vínculo não afirma ausência
de efeito ou de estrutura. Quando presente, o vínculo deve resolver e ter fonte.
Não se mantêm listas inversas de substâncias nos conceitos nem relações
automáticas de equivalência entre MeSH e ChEBI.

O contrato de substâncias também admite códigos externos ATCvet, contextualizados
por edição e fonte. Eles não criam uma terceira taxonomia descritiva local nem
fazem parte da distribuição de dados MeSH/ChEBI.

## Documentos, Idiomas E Publicação

As páginas usam `editorial.documents` e `_content/<locale>.md`, mesmo que a
entidade esteja fisicamente em `taxonomies/`. `localizedContent.summary` é
opcional. O modelo é o mesmo descrito em [taxonomias descritivas](descriptive-taxonomies.md),
com relações próprias destas referências, sem campos Darwin Core.

Autoria permite resumos, páginas e traduções pendentes. Publicar um conceito
exige nome no locale solicitado e documento `reviewed`, com `description`
preenchida. O registro de seções não pode remover esse mínimo. Fontes citadas
resolvem localmente e aparecem em `references`. Recursos seguem o contrato
editorial comum. A seleção publicada inclui todos os conceitos referenciados,
seus pais e papéis; não exige os descendentes ou todos os objetos classificados.

`knowledge-taxonomies/` mantém os conceitos e suas páginas nos seis locales,
compartilhados pelos dois editoriais. Os nomes canônicos em inglês e definições
originais podem aparecer em páginas de outros locales; isso não representa
tradução oficial de MeSH/ChEBI. Estado editorial, origem e atribuição permanecem
explícitos. Consulte o [contrato de composição](source-composition.md).

## Recorte E Proveniência

MeSH usa a edição 2026, a subárvore `D27.505` (Pharmacologic Actions), o descritor
de vacinas inativadas e seus ancestrais na categoria D. O recorte mantém todos
os pais dos descritores selecionados nessa categoria. Conceitos farmacológicos,
químicos e biológicos continuam identificados conforme a fonte.

ChEBI usa a edição 257. O recorte inclui classes e papéis das substâncias presentes,
famílias químicas pertinentes e seus ancestrais/papéis. Os vínculos locais
representam `is_a` e `has_role`; a ontologia possui outras relações químicas que
não fazem parte deste perfil. Objetos moleculares individuais não são copiados
para taxonomies. Dados consultados em EMBL-EBI/OLS são material de autoria;
validação e publicação funcionam offline.

O recorte contém **589 conceitos MeSH e 223 ChEBI**. Há 149 conceitos MeSH e
78 ChEBI com múltiplos pais. A organização física chega a 12 níveis.

O recorte não declara cobertura integral de todas as substâncias ou de todos os
materiais celulares. A expansão acrescenta conceitos oficiais e os ancestrais
necessários, registra a mesma edição e explicita fontes. Buscar por nome fornece
candidatos; não estabelece equivalência automática. O significado e o código
precisam ser conferidos antes de criar vínculos.

Arquivos de referência MeSH:
[descritores 2026](https://nlmpubs.nlm.nih.gov/projects/mesh/MESH_FILES/xmlmesh/desc2026.gz),
[ações 2026](https://nlmpubs.nlm.nih.gov/projects/mesh/MESH_FILES/xmlmesh/pa2026.xml).
A edição e as fontes adotadas estão também em
[`standards.lock.json`](../src/vet_knowledge/contracts/knowledge/standards.lock.json).

## Direitos E Operação

MeSH: **Courtesy of the U.S. National Library of Medicine**. A edição 2026 é um
recorte versionado e não representa necessariamente os dados mais recentes da
NLM. O catálogo não é endossado pela NLM. A atribuição e a indicação de edição
devem acompanhar a redistribuição, conforme os
[termos NLM](https://www.nlm.nih.gov/databases/download/terms_and_conditions.html).

ChEBI: dados atribuídos a EMBL-EBI, sob CC BY 4.0 conforme sua
[página institucional](https://www.ebi.ac.uk/chebi/about). A seleção, organização
de arquivos e textos editoriais do catálogo são próprios e devem ser identificados
como adaptações. As condições de uso precisam acompanhar os pacotes.

O conceito D065606 inclui seus pais em D27 e C25 e é reutilizado por conditions.
A [taxonomia de condições](conditions-taxonomy.md) documenta o recorte C/F/G.

Os manifestos e Markdown são a fonte direta. Não se instala um motor de ontologias
no app, não se exige serviço externo durante validação e não se cria representação
intermediária antes do DuckDB. A leitura do servidor e a exportação SQLite serão
comprovadas na fase 10 do plano de reforma.

Gate específico: `mise run check:substance-taxonomies`. Exemplos completos em
[`authoring/examples/substances/`](../authoring/examples/substances/README.md).

Verificação da distribuição MeSH 2026 (SHA-256):

```text
ccd4d0d33bebfd4c836a59e7dd0c635b1d4e20c4f5a6abc55e2eb0ba4c8716dd  desc2026.gz
000e1b6ee151101f68e1f6ce1835486cc278f2bf6268579fa6ab57c3a16e3d9f  pa2026.xml
```
