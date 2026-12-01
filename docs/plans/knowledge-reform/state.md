# Estado Da Reforma De Knowledge

## Situação

**Fase 01 concluída em 2026-12-01.** Schemas comuns, registro de perfis,
validador local, modos authoring/publication, diagnósticos, modelo do editor e
ambiente mise implementados. As fases 02–10 estão pendentes.

A fonte é `veterinary-clinic-data/knowledge/`. Seus 720 arquivos permanecem
idênticos ao inventário inicial SHA-256. Os exemplos de contrato são sintéticos,
fora da fonte ativa e do registro de produção; este recebe perfis nas fases
seguintes. A reforma do acervo acontece na fase 09.

## Próxima Ação

Executar [02 — Vocabulários e localidades](02-vocabularies-and-places.md).
Consultar [contracts.md](contracts.md),
[common-contract.md](../../common-contract.md) e
[knowledge-standards.md](../../knowledge-standards.md).

Os planos knowledge-server do aplicativo são revisados somente após concluir
esta reforma. Rails e app permanecem fora do escopo de implementação atual.

## Fases

| Fase | Estado | Evidência |
| --- | --- | --- |
| 01 — Contrato comum | Concluída | [Validação](validation-01.md): gates e skill PASS |
| 02 — Vocabulários/localidades | Pendente | — |
| 03 — Life | Pendente | — |
| 04 — Substâncias | Pendente | — |
| 05 — Condições | Pendente | — |
| 06 — Fabricantes/produtos | Pendente | — |
| 07 — Editorial/mídia | Pendente | — |
| 08 — Protocolos | Pendente | — |
| 09 — Reforma do acervo | Pendente | — |
| 10 — Escala/entrega | Pendente | — |

## Decisões

- [ADR 001](adr/001-domain-profiles.md): envelope pequeno e perfis de domínio.
- [ADR 002](adr/002-life-hierarchy.md): hierarquia física e relações taxonômicas.
- [ADR 003](adr/003-source-and-consumers.md): fonte direta e fronteira com servidor.
- [ADR 004](adr/004-common-contract.md): identidade global e contratos locais.

Na fase 01 foram fechados sintaxe, escopos de identidade e modos de validação.
As demais decisões pendentes são resolvidas na fase correspondente: eixos e
origem variável (02); táxon/raça/grupo (03); substâncias (04); relações clínicas
(05); identidade comercial/composição (06); editorial/mídia (07); significado
temporal dos protocolos (08); preservação/prontidão (09); orçamentos de escala
antes dos ensaios (10). Não inferir semântica clínica para aprovar um schema.

## Evidência Da Fase 01

- `mise run schemas:check`: PASS, exit 0, 17 schemas e registros locais.
- `mise run check:common`: PASS, exit 0, 52 testes.
- `mise run check`: PASS, exit 0, lint, formato, tipos estritos, 58 testes e diff.
- Skill `validate-workspace`: PASS em todos os comandos Node, Rust e Rails.
- Dependências autorizadas após revisão de procedência, licenças, hashes e
  alertas PyPI/OSV. Versões exatas: Python 3.14.10, jsonschema 4.26.0,
  markdown-it-py 4.3.0, Ruff 0.17.6 e mypy 2.4.1; transitivas em requisitos fixados.
- [Relatório por comando](validation-01.md) e
  [revisão das dependências](../../dependency-review.md).
- Evidências descartáveis em `.work/evidence/phase01/`. Nenhum arquivo do app
  foi alterado pelas verificações; banco Rails e estado temporários removidos.

Manter o estado compacto ao concluir cada fase. Registrar decisões novas em ADR,
sem guardar instruções obsoletas. Bibliotecas fora da base declarada, conflitos
ou ambiguidades estruturais/clínicas acionam o Stop & Ask do protocolo.
