# Estado Da Reforma De Knowledge

## Situação

**Plano concluído: fases 01–10 e revisões 09b–09g aprovadas.**

A base `knowledge-taxonomies/` contém 3.010 classificações compartilhadas e
17.994 documentos. `knowledge/` contém 588 objetos oficiais; `knowledge-test/`
contém 138 objetos, 282 documentos e quatro mídias. Cada composição combina a
base compartilhada com um editorial: 3.598 entidades oficiais ou 3.148 de teste.

Conditions usa 2.149 descritores MeSH 2026, dos quais um já pertence ao recorte
de substance. O perfil `knowledge.mesh-concept` é compartilhado entre domínios,
com 2.737 descritores únicos no total. `meshClassifications` permite múltiplos
vínculos com fonte; `externalMatches` distingue correspondência de classificação.
Os nomes e definições oficiais em inglês têm sua origem explicitada nas páginas.

Objetos ficam em editorial e classificações em taxonomies, com organização física
livre e relações explícitas. Life usa biological, com life.taxon e o nível terminal
life.breed-classification. Todos os objetos de life usam life.entry, com classification
tipada para qualquer rank científico ou breeds; variações editoriais podem
declarar parentEntryId de objeto da mesma classificação.

Substance usa taxonomias descritivas MeSH 2026 (589 conceitos) e ChEBI 257 (223),
com páginas próprias, múltiplos pais, fontes e edições. Os objetos referenciam
conceitos em classifications: MeSH usa classifiedAs; ChEBI distingue isA de hasRole.
Produtos possuem 19 conceitos regulatórios compartilhados; cada editorial fornece
as autoridades e localidades referenciadas. Atribuições declaram jurisdição,
autoridade, fonte, escopo e datas. A ausência de informação não significa liberação.

A leitura usa os arquivos originais das duas fontes, com um índice global de IDs
sem sobrescrita. Registro de seções, documentos e inventários identificam sua fonte.
A prova lê a fonte diretamente com DuckDB 2.0.1, fixado como dependência de
desenvolvimento. O conteúdo taxonômico selecionado pelo usuário preserva proveniência e status; sua promoção não é nova revisão factual.

## Entrega E Próxima Tarefa

O [contrato da fonte](../../knowledge-source-contract.md) está entregue, com
hashes, perfis, referências, exemplos, idiomas e limites verificados. A
[validação de life](validation-life-entry.md) registra 579 testes dos dados,
publicação por locale e os 14 checks gerais de validate-workspace em PASS.
A [validação 10](validation-10.md) documenta o ensaio com 53.148 entidades,
573 MiB de JSON e cenário separado de mais de 1 GiB de mídia.

Próxima tarefa: [motor único de validação](../knowledge-validator/README.md),
com contrato aprovado e próxima execução na fase 02, no repositório de dados. O plano do servidor exige essa
entrega antes de suas fases 02/03. Rails captura as duas fontes e gera SQLite;
o app obtém o catálogo por idioma após instalar. O contrato inclui retiradas,
referências privadas e instâncias independentes dos templates clinical.
Essa integração tem aceite próprio no plano do servidor.

Evidências locais: `.work/evidence/phase10/`. As fixtures grandes de escala são
descartáveis e foram removidas. Lacunas factuais/editoriais do acervo oficial
permanecem identificadas; não bloqueiam a autoria incompleta.

## Fases

| Fase | Estado | Evidência |
| --- | --- | --- |
| 01 — Contrato comum | Concluída | [Validação 01](validation-01.md) |
| 02 — Vocabulários/localidades | Concluída | [Validação 02](validation-02.md) |
| 03 — Life | Concluída; objetos editoriais e classificações validados | [Validação Life](validation-life-entry.md) |
| 04 — Substâncias | Concluída; classificações descritivas validadas | [Validação 09d](validation-09d.md) |
| 05 — Condições | Concluída | [Validação 05](validation-05.md) |
| 06 — Fabricantes/produtos | Concluída | [Validação 06](validation-06.md) |
| 07 — Editorial/mídia | Concluída | [Validação 07](validation-07.md) |
| 08 — Protocolos | Concluída | [Validação 08](validation-08.md) |
| 09 — Reforma do acervo | Concluída; organização do teste revisada | [Validação da revisão](validation-test-corpus.md) |
| 09b — Objetos e taxonomias | Concluída | [Validação 09b](validation-09b.md) |
| 09c — Taxonomia descritiva | Concluída; páginas e nível terminal breeds validados | [Validação 09c](validation-09c.md) |
| 09d — Taxonomias de substâncias | Concluída | [Validação 09d](validation-09d.md) |
| 09e — Regulação de produtos | Concluída | [Validação 09e](validation-09e.md) |
| 09f — Taxonomias compartilhadas | Concluída | [Validação 09f](validation-09f.md) |
| 09g — MeSH de condições | Concluída | [Validação 09g](validation-09g.md) |
| 10 — Escala/entrega | Concluída | [Validação 10](validation-10.md) |

## Decisões

O domínio e diretório adotam `substance`, no singular, com perfil
`substance.definition`. O acervo segue os caminhos
`knowledge/biomedical/substance/` e `knowledge/clinical/protocol/editorial/`, com IDs
estáveis e referências explícitas. A autoria admite fatos incompletos; os
exemplos demonstrativos pertencem a `knowledge-test/`.

- [ADR 001](adr/001-domain-profiles.md): envelope e perfis de domínio.
- [ADR 002](adr/002-life-hierarchy.md): hierarquia física e taxonômica.
- [ADR 003](adr/003-source-and-consumers.md): fonte direta e fronteira do servidor.
- [ADR 004](adr/004-common-contract.md): identidade global e contratos locais.
- [ADR 005](adr/005-shared-profiles.md): eixos e identidade geográfica.
- [ADR 006](adr/006-life-relations.md): definições biológicas, objetos e classificações de life.
- [ADR 007](adr/007-substance-identity.md): substância, denominação e classificação.
- [ADR 008](adr/008-condition-monographs.md): monografias, causalidade e contexto.
- [ADR 009](adr/009-catalog-identity.md): produto, preparação e unidade comercial.
- [ADR 010](adr/010-editorial-identity.md): documentos, seções, variantes e publicação.
- [ADR 011](adr/011-protocol-sequence-time.md): molde, sequência e período para o próximo item.
- [ADR 012](adr/012-clinical-templates.md): templates de clinical, instâncias locais e caminho `protocol`.
- [ADR 013](adr/013-authoring-and-test-corpus.md): autoria incompleta e editoriais independentes.
- [ADR 014](adr/014-descriptive-taxonomies.md): entidades classificatórias com conteúdo próprio.
- [ADR 015](adr/015-substance-taxonomies.md): conceitos MeSH/ChEBI e vínculos de substâncias.
- [ADR 016](adr/016-product-regulatory.md): conceitos regulatórios e contexto de produtos.
- [ADR 017](adr/017-shared-taxonomies.md): taxonomias compartilhadas e catálogo composto.
- [ADR 018](adr/018-conditions-mesh.md): conceitos MeSH únicos e classificações de condições.
- [ADR 019](adr/019-direct-reading-and-budgets.md): leitura direta, lotes, identidade e orçamentos de escala.

Produto medicinal tem formulação única; composição/forma/concentração diferente
exige outro produto. Embalagens compartilham a preparação e têm IDs locais;
componentes têm outro espaço de IDs locais. Referências qualificam produto e
subitem, sem posição ou concatenação. GTIN pertence à apresentação e GLN de parte
é opcional da organização. Fontes, papéis e jurisdição são explícitos.
Contrato e matriz: [catalog-contract.md](../../catalog-contract.md).

A prontidão editorial oficial permanece registrada, sem exigir enriquecimento factual para
concluir a prova técnica. Ampliar ISO além dos 70 países e BR-SP revisados somente
com conferência da fonte. Unidades além do subconjunto UCUM também exigem revisão;
não inferir potência, preparo ou unidades clínicas.

Bibliotecas fora da base, conflitos e ambiguidades estruturais/clínicas acionam
Stop & Ask. Não criar legado, migrations ou conversores de formatos.
