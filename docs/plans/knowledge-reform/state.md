# Estado Da Reforma De Knowledge

## Situação

**Fases 01–06 concluídas. Próxima: fase 07.**
Organizações/produtos: 63 testes específicos. Gate dos dados: 41 schemas e
263 testes. Skill do app: 14 PASS; Rails com 112 testes, sem falhas/erros/skips.
O pipeline publica o SQLite somente depois de concluído no scratch, com
regressões de journal, monitor e preservação de catálogo existente.

O acervo ativo `knowledge/` preserva os SHA-256 dos seus 720 arquivos. A reforma
acontece na fase 09. Não há conversor, migration ou adaptação do servidor aos
novos contratos nesta fase.
Os planos knowledge-server são ajustados somente após concluir a reforma.

## Próxima Ação

Começar [07 — Editorial, idiomas e mídia](07-editorial-and-media.md), seguindo
especificação → contrato/schema → teste → implementação mínima → quality gate.
A [validação 06](validation-06.md) registra os gates e a correção do app.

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
| 07 — Editorial/mídia | Pendente | — |
| 08 — Protocolos | Pendente | — |
| 09 — Reforma do acervo | Pendente | — |
| 10 — Escala/entrega | Pendente | — |

## Decisões

O domínio e diretório adotam `substance`, no singular, com perfil
`substance.definition`. A fase 09 aplica a renomeação de `active-ingredients`
para `knowledge/biomedical/substance/`, preservando IDs, relações, textos e
mídias. As fases 07 e 08 seguem antes dessa alteração física do acervo.

- [ADR 001](adr/001-domain-profiles.md): envelope e perfis de domínio.
- [ADR 002](adr/002-life-hierarchy.md): hierarquia física e taxonômica.
- [ADR 003](adr/003-source-and-consumers.md): fonte direta e fronteira do servidor.
- [ADR 004](adr/004-common-contract.md): identidade global e contratos locais.
- [ADR 005](adr/005-shared-profiles.md): eixos e identidade geográfica.
- [ADR 006](adr/006-life-relations.md): Taxon, nomes aceitos e grupos veterinários.
- [ADR 007](adr/007-substance-identity.md): substância, denominação e classificação.
- [ADR 008](adr/008-condition-monographs.md): monografias, causalidade e contexto.
- [ADR 009](adr/009-catalog-identity.md): produto, preparação e unidade comercial.

Produto medicinal tem formulação única; composição/forma/concentração diferente
exige outro produto. Embalagens compartilham a preparação e têm IDs locais;
componentes têm outro espaço de IDs locais. Referências qualificam produto e
subitem, sem posição ou concatenação. GTIN pertence à apresentação e GLN de parte
é opcional da organização. Fontes, papéis e jurisdição são explícitos.
Contrato e matriz: [catalog-contract.md](../../catalog-contract.md).

Pontos a fechar: editorial/mídia (07); semântica temporal (08); prontidão e
preservação (09); orçamentos/leitura direta/escala (10). Ampliar ISO além de
BR/US/BR-SP com revisão da fonte quando necessário. Unidades além do subconjunto
UCUM também exigem revisão; não inferir potência, preparo ou unidades clínicas.

Bibliotecas fora da base, conflitos e ambiguidades estruturais/clínicas acionam
Stop & Ask. Não criar legado, migrations ou conversores de formatos.
