# Revisão Semântica Do Tempo Nos Protocolos

## Decisão Confirmada Pelo Autor

O autor confirma que protocolos são moldes: informam uma sequência e seus períodos
são o tempo até o próximo item da sequência informada. No app, a confirmação do
uso do protocolo materializa essa sequência e seus períodos no banco privado.
A instância tem identidade e estrutura próprias e pode ser editada conforme o
fluxo do app. O molde não precisa ser consultado por ID para organizá-la; atualizar
ou retirar o template não reescreve a instância. A regra vale para todo `clinical`,
conforme a [ADR 012](adr/012-clinical-templates.md).

A representação usa `steps` ordenado e `intervalToNext` na origem. Não se atribui
duração de proteção aos prazos e não se presume repetição contínua. Encerramento
ou retorno é explícito. Um prazo final sem sucessor declarado permanece rascunho
para revisão na fase 09; não se apaga o número ou inventa o item seguinte.
Contrato: [protocols-contract.md](../../protocols-contract.md).
Decisão: [ADR 011](adr/011-protocol-sequence-time.md).

## Evidência Na Fonte Ativa

Os três protocolos têm `kind: vaccine`, uma lista de produtos, uma população
taxonômica e etapas em `doses`. Seus campos temporais são `validityValue` e
`validityUnit`. Há nove etapas: seis com `21 days` e três finais com `1 year`.
Os registros não contêm uma definição desses campos ou bibliografia que
estabeleça intervalo, duração de proteção e política de repetição.

| Protocolo | ID | Valores declarados |
| --- | --- | --- |
| [2 doses](../../../knowledge/clinical/treatment-protocols/4fca71f3-4ac4-4502-a99c-746ef7fe2bbd/_entity.json) | `4fca71f3-4ac4-4502-a99c-746ef7fe2bbd` | `dose-1`: 21 days, `dose-2`: 1 years |
| [4 doses](../../../knowledge/clinical/treatment-protocols/d190d65a-6219-47dc-b43b-6d99aa84cbe5/_entity.json) | `d190d65a-6219-47dc-b43b-6d99aa84cbe5` | `dose-1`: 21 days, `dose-2`: 21 days, `dose-3`: 21 days, `dose-4`: 1 years |
| [3 doses](../../../knowledge/clinical/treatment-protocols/ed61d6a3-ff00-49a7-8777-9488421204d7/_entity.json) | `ed61d6a3-ff00-49a7-8777-9488421204d7` | `dose-1`: 21 days, `dose-2`: 21 days, `dose-3`: 1 years |

## Evidência No Consumidor Atual

No repositório `veterinary-clinic`:

- `apps/vet-app/src/lib/components/treatment/TreatmentPanel.svelte:168`: a seleção
  da dose copia seus valores para o registro da aplicação.
- `packages/types/src/domain/treatment/treatment.ts:91`: `computeTreatmentDueAt`
  calcula uma data a partir de `appliedAt` e do valor/unidade informado.
- Dias avançam a data civil. Meses/anos usam calendário e limitam o dia ao último
  dia do mês de destino. Os testes do mesmo domínio exercitam ano bissexto.
- O cálculo não consulta a etapa seguinte nem cria aplicações futuras. Não há
  nesse fluxo uma regra que declare repetição anual contínua.

Essas observações estabelecem o uso computacional do prazo, mas não atribuem
uma interpretação clínica ou intenção editorial aos números da fonte.
O código do consumidor é somente evidência; não é alterado nesta fase.

## Aplicação No Contrato

A confirmação resolve o papel dos períodos. A implementação não altera o app,
não calcula datas e não cria engine de prescrição ou execução. A autoria parcial
é válida; a publicação exige sequência fechada e fontes/revisão explícitas.
O acervo ativo é reformado na fase 09, após aprovar os contratos e testes.
