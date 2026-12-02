# Estado Da Reforma De Knowledge

## Situação

**Fase 01 concluída. Fase 02 implementada, com gate geral pendente.**
O validador cobre o envelope comum, `knowledge.vocabulary` e `geo.place`, com
referências qualificadas, publicação por idioma, eixos, grupos, hierarquias
e identidade geográfica verificáveis. As fases 03–10 estão pendentes.

A fonte é `veterinary-clinic-data/knowledge/`. Seus 720 arquivos permanecem
idênticos ao inventário inicial SHA-256. Fixtures são sintéticas e ficam fora
da fonte ativa. A reforma do acervo acontece na fase 09; Rails/app e seus planos
são ajustados somente após concluir esta reforma.

## Próxima Ação

Obter orientação do usuário sobre a correção da corrida no teste Rails de
timeout, encontrada pelo gate geral. Não alterar esse teste antes da resposta.
Após correção autorizada, executar as verificações afetadas e toda a skill.
Detalhes e resultados por comando: [validação 02](validation-02.md).

Consultar [contracts.md](contracts.md),
[common-contract.md](../../common-contract.md),
[shared-contract.md](../../shared-contract.md) e
[knowledge-standards.md](../../knowledge-standards.md).

## Fases

| Fase | Estado | Evidência |
| --- | --- | --- |
| 01 — Contrato comum | Concluída | [Validação 01](validation-01.md) |
| 02 — Vocabulários/localidades | Implementada; gate geral pendente | [Validação 02](validation-02.md) |
| 03 — Life | Pendente | — |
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

Vocabulários têm IDs locais qualificados pelo ID do eixo, árvore por children,
grupo distinto de opção e metadados de seleção. Os perfis consumidores fecham
seus eixos e cardinalidades clínicas nas fases correspondentes. Códigos ISO
ficam em identifiers; ampliar o subconjunto BR/US/BR-SP exige revisão antes de
reformar os demais lugares. Origem variável/desconhecida é estado, não lugar.

Pontos ainda a fechar: táxon/raça/grupo (03); substâncias (04); relações clínicas
(05); identidade comercial/composição (06); editorial/mídia (07); significado
temporal dos protocolos (08); preservação/prontidão (09); orçamentos de escala
antes dos ensaios (10). Não inferir semântica clínica para aprovar um schema.

## Gates Da Fase 02

- `mise run schemas:check`: PASS, exit 0, 24 schemas e registros locais.
- `mise run check:shared`: PASS, exit 0, 26 testes específicos.
- `mise run check`: PASS, exit 0, lint, formato, tipos estritos, 84 testes e diff.
- Skill `validate-workspace`: FAIL nos testes Rails; outros 13 comandos PASS.
- Dependências mantidas nas versões/hashes revisados na fase 01; sem instalação.
- Evidência: [relatório por comando](validation-02.md) e
  `.work/evidence/phase02/`. O app permaneceu sem alterações.

Manter o estado compacto. Registrar decisões novas em ADR, sem guardar instruções
obsoletas. Bibliotecas fora da base declarada, conflitos ou ambiguidades
estruturais/clínicas acionam o Stop & Ask do protocolo.
