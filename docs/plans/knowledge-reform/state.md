# Estado Da Reforma De Knowledge

## Situação

**Fases 01, 02 e 03 concluídas.** As fases 04–10 estão pendentes.
O validador cobre o envelope comum, vocabulários, localidades e os perfis
`life.taxon`, `life.breed` e `life.group`. Relações, ranks, pastas, medidas,
origem e publicação por idioma têm verificações específicas.

A fonte é `veterinary-clinic-data/knowledge/`. Seus 720 arquivos permanecem
idênticos ao inventário inicial SHA-256. Fixtures e modelos são sintéticos.
A reforma do acervo acontece na fase 09. Os planos knowledge-server são
ajustados somente após concluir esta reforma.

## Próxima Ação

Executar [04 — Substâncias](04-substances.md). Consultar [contracts.md](contracts.md),
[knowledge-standards.md](../../knowledge-standards.md),
[common-contract.md](../../common-contract.md),
[shared-contract.md](../../shared-contract.md) e [life-contract.md](../../life-contract.md).

## Fases

| Fase | Estado | Evidência |
| --- | --- | --- |
| 01 — Contrato comum | Concluída | [Validação 01](validation-01.md) |
| 02 — Vocabulários/localidades | Concluída | [Validação 02](validation-02.md) |
| 03 — Life | Concluída | [Validação 03](validation-03.md) |
| 04 — Substâncias | Pendente | — |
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

Life usa o ID do envelope como taxonID, sem duplicá-lo em data. Nome/rank/status
são explícitos; a interpretação resolve numa fonte local. Sinônimo fica junto
do nome aceito, sem virar descendente taxonômico. Raça, variedade e grupo possuem
relações próprias e referência a táxon aceito. Não há herança automática de
características. Limites do subconjunto de ranks/medidas estão no contrato life.

Pontos ainda a fechar: substâncias (04); relações clínicas (05); identidade
comercial/composição (06); editorial/mídia (07); significado temporal dos
protocolos (08); preservação/prontidão (09); orçamentos antes dos ensaios (10).
Ampliar ISO BR/US/BR-SP antes de reformar os demais lugares do acervo.
Não inferir semântica clínica para aprovar um schema.

## Gates Da Fase 03

- `mise run schemas:check`: PASS, exit 0, 29 schemas e registros locais.
- `mise run check:life`: PASS, exit 0, 35 testes específicos.
- `mise run check`: PASS, exit 0, lint, formato, tipos estritos, 119 testes e diff.
- Skill `validate-workspace`: PASS em todos os 14 comandos.
- Nenhuma dependência adicionada; versões/hashes revisados permanecem fixados.
- Evidência: [relatório por comando](validation-03.md) e `.work/evidence/phase03/`.

Manter o estado compacto. Registrar decisões novas em ADR. Bibliotecas fora da
base declarada, conflitos ou ambiguidades estruturais/clínicas acionam o
Stop & Ask do protocolo. Não criar legado, migrations ou conversores de formatos.
