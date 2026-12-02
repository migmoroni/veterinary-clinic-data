# ADR 007 — Identidade De Substância E Nomenclatura Contextualizada

Status: adotado; organização física do acervo aplicada na fase 09.

## Decisão

O domínio autoral chama-se `substance`, no singular. Seu diretório é
`knowledge/biomedical/substance/`, com entidades em `editorial/` e vocabulários
locais em `taxonomies/`. A fase 09 aplica essa organização ao acervo ativo,
preservando IDs e atualizando caminhos e referências editoriais.

substance.definition identifica a substância independentemente do uso em
produtos. Natureza chemical/biological e composição single/mixture têm campos
distintos, permitindo uma mistura biológica sem exigir identidade química falsa.

Nomes de apresentação, denominações oficiais, identificadores e classificações
ocupam campos diferentes. INN/DCI é um sistema; INNM conserva contexto próprio.
DCB mantém código textual e linguagem da autoridade. Classificações ATCvet e
ChEBI não se tornam identidade equivalente. Todo enriquecimento tem fonte.

Relações sal/base, hidrato/referência e mistura/componente são tipadas, sem
inversa autoral ou inferência de equivalência. Não há dose universal, papel ou
concentração de produto no perfil da substância. Publicação exige fonte da
definição; autoria permite informação incompleta dentro do contrato.

## Consequências

Um manifesto pode ser reutilizado por vários produtos; corrigir nome ou mover
pasta preserva o ID. Códigos e checksum são verificados offline, sem exigir
ontologia inteira nem afirmar atribuição de um identificador. Índices temporários
retêm só metadados e percorrem relações sem recursão. Não há conversão do acervo
ou adaptação do servidor antes da reforma das fases correspondentes.

Contrato e fontes primárias: [substances-contract.md](../../../substances-contract.md).
