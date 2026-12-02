# Estado Da Reforma De Knowledge

## Situação

**Fases 01–04 concluídas.** As fases 05–10 estão pendentes.
O validador cobre o envelope comum, vocabulários, localidades, life e
`substance.definition`. Identidade, nomes contextualizados, relações, fontes,
classificações e publicação por idioma têm verificações específicas.

A fonte é `veterinary-clinic-data/knowledge/`. Seus 720 arquivos permanecem
idênticos ao inventário SHA-256. Fixtures e modelos são sintéticos. A reforma
do acervo acontece na fase 09. Os planos knowledge-server são ajustados somente
após concluir esta reforma.

## Próxima Ação

Executar [05 — Condições](05-conditions.md). Consultar [contracts.md](contracts.md),
[knowledge-standards.md](../../knowledge-standards.md),
[common-contract.md](../../common-contract.md),
[shared-contract.md](../../shared-contract.md), [life-contract.md](../../life-contract.md)
e [substances-contract.md](../../substances-contract.md).

## Fases

| Fase | Estado | Evidência |
| --- | --- | --- |
| 01 — Contrato comum | Concluída | [Validação 01](validation-01.md) |
| 02 — Vocabulários/localidades | Concluída | [Validação 02](validation-02.md) |
| 03 — Life | Concluída | [Validação 03](validation-03.md) |
| 04 — Substâncias | Concluída | [Validação 04](validation-04.md) |
| 05 — Condições | Pendente | — |
| 06 — Fabricantes/produtos | Pendente | — |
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

Substâncias usam identidade própria independente do produto, inspirada em FHIR
R5. CAS/ChEBI, INN/INNM/DCB/IUPAC e ATCvet têm campos distintos. Natureza e
composição são informações separadas; misturas biológicas são representáveis.
Relações saltOf/hydrateOf/hasComponent têm fonte, destino e integridade própria.
Não há equivalência por nome, dose universal ou concentração fora do produto.

Pontos ainda a fechar: relações clínicas (05); identidade comercial/composição
(06); editorial/mídia (07); significado temporal dos protocolos (08);
preservação/prontidão (09); orçamentos antes dos ensaios (10). Ampliar o
subconjunto ISO BR/US/BR-SP antes de reformar os demais lugares. Não inferir
semântica clínica para aprovar um schema.

## Gates Da Fase 04

- `mise run schemas:check`: PASS, exit 0, 32 schemas e registros locais.
- `mise run check:substances`: PASS, exit 0, 36 testes específicos.
- `mise run check`: PASS, exit 0, lint, formato, tipos estritos, 155 testes e diff.
- Skill `validate-workspace`: PASS em todos os 14 comandos.
- Nenhuma dependência adicionada; versões/hashes revisados permanecem fixados.
- Evidência: [relatório por comando](validation-04.md) e `.work/evidence/phase04/`.

Manter o estado compacto. Registrar decisões novas em ADR. Bibliotecas fora da
base declarada, conflitos ou ambiguidades estruturais/clínicas acionam o
Stop & Ask do protocolo. Não criar legado, migrations ou conversores de formatos.
