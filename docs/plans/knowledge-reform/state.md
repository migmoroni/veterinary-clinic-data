# Estado Da Reforma De Knowledge

## Situação

**Fases 01–05 concluídas. Fase 06 implementada, com gate geral pendente.**
Os contratos de organizações/produtos e seus 63 testes específicos passam.
A validação completa dos dados passa com 41 schemas e 263 testes. A skill do
app terminou com 13 PASS e 1 FAIL na suíte Rails; não considerar a fase concluída.

O acervo ativo `knowledge/` preserva os SHA-256 dos seus 720 arquivos. A reforma
acontece na fase 09. Não há conversor, migration ou adaptação do servidor nesta fase.
Os planos knowledge-server são ajustados somente após concluir a reforma.

## Próxima Ação

Coletar orientação do usuário para a falha do app e a correção proposta no
[relatório 06](validation-06.md). Ela ocorreu no build editorial Rails e não foi
reproduzida pelo arquivo de integração isolado. Um ensaio real confirmou que
remoção normal do journal SQLite entre glob/lstat é rejeitada fora de .spill.
A relação causal com a falha original ainda precisa de confirmação.

A proposta é gerar o SQLite em .spill e só publicar o banco concluído, com
regressão e nova skill completa, preservando a rejeição de artefatos desaparecidos.
A skill exige autorização para corrigir falhas preexistentes/fora do escopo.
Nenhuma alteração foi feita no código do app. Depois do gate aprovado, fechar
06 e começar [07 — Editorial, idiomas e mídia](07-editorial-and-media.md).

## Fases

| Fase | Estado | Evidência |
| --- | --- | --- |
| 01 — Contrato comum | Concluída | [Validação 01](validation-01.md) |
| 02 — Vocabulários/localidades | Concluída | [Validação 02](validation-02.md) |
| 03 — Life | Concluída | [Validação 03](validation-03.md) |
| 04 — Substâncias | Concluída | [Validação 04](validation-04.md) |
| 05 — Condições | Concluída | [Validação 05](validation-05.md) |
| 06 — Fabricantes/produtos | Dados PASS; skill FAIL | [Validação 06](validation-06.md) |
| 07 — Editorial/mídia | Pendente | — |
| 08 — Protocolos | Pendente | — |
| 09 — Reforma do acervo | Pendente | — |
| 10 — Escala/entrega | Pendente | — |

## Decisões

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
