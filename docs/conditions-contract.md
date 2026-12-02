# Contrato De Condições Veterinárias

## Identidade E Autoria

`condition.monograph` versão 1 representa uma condição reutilizável em pasta
própria sob `biomedical/conditions/editorial/`. O ID independe de nome, idioma,
classificação e caminho. O envelope comum fornece nomes, aliases, resumo e fontes.
`data: {}` é autoria em elaboração; não exige um código externo para começar.
Não há paciente, encontro, início de doença, status de diagnóstico individual,
prescrição ou dose neste perfil. Agente e doença são entidades diferentes.

O perfil é próprio: [FHIR R5 Condition](https://hl7.org/fhir/R5/condition.html)
representa uma ocorrência contextualizada no paciente, não esta monografia.
As relações do perfil são fatos afirmados com fonte; o restante da exposição
clínica permanece texto. Não se cria uma relação para cada frase de uma seção.

## Campos E Relações

| Campo em data | Destino/escopo | Cardinalidade e significado |
| --- | --- | --- |
| `definitionSourceId` | Fonte local | 0..1 na autoria; exigida para publicação |
| `categories` | Vocabulário `condition-types` | 0..1 seleção; exatamente um conceito quando declarada; natureza da condição |
| `classifications` | Seleções de `condition-classifications` | 0..N afirmações com fonte e contexto explícitos |
| `relevantTaxa/*/taxonId` | `life.taxon` aceito | 0..N táxons aos quais a monografia é relevante; cada afirmação tem `sourceId` |
| `etiologicAgents/*/taxonId` | `life.taxon` aceito | 0..N agentes biológicos causais; cada afirmação tem `sourceId` |
| `causativeSubstances/*/substanceId` | `substance.definition` | 0..N substâncias causais; cada afirmação tem `sourceId`; não é tratamento |
| `classifications/*/context/placeIds` | `geo.place` | 1..N apenas no contexto jurisdiction |
| `externalMatches/*/identifier/sourceId` | Fonte local | Exigida em cada correspondência externa |

Todas as referências presentes resolvem na autoria. Publicação exige dependências
na seleção explícita; não inclui alvos automaticamente. Dentro de cada lista
clínica, o mesmo alvo não se repete com fontes diferentes: a fonte pode descrever
a evidência reunida. Um táxon pode ser relevante e agente em papéis diferentes.
Não há relações inversas autorais nem inferência de todos os descendentes do táxon.
Raça, grupo veterinário e conceito de vocabulário não são agentes etiológicos.
A validação exige táxon aceito, sem substituir automaticamente um sinônimo.

Categorias usam o vocabulário compartilhado, seu escopo e sua cardinalidade.
A fonte da definição sustenta a natureza editorial da condição; enriquecimentos
específicos têm fonte própria. Classificações têm `selection`, `sourceId` e
`context`. O contexto é `{ "scope": "general" }` para uma afirmação geral
sustentada pela fonte, ou `scope: "jurisdiction"` com `placeIds` não vazio e
`asOf` como data completa de referência. Notificação legal deve usar jurisdição;
a obrigação não é inferida do idioma nem da pasta. O verificador comprova a
estrutura e resolução escolhidas; revisão editorial confirma se o contexto e a
classificação são adequados. Não determina legislação vigente.

## Correspondências E Códigos Opcionais

`externalMatches` exige `relation` e `identifier`. A relação é `exact`, `close`,
`broader`, `narrower` ou `related`. Em `broader`, o alvo externo é mais amplo
que esta condição; em `narrower`, é mais específico. Não inferir equivalência
por nome ou transformar correspondência em identidade interna. A distinção segue
as [relações de mapeamento SKOS](https://www.w3.org/TR/skos-reference/#mapping).
Um mesmo sistema/código/edição não aparece duas vezes na mesma monografia,
mesmo que as relações ou fontes mudem.

O identificador exige `system` como URI, `value`, `version` e `sourceId`.
`identifiers` do envelope aceita identificações próprias com fonte, mas códigos
SNOMED ficam exclusivamente nas correspondências, para explicitar a relação.
Nenhuma correspondência é obrigatória para autoria ou publicação.

Para SNOMED/VetSCT, `system` é `http://snomed.info/sct`, o código é texto com
6–18 dígitos sem zero inicial e `version` é uma URI de edição datada:
`http://snomed.info/sct/<moduleId>/version/<YYYYMMDD>`. A data precisa existir.
Essa forma segue o [padrão URI de SNOMED](https://docs.snomed.org/snomed-ct-specifications/snomed-ct-uri-standard/3-snomed-ct-uris-in-use).
A fonte local da correspondência deve informar URL de origem e licença com
nome e URL das condições de uso. A validação não consulta terminologia, confirma
atribuição/atividade do conceito nem verifica checksum SCTID; formato e contexto
não certificam equivalência clínica ou permissão de redistribuição.

[VetSCT](https://vtsl.vetmed.vt.edu/extension/) estende SNOMED com conteúdo
veterinário. Seu uso acompanha as condições SNOMED e a edição escolhida; não
tratar consulta pública como autorização de distribuição. Fixtures usam códigos
de um sistema fictício, sem importar uma terminologia. Testes de sintaxe SNOMED
não afirmam que números sintéticos estejam atribuídos.

## Monografia E Publicação

O modelo editorial contempla descrição, sinais, diagnóstico, manejo, prevenção
e referências. Descrição e referências são o mínimo obrigatório por idioma;
as demais seções são opcionais conforme a condição e devem ser sustentadas
por fontes quando presentes. Ausência não equivale a uma orientação clínica
negativa. Tratamento não ganha dose universal na monografia.

A sintaxe de identificação das seções, citações, documentos, mídia e sua validação
CommonMark pertence à [fase 07](plans/knowledge-reform/07-editorial-and-media.md).
O [roteiro de redação](../authoring/models/condition-monograph.md) é um guia,
não uma representação intermediária nem um documento publicável.
Não se adiciona ao manifesto uma lista manual duplicando seções Markdown.

Até existir o verificador editorial da fase 07, autoria estrutural de condições
é verificável, mas sua publicação recebe `condition.publication_editorial`.
Um resumo, código ou fonte da definição não substitui o documento. Esta fase
recusa publicação sem comprovação editorial; não simula leitura Markdown nem
aprova uma monografia só porque seus metadados estão completos. A verificação
de fonte da definição é independente. A fase 07 substitui essa barreira pela
validação efetiva dos documentos no locale escolhido.

Publicação estrutural não é revisão clínica. As ferramentas não confirmam
etiologia, eficácia, aplicabilidade taxonômica ou atualização de normas.
