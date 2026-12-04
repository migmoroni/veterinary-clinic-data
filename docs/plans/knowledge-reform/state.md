# Estado Da Reforma De Knowledge

## Situação

**Fases 01–09 e revisões 09b–09e concluídas; fase 10 pendente.**

knowledge/ contém 1.444 entidades e 844 documentos em rascunho, com autoria
incompleta permitida. knowledge-test/ contém 996 entidades nos quatorze perfis,
5.358 documentos e quatro mídias; sua publicação integral passa nos seis locales.
A seleção oficial de 93 entidades também é publicável nos seis idiomas.

Objetos ficam em editorial e classificações em taxonomies, com organização física
livre e relações explícitas. Life usa biological, com life.taxon e o nível terminal
life.breed-classification; animais apontam por taxonId e raças por classificationId.

Substance usa taxonomias descritivas MeSH 2026 (589 conceitos) e ChEBI 257 (223),
com páginas próprias, múltiplos pais, fontes e edições. Os objetos referenciam
conceitos locais em classifications. MeSH usa classifiedAs; ChEBI distingue isA
de hasRole. As páginas oficiais dessas classificações estão em inglês e draft,
aguardando revisão e tradução editorial. A fonte é lida diretamente, sem corpus
intermediário ou dependência nova.

Produtos possuem taxonomia regulatória descritiva com 19 conceitos e sete
organizações de referência. Atribuições declaram jurisdição, autoridade, fonte,
escopo e datas. Resumos por apresentação não substituem condições diretas;
ausência de informação não significa liberação. O oficial mantém rascunhos;
os quatro produtos de teste têm cenários regulatórios demonstrativos.

## Próxima Ação

Executar a [fase 10](10-scale-and-handoff.md): leitura direta pelo DuckDB, escala
e entrega do contrato de entrada, incluindo as taxonomias descritivas e suas
atribuições científicas e regulatórias. A [09e](09e-product-regulatory.md) está concluída.

A [validação 09e](validation-09e.md) registra 516 testes dos dados e 14
verificações gerais em PASS: 211 testes Vitest, 40 Rust e 112 Rails. Os dois
acervos são válidos em autoria. A prontidão editorial do oficial permanece
explícita; a revisão do consumidor Rails/app ocorre após a prova da fase 10.

O usuário autoriza corrigir normalmente falhas fora do escopo durante este
plano. Não pedir novamente autorização para essas correções. Dependências novas,
conflitos e ambiguidades estruturais/clínicas continuam sujeitos a Stop & Ask.

## Fases

| Fase | Estado | Evidência |
| --- | --- | --- |
| 01 — Contrato comum | Concluída | [Validação 01](validation-01.md) |
| 02 — Vocabulários/localidades | Concluída | [Validação 02](validation-02.md) |
| 03 — Life | Concluída; contrato descritivo validado | [Validação 09c](validation-09c.md) |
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
| 10 — Escala/entrega | Pendente | — |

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
- [ADR 006](adr/006-life-relations.md): definições biológicas, animais, raças e classificações.
- [ADR 007](adr/007-substance-identity.md): substância, denominação e classificação.
- [ADR 008](adr/008-condition-monographs.md): monografias, causalidade e contexto.
- [ADR 009](adr/009-catalog-identity.md): produto, preparação e unidade comercial.
- [ADR 010](adr/010-editorial-identity.md): documentos, seções, variantes e publicação.
- [ADR 011](adr/011-protocol-sequence-time.md): molde, sequência e período para o próximo item.
- [ADR 012](adr/012-clinical-templates.md): templates de clinical, instâncias locais e caminho `protocol`.
- [ADR 013](adr/013-authoring-and-test-corpus.md): autoria incompleta e acervos independentes.
- [ADR 014](adr/014-descriptive-taxonomies.md): entidades classificatórias com conteúdo próprio.
- [ADR 015](adr/015-substance-taxonomies.md): conceitos MeSH/ChEBI e vínculos de substâncias.
- [ADR 016](adr/016-product-regulatory.md): conceitos regulatórios e contexto de produtos.

Produto medicinal tem formulação única; composição/forma/concentração diferente
exige outro produto. Embalagens compartilham a preparação e têm IDs locais;
componentes têm outro espaço de IDs locais. Referências qualificam produto e
subitem, sem posição ou concatenação. GTIN pertence à apresentação e GLN de parte
é opcional da organização. Fontes, papéis e jurisdição são explícitos.
Contrato e matriz: [catalog-contract.md](../../catalog-contract.md).

Pontos a fechar: orçamentos, leitura direta, escala e handoff (10). Taxonomias
principais descritivas de conditions têm tarefa própria. A prontidão
editorial oficial permanece registrada, sem exigir enriquecimento factual para
concluir a prova técnica. Ampliar ISO além dos 70 países e BR-SP revisados somente
com conferência da fonte. Unidades além do subconjunto UCUM também exigem revisão;
não inferir potência, preparo ou unidades clínicas.

Bibliotecas fora da base, conflitos e ambiguidades estruturais/clínicas acionam
Stop & Ask. Não criar legado, migrations ou conversores de formatos.
