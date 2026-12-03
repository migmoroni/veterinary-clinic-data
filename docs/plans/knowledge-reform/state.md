# Estado Da Reforma De Knowledge

## Situação

**Fases 01–09 concluídas. Fase 10 pendente.**

`knowledge/` contém 604 entidades oficiais, com autoria incompleta permitida.
`knowledge-test/` contém 151 exemplos, com os dez perfis e dados completos para
publicação estrutural nos seis locales. Os 102 documentos demonstrativos estão
na base de teste. A [revisão](corpus-review.md) registra preservação e decisões.

## Próxima Ação

Iniciar [10 — Escala e entrega](10-scale-and-handoff.md). A [validação 09](validation-09.md)
registra 404 testes dos dados, preservação dos acervos e os 14 checks gerais
aprovados. A publicação integral do acervo oficial ainda tem pendências editoriais.
A adaptação de knowledge-server e do app começa somente após concluir a reforma.

O usuário autoriza corrigir normalmente falhas fora do escopo durante este
plano. Não pedir novamente autorização para essas correções. Dependências novas,
conflitos e ambiguidades estruturais/clínicas continuam sujeitos a Stop & Ask.

## Fases

| Fase | Estado | Evidência |
| --- | --- | --- |
| 01 — Contrato comum | Concluída | [Validação 01](validation-01.md) |
| 02 — Vocabulários/localidades | Concluída | [Validação 02](validation-02.md) |
| 03 — Life | Concluída | [Validação 03](validation-03.md) |
| 04 — Substâncias | Concluída | [Validação 04](validation-04.md) |
| 05 — Condições | Concluída | [Validação 05](validation-05.md) |
| 06 — Fabricantes/produtos | Concluída | [Validação 06](validation-06.md) |
| 07 — Editorial/mídia | Concluída | [Validação 07](validation-07.md) |
| 08 — Protocolos | Concluída | [Validação 08](validation-08.md) |
| 09 — Reforma do acervo | Concluída | [Validação 09](validation-09.md) |
| 10 — Escala/entrega | Pendente | — |

## Decisões

O domínio e diretório adotam `substance`, no singular, com perfil
`substance.definition`. O acervo segue os caminhos
`knowledge/biomedical/substance/` e `knowledge/clinical/protocol/`, com IDs
estáveis e referências explícitas. A autoria admite fatos incompletos; os
exemplos demonstrativos pertencem a `knowledge-test/`.

- [ADR 001](adr/001-domain-profiles.md): envelope e perfis de domínio.
- [ADR 002](adr/002-life-hierarchy.md): hierarquia física e taxonômica.
- [ADR 003](adr/003-source-and-consumers.md): fonte direta e fronteira do servidor.
- [ADR 004](adr/004-common-contract.md): identidade global e contratos locais.
- [ADR 005](adr/005-shared-profiles.md): eixos e identidade geográfica.
- [ADR 006](adr/006-life-relations.md): Taxon, nomes aceitos e grupos veterinários.
- [ADR 007](adr/007-substance-identity.md): substância, denominação e classificação.
- [ADR 008](adr/008-condition-monographs.md): monografias, causalidade e contexto.
- [ADR 009](adr/009-catalog-identity.md): produto, preparação e unidade comercial.
- [ADR 010](adr/010-editorial-identity.md): documentos, seções, variantes e publicação.
- [ADR 011](adr/011-protocol-sequence-time.md): molde, sequência e período para o próximo item.
- [ADR 012](adr/012-clinical-templates.md): templates de clinical, instâncias locais e caminho `protocol`.
- [ADR 013](adr/013-authoring-and-test-corpus.md): autoria incompleta e acervos independentes.

Produto medicinal tem formulação única; composição/forma/concentração diferente
exige outro produto. Embalagens compartilham a preparação e têm IDs locais;
componentes têm outro espaço de IDs locais. Referências qualificam produto e
subitem, sem posição ou concatenação. GTIN pertence à apresentação e GLN de parte
é opcional da organização. Fontes, papéis e jurisdição são explícitos.
Contrato e matriz: [catalog-contract.md](../../catalog-contract.md).

Pontos a fechar: orçamentos, leitura direta, escala e handoff (10). A prontidão
editorial oficial permanece registrada, sem exigir enriquecimento factual para
concluir a prova técnica. Ampliar ISO além dos 70 países e BR-SP revisados somente
com conferência da fonte. Unidades além do subconjunto UCUM também exigem revisão;
não inferir potência, preparo ou unidades clínicas.

Bibliotecas fora da base, conflitos e ambiguidades estruturais/clínicas acionam
Stop & Ask. Não criar legado, migrations ou conversores de formatos.
