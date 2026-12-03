# Revisão Do Acervo — Fase 09

## Decisões Aplicadas

O autor determina que fatos desconhecidos possam ficar incompletos na autoria.
`knowledge/` é o acervo oficial; `knowledge-test/` contém dados completos para
experimentação, sem certificação factual mesmo quando utiliza nomes reais.
Ambos usam o mesmo contrato e são validados isoladamente. A [ADR 013](adr/013-authoring-and-test-corpus.md)
registra as regras; nenhum dos acervos complementa o outro por fallback.

O inventário anterior à reforma está em `.work/evidence/phase09/`, com referência
Git `8e1e79dbfac7a2e30c6f01c35c98a304dbcc3bf9`. Registra 720 arquivos, 609
entidades, 994 termos e 102 documentos localizados. Essa é evidência da tarefa,
fora das raízes de autoria e sem participação no build DuckDB.

## Acervos No Contrato Atual

| Perfil | Oficial | Teste |
| --- | --- | --- |
| `catalog.organization` | 11 | 17 |
| `catalog.product` | 61 | 4 |
| `clinical.protocol` | 3 | 2 |
| `condition.monograph` | 0 | 2 |
| `geo.place` | 83 | 84 |
| `knowledge.vocabulary` | 12 | 12 |
| `life.breed` | 406 | 2 |
| `life.group` | 2 | 3 |
| `life.taxon` | 11 | 16 |
| `substance.definition` | 15 | 9 |

Os cinco registros explicitamente fictícios estão somente em `knowledge-test/`.
Os textos demonstrativos de organizações reais e do grupo canino também ficam
na base de teste, preservando os parágrafos nos 102 documentos. As entidades reais
continuam no acervo oficial com seus IDs, nomes, vínculos e fatos conhecidos.

## Correspondências Revisadas

| Informação | Representação atual e regra |
| --- | --- |
| Nome de nó biológico | `localizedContent.name` do manifesto; aliases pertencem ao mesmo nó |
| Hierarquia de life | Pais e contextos por ID; pastas mantêm a hierarquia. A árvore genérica redundante não integra a autoria |
| Ciência desconhecida | Nome científico, rank, status e fonte podem faltar no oficial; publicação exige completude |
| Raça e SRD | `life.breed` e `life.group`; o grupo não afirma rank científico |
| Origem variável | `features.origin.status: variable`, sem uma localidade artificial |
| Substância | Identidade preservada em `biomedical/substance/`; natureza omitida quando desconhecida |
| Composição do produto | Componentes com substância e papel; força/unidade não são inferidas |
| Cobertura de mercado | `marketAreas`, separada de disponibilidade e autorização. As regiões dos produtos são códigos de mercado no contrato do consumidor |
| Porte, estágio e espectro | Campos tipados próprios, com escopo e fonte quando o perfil os exige |
| Via e forma | `administration-routes` e `pharmaceutical-forms`; IDs de opções preservados |
| Rótulo de campo ou estado não aplicável | `authoring/field-labels.json`; não é opção selecionável do catálogo |
| Classificação e agrupador | Conceitos e grupos têm papéis distintos; hierarquia e nomes são preservados |
| Protocolos | `clinical/protocol/`, sequência ordenada e `intervalToNext`; IDs de etapas estáveis |
| Texto | Documento por locale, seções com chave estável, fontes e estado editorial |
| Mídia de teste | PNG, WAV, MP4 e PDF locais utilizáveis, com direitos, autoria e seis textos localizados |

Não se inventam ciência, quantidades ou finalidades de alvos para publicar o
oficial. Seus três protocolos conservam seis esperas de 21 dias e três períodos
finais de um ano. O encerramento permanece em elaboração, sem repetição inferida.
A base de teste demonstra parada e retorno explícitos em moldes completos.

## Exemplos Demonstrativos

| Registro | ID | Manifesto no acervo de teste |
| --- | --- | --- |
| Substância A | `b173a72a-5666-4df0-8ef9-3ed4fc5cae0f` | [Substância A](../../../knowledge-test/biomedical/substance/editorial/principio-ativo-ficticio-a/_entity.json) |
| Substância B | `a8f032f0-a093-4680-9a69-16b7a32ee8f8` | [Substância B](../../../knowledge-test/biomedical/substance/editorial/principio-ativo-ficticio-b/_entity.json) |
| Condição | `bd38c772-1063-4c45-bf34-7c2a35dac1b6` | [Condição](../../../knowledge-test/biomedical/conditions/editorial/condicao-ficticia/_entity.json) |
| Organização | `dd7c932c-9c9a-4ee0-82eb-5e1f516ac9e1` | [Organização](../../../knowledge-test/catalog/manufacturers/editorial/fabricante-ficticio/_entity.json) |
| Produto | `62305289-42b7-44c6-bca4-eb731d69eb7b` | [Produto](../../../knowledge-test/catalog/products/editorial/medications/vaccines/produto-ficticio-bulario/_entity.json) |

Valores sintéticos cumprem as mesmas constraints. Os CAS dos exemplos são
`1234-56-6` e `7654-32-2`, com checksum válido; isso não afirma atribuição pela CAS.
A unidade comercial demonstrativa tem GTIN com checksum válido, sem certificação
comercial. Os valores de teste, fontes e revisões não são referências clínicas.
Classificações editoriais demonstrativas da substância permanecem no texto;
a identidade da substância não se confunde com regras regulatórias de produto.

## Evidência De Preservação E Gates

[preservation-review.json](preservation-review.json) registra IDs, perfis, nomes,
aliases, relações e fatos canônicos revisados, além dos parágrafos demonstrativos.
`check:corpus` compara a reforma com essa evidência. Não há leitor de formato
substituído, tabela de aliases ou conversor no pipeline.

Essa evidência pertence à reforma. A edição cotidiana valida a raiz por
`knowledge:check`; não exige atualizar um inventário global nem reproduzir o
snapshot de aceitação para acrescentar fatos conhecidos. Os testes do auditor
usam evidência sintética para preservar essa independência.

`check:publication` exercita seleções explícitas por idioma: compartilhados do
oficial e o acervo completo de teste. Também registra todas as pendências da
seleção integral do oficial; não omite registros incompletos para aprová-la.
A prontidão de uma seleção não certifica a exatidão factual de seus dados.

Resultados dos gates: [validação 09](validation-09.md).
