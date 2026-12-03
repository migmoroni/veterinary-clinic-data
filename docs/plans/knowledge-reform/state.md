# Estado Da Reforma De Knowledge

## Situação

**Fases 01–09 e revisões 09b–09c concluídas; fase 10 pendente.**

`knowledge/` contém 608 entidades oficiais, com autoria incompleta permitida,
e 13 documentos de classificações em rascunho. `knowledge-test/` contém 160 entidades
nos onze perfis, 372 documentos localizados e quatro mídias. Sua publicação integral
passa nos seis locales; o oficial mantém autoria incompleta válida.

Objetos ficam em `editorial/`; classificações em `taxonomies/` de cada domínio.
A organização interna é livre. Em life, a hierarquia biológica é uma convenção
de pastas; animais usam `taxonId` e raças usam `classificationId` do nível
terminal `breeds`, que aponta ao táxon científico.
Braquicefalia e condição racial são conceitos de vocabulários. Biological é
uma taxonomia descritiva: cada nível tem manifesto e Markdown próprios em
taxonomies; resumos e páginas se identificam pelo táxon, sem cópia em editorial.

## Próxima Ação

Executar a [fase 10](10-scale-and-handoff.md): leitura direta pelo DuckDB,
escala e entrega do contrato de entrada. A [09c](09c-descriptive-taxonomy.md)
está concluída: táxons com conteúdo próprio, `Canis familiaris` nos aliases do
cão doméstico e nível terminal `breeds`, com raças individuais em editorial.

A [validação 09c](validation-09c.md) registra 449 testes dos dados e 14
verificações gerais em PASS, incluindo 112 testes Rails. A
[revisão dos acervos](corpus-review.md) registra inventário e integridade.
A seleção oficial de 95 entidades é publicável nos seis idiomas; a fonte oficial
inteira mantém pendências editoriais. A adaptação de knowledge-server e do app
começa após concluir a prova de leitura direta e escala da fase 10.

O usuário autoriza corrigir normalmente falhas fora do escopo durante este
plano. Não pedir novamente autorização para essas correções. Dependências novas,
conflitos e ambiguidades estruturais/clínicas continuam sujeitos a Stop & Ask.

## Fases

| Fase | Estado | Evidência |
| --- | --- | --- |
| 01 — Contrato comum | Concluída | [Validação 01](validation-01.md) |
| 02 — Vocabulários/localidades | Concluída | [Validação 02](validation-02.md) |
| 03 — Life | Concluída; contrato descritivo validado | [Validação 09c](validation-09c.md) |
| 04 — Substâncias | Concluída | [Validação 04](validation-04.md) |
| 05 — Condições | Concluída | [Validação 05](validation-05.md) |
| 06 — Fabricantes/produtos | Concluída | [Validação 06](validation-06.md) |
| 07 — Editorial/mídia | Concluída | [Validação 07](validation-07.md) |
| 08 — Protocolos | Concluída | [Validação 08](validation-08.md) |
| 09 — Reforma do acervo | Concluída; organização do teste revisada | [Validação da revisão](validation-test-corpus.md) |
| 09b — Objetos e taxonomias | Concluída | [Validação 09b](validation-09b.md) |
| 09c — Taxonomia descritiva | Concluída; páginas e nível terminal breeds validados | [Validação 09c](validation-09c.md) |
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

Produto medicinal tem formulação única; composição/forma/concentração diferente
exige outro produto. Embalagens compartilham a preparação e têm IDs locais;
componentes têm outro espaço de IDs locais. Referências qualificam produto e
subitem, sem posição ou concatenação. GTIN pertence à apresentação e GLN de parte
é opcional da organização. Fontes, papéis e jurisdição são explícitos.
Contrato e matriz: [catalog-contract.md](../../catalog-contract.md).

Pontos a fechar: orçamentos, leitura direta, escala e handoff (10). Taxonomias
principais descritivas de conditions/substance terão tarefas próprias. A prontidão
editorial oficial permanece registrada, sem exigir enriquecimento factual para
concluir a prova técnica. Ampliar ISO além dos 70 países e BR-SP revisados somente
com conferência da fonte. Unidades além do subconjunto UCUM também exigem revisão;
não inferir potência, preparo ou unidades clínicas.

Bibliotecas fora da base, conflitos e ambiguidades estruturais/clínicas acionam
Stop & Ask. Não criar legado, migrations ou conversores de formatos.
