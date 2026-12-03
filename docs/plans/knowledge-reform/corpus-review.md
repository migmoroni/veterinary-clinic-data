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
| `knowledge.vocabulary` | 12 | 12 |
| `life.breed` | 406 | 4 |
| `life.group` | 2 | 3 |
| `life.taxon` | 11 | 19 |
| `substance.definition` | 15 | 13 |

A fonte oficial contém 604 entidades em 606 arquivos. A revisão do acervo de teste
preserva os SHA-256 desses 606 arquivos. O acervo de teste reúne 155 entidades,
240 documentos localizados e quatro mídias em 401 arquivos.

## Relações Revisadas

| Parte | Organização |
| --- | --- |
| Life | Eukaryota → Animalia; cordados e nematódeos em ramos próprios |
| Cães | Canis → Canis lupus → Canis lupus familiaris; raças e grupos sob o táxon |
| Raças | Labrador Retriever, Poodle, variedade anã e Siamês em seus contextos |
| Sinônimo | Canis familiaris aponta ao nome aceito do cão, sem novo ramo raiz |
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
- [Vacinação antirrábica canina](../../../knowledge-test/clinical/protocol/canine-rabies-vaccination/_entity.json).

## Verificação E Evidências

Os testes do acervo verificam raízes taxonômicas com rank de domínio, população
distinta do alvo terapêutico e categoria dos produtos coerente com o protocolo.
Cada raiz passa pelo mesmo validador. A publicação de teste inclui todos os IDs
nos seis idiomas e exige fechamento de dependências.

O [inventário de preservação da reforma](preservation-review.json) é evidência
da aceitação original, fora das raízes autorais. Sua comparação congelada não
integra o gate corrente; a validação do estado atual é independente dessa evidência.
A evidência da revisão atual fica em `.work/evidence/knowledge-test-review/`.
Resultados: [validação da revisão](validation-test-corpus.md).
