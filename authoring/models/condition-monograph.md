# Roteiro De Monografia Veterinária

O documento `_content/<locale>.md` pertence à entidade. As seções usam
`## [Título traduzido](#sectionKey)` conforme o [contrato editorial](../../docs/editorial-contract.md).
O registro `knowledge-taxonomies/_standards/sections.json` fica na raiz da fonte.
Este roteiro explica a redação; o exemplo publicável é sintético.

## Descrição — `description`, obrigatória

Definir a condição e seus limites, distinguindo agente etiológico e doença.
Associar a fonte da seção em `sectionSources` ou por citação `source:<id>`.
Registrar incerteza; não inventar informação para preencher uma seção.

## Sinais — `clinicalSigns`, quando aplicável

Descrever sinais e variações com evidência e contexto. Achados gerais não são
um diagnóstico de um animal individual.

## Diagnóstico — `diagnosis`, quando aplicável

Descrever avaliação e diferenciais sem registrar resultados de pacientes.

## Manejo — `management`, quando aplicável

Apresentar medidas e limites com fontes. Prescrição individual e protocolo dosado
têm contratos próprios; não introduzir dose universal na monografia.

## Prevenção — `prevention`, quando aplicável

Distinguir recomendação e obrigação regulatória com jurisdição/data.

## Referências — `references`, obrigatória

Listar as fontes utilizadas como `[Rótulo legível](source:<id>)`. A bibliografia
completa fica em `sources` da entidade. Fonte geral não é prova de cada alegação.
A publicação exige revisão explícita, locale completo e recursos válidos.
