# Estado Da Reforma De Knowledge

## Situação

**Fases 01–08 concluídas. Próxima: fase 09 — reforma do acervo.**
Contrato atual: 47 schemas, 57 testes de protocolos e 388 testes totais aprovados.
Skill do app: 14 PASS; Rails com 112 testes e 5038 asserções, sem falhas/erros/skips.
O [ajuste de clinical](validation-clinical-templates.md) registra os gates atuais.
O autor confirma o molde de sequência e a espera até o próximo item. Ordem e
IDs locais são distintos; encerramento/retorno é explícito. Tempo, fontes,
quantidades, revisão e referências são verificados sem engine de execução.
Todo `clinical` fornece moldes; o app materializa cada uso com identidade,
estrutura e relações locais próprias, editáveis conforme seu fluxo. Alterar ou
retirar o template não reorganiza a instância já criada.

O acervo ativo `knowledge/` preserva os SHA-256 dos seus 720 arquivos. A reforma
acontece na fase 09. Não há conversor, migration ou adaptação do servidor aos
novos contratos nesta fase.
Os planos knowledge-server são ajustados somente após concluir a reforma.

## Próxima Ação

Começar [09 — Reforma do acervo](09-corpus-reform.md), com inventário e revisão
semântica por domínio. Preservar os IDs, relações, textos, mídias e valores. Aplicar
os caminhos `substance` e `clinical/protocol/` e os contratos aprovados; não criar
conversor ou legado. Todo `clinical` fornece moldes materializados no banco do app
com identidade e estrutura próprias, conforme a [ADR 012](adr/012-clinical-templates.md).
O período final dos protocolos exige encerramento/sucessor documentado para
publicação; a confirmação não autoriza inferir repetição anual nem apagar o prazo.
A [validação 08](validation-08.md) registra os gates e os limites da entrega.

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
| 09 — Reforma do acervo | Pendente | — |
| 10 — Escala/entrega | Pendente | — |

## Decisões

O domínio e diretório adotam `substance`, no singular, com perfil
`substance.definition`. A fase 09 aplica a renomeação de `active-ingredients`
para `knowledge/biomedical/substance/`, preservando IDs, relações, textos e
mídias. Os contratos estão aprovados para a reforma física da fase 09.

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

Produto medicinal tem formulação única; composição/forma/concentração diferente
exige outro produto. Embalagens compartilham a preparação e têm IDs locais;
componentes têm outro espaço de IDs locais. Referências qualificam produto e
subitem, sem posição ou concatenação. GTIN pertence à apresentação e GLN de parte
é opcional da organização. Fontes, papéis e jurisdição são explícitos.
Contrato e matriz: [catalog-contract.md](../../catalog-contract.md).

Pontos a fechar: prontidão e preservação (09); orçamentos/leitura direta/escala (10). Ampliar ISO além de
BR/US/BR-SP com revisão da fonte quando necessário. Unidades além do subconjunto
UCUM também exigem revisão; não inferir potência, preparo ou unidades clínicas.

Bibliotecas fora da base, conflitos e ambiguidades estruturais/clínicas acionam
Stop & Ask. Não criar legado, migrations ou conversores de formatos.
