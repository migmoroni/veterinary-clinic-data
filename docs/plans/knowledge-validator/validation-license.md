# Validação Da Licença E Da Entrega Atual

Data: 2026-12-04. Resultado: **PASS**.

O [LICENSE.md](../../../LICENSE.md) aplica MIT ao código e demais arquivos fora
dos acervos, CC BY-SA 4.0 International a `knowledge-taxonomies/` e
`knowledge-test/`, e CC BY-NC-SA 4.0 International a `knowledge/`. Materiais de
terceiros conservam suas licenças e atribuições. SQLite/pacotes preservam esses
avisos por conteúdo de origem.

## Artefato Verificado

| Identificador | Valor |
| --- | --- |
| Pacote / protocolo | `vet-knowledge 0.1.0` / 1 |
| Código | `50d6d088ac6c1011408ad86845b8beaca90f1c64`, clean |
| Wheel | `vet_knowledge-0.1.0-py3-none-any.whl`, 106.548 bytes |
| SHA-256 do wheel | `748b0a664a46703b5df1a510368f16185cc46841766bd34e14b010ebcd08201a` |
| SHA-256 de delivery.json | `d750fced916f8e4aaa0f6f3c11bf33e14126c86ad3b419bbcfc982e8f3058f39` |
| Digest das entradas | `7aaf7315cac102da57f38d9980b909b171aba0332d2a08093de3d839ed556f39` |
| Digest normativo | `9ac2e085e575dee8621b65c9a0e9f88bec7349a2bcb971c31b18054be0795008` |
| Epoch do commit | 1796432242 |
| Runtime certificado | CPython 3.14.10 / Linux x86_64 |

O snapshot do commit tem código, schemas, contratos e oito dependências de runtime
idênticos aos submetidos ao aceite do motor. A alteração em LICENSE.md é a única
entre suas entradas de build; o digest normativo permanece o mesmo.
O arquivo de licença participa do wheel e do digest das entradas, conferidos
contra o commit. Os três acervos autorais permanecem intactos.

## Gates

| Comando | Resultado |
| --- | --- |
| `mise run package:build -- --commit 50d6d088ac6c1011408ad86845b8beaca90f1c64` | PASS — artefato offline |
| `mise run package:reproduce -- --commit 50d6d088ac6c1011408ad86845b8beaca90f1c64` | PASS — dois builds, mesmo tamanho e SHA-256 |
| `mise run package:delivery` | PASS — descritor, runtime e corpus separados |
| `mise run check:package` | PASS — código/wheel/duas instalações conferidos, 22 testes |
| `mise run check:distribution` | PASS — 19 testes, 15 casos em três interfaces |
| [validate-workspace no servidor](../../../../veterinary-clinic/docs/plans/knowledge-server/validation-02.md) | PASS — 14 comandos |

Os testes conferem proveniência, reprodução, hashes e inventários, origem regular
das instalações, dependências e schemas. A conformidade compara reports completos,
identidade e exit codes fora do checkout, sem rede. Nenhum gate instala pacotes.

A instalação offline do wheel atual nas duas venvs dos dados e do pacote/dependências
na venv existente do hub recebeu autorização explícita. Não houve downloads,
Python global, editable ou import de código da fonte sincronizada.
O aceite de domínio e escala está em [validation-03.md](validation-03.md);
o código de regras, schemas, corpus e budgets permanecem idênticos.

Evidências locais: `.work/package/reproduction.json`, `.work/package/delivery/`
e `.work/evidence/knowledge-validator/license/`. No hub, o
[lock](../../../../veterinary-clinic/apps/hub-server/pipeline/validator.lock.json)
fixa os mesmos bytes/identidade e o [aceite 02](../../../../veterinary-clinic/docs/plans/knowledge-server/validation-02.md)
verifica a invocação, os 13 perfis e o contrato SQLite proposto.
A próxima implementação é [P01 do produtor](../knowledge-producer/01-producer-contract.md).
O [mapa da fase 02](../../../../veterinary-clinic/docs/plans/knowledge-server/phase-02-review.md)
define o aproveitamento dessas provas, sem aprovar recebimento ou produção completos.
