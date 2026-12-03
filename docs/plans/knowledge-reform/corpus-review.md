# Revisão Do Acervo — Fase 09

## Contrato E Organização

O acervo oficial admite fatos desconhecidos ausentes na autoria. `knowledge-test/`
é independente e usa os mesmos schemas, com entidades e relações representativas
de um catálogo veterinário. Nomes concretos não certificam exatidão factual.
A [ADR 013](adr/013-authoring-and-test-corpus.md) define essa separação.
A [política de organização](../../knowledge-test-organization.md) estabelece os
critérios do acervo de teste.

## Acervos No Contrato Atual

| Perfil | Oficial | Teste |
| --- | ---: | ---: |
| `catalog.organization` | 11 | 11 |
| `catalog.product` | 61 | 4 |
| `clinical.protocol` | 3 | 2 |
| `condition.monograph` | 0 | 3 |
| `geo.place` | 83 | 84 |
| `knowledge.vocabulary` | 14 | 14 |
| `life.animal` | 2 | 4 |
| `life.breed` | 406 | 5 |
| `life.breed-classification` | 2 | 2 |
| `life.taxon` | 11 | 18 |
| `substance.definition` | 15 | 13 |

A fonte oficial contém 608 entidades e 13 documentos em rascunho, em 623 arquivos.
O acervo de teste reúne 160 entidades, 372 documentos localizados e quatro mídias
em 538 arquivos. Os 18 táxons científicos e os dois níveis `breeds` de teste têm
resumo e página nos seis idiomas.

As definições biológicas somam 11 na fonte oficial e 18 na fonte de teste. As 406 raças oficiais e as quatro raças/variedades já
representadas no teste mantêm seus arquivos. O teste inclui também o Pug.
As localidades e os protocolos mantêm seus conteúdos em pastas editoriais.

## Relações Revisadas

| Parte | Organização |
| --- | --- |
| Life | Táxons científicos e nível terminal breeds em taxonomies; animais por taxonId e raças por classificationId em editorial |
| Cães | Classificação biológica por ID; conformação craniana e condição racial em eixos próprios |
| Raças | Labrador Retriever, Poodle, variedade anã, Siamês e Pug, com vínculos explícitos |
| Nomes alternativos | Canis familiaris está nos aliases de Canis lupus familiaris |
| Substâncias | Identidades de bases, sais, hidrato, antígeno e cal sodada; relações químicas explícitas |
| Condições | Toxocaríase, raiva e piodermite; hospedeiros separados de agentes etiológicos |
| Produtos | Drontal Plus, Drontal Puppy, Defensor e Synulox 50 mg; cada um é um produto individual |
| Formulação | Componentes são substâncias; combinações de princípios ativos não agregam produtos comerciais |
| Apresentações | Caixas e frascos no próprio produto; formulação distinta exige outra identidade |
| Fabricantes | Onze organizações com nomes próprios e relações declaradas nos produtos |
| Clinical | Moldes caninos de vermifugação e vacinação antirrábica; finalidade e produtos correspondem |
| Mídias | Quatro arquivos de controle vinculados à organização Zoetis, com metadados próprios |

## Exemplos Para Revisão

- [Drontal Plus](../../../knowledge-test/catalog/products/editorial/medications/antiparasitics/drontal-plus/_entity.json).
- [Drontal Puppy](../../../knowledge-test/catalog/products/editorial/medications/antiparasitics/drontal-puppy/_entity.json).
- [Defensor](../../../knowledge-test/catalog/products/editorial/medications/vaccines/defensor/_entity.json).
- [Synulox 50 mg](../../../knowledge-test/catalog/products/editorial/medications/antibiotics/synulox-50-mg/_entity.json).
- [Toxocaríase](../../../knowledge-test/biomedical/conditions/editorial/toxocariasis/_entity.json).
- [Vacinação antirrábica canina](../../../knowledge-test/clinical/protocol/editorial/canine-rabies-vaccination/_entity.json).

## Verificação E Evidências

Os testes do acervo verificam raízes taxonômicas com rank de domínio, população
distinta do alvo terapêutico e categoria dos produtos coerente com o protocolo.
Cada raiz passa pelo mesmo validador. A publicação de teste inclui todos os IDs
nos seis idiomas e exige fechamento de dependências.

O [inventário de preservação da reforma](preservation-review.json) é evidência
da aceitação original, fora das raízes autorais. Sua comparação congelada não
integra o gate corrente; a validação do estado atual é independente dessa evidência.
A revisão de objetos e taxonomias mantém evidências em
`.work/evidence/editorial-taxonomies/`. Seu contrato está na
[fase 09b](09b-editorial-and-taxonomies.md); os resultados estão na
[validação 09b](validation-09b.md). O conteúdo próprio dos táxons está
formalizado na [fase 09c](09c-descriptive-taxonomy.md), com
[gates registrados](validation-09c.md).
