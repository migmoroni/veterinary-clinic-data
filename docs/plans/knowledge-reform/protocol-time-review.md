# Revisão Semântica Do Tempo Nos Protocolos

## Semântica Confirmada

Protocolos são moldes: informam uma sequência e os períodos de espera até o
próximo item. Ao confirmar o uso, o app materializa a sequência e os parâmetros
no banco privado, com identidade e relações próprias. O fluxo decide a edição
permitida ao usuário. Alterar ou retirar o molde não reorganiza instâncias.

`steps` ordena as etapas; `intervalToNext` pertence à origem. `ending` declara
parada ou retorno com repetição explícita. Não se deduz duração de proteção,
repetição anual ou execução automática. A [ADR 012](adr/012-clinical-templates.md)
fixa a fronteira de consumo e o [contrato](../../protocols-contract.md) os tipos.

## Fonte Oficial

Os três moldes conservam seus IDs e nove etapas: seis períodos de 21 dias e
três períodos finais de um ano, com semântica de calendário.

| Protocolo | ID | Sequência dos períodos |
| --- | --- | --- |
| [2 doses](../../../knowledge/clinical/protocol/editorial/4fca71f3-4ac4-4502-a99c-746ef7fe2bbd/_entity.json) | `4fca71f3-4ac4-4502-a99c-746ef7fe2bbd` | 21 dias; 1 ano |
| [4 doses](../../../knowledge/clinical/protocol/editorial/d190d65a-6219-47dc-b43b-6d99aa84cbe5/_entity.json) | `d190d65a-6219-47dc-b43b-6d99aa84cbe5` | 21 dias; 21 dias; 21 dias; 1 ano |
| [3 doses](../../../knowledge/clinical/protocol/editorial/ed61d6a3-ff00-49a7-8777-9488421204d7/_entity.json) | `ed61d6a3-ff00-49a7-8777-9488421204d7` | 21 dias; 21 dias; 1 ano |

O encerramento, o próximo item após o prazo final e a revisão clínica estão
em elaboração. A autoria permite essa ausência e a publicação a recusa. O valor
permanece no molde; não se apaga um prazo ou inventa um sucessor para aprová-lo.

## Base De Teste

`knowledge-test/clinical/protocol/editorial/` demonstra moldes completos com parada e
retorno finito. Eles exercitam o contrato, sem certificar uma conduta clínica.
O validador não calcula agenda, prescrição ou aplicações de um paciente.
A integração do app ocorre após a reforma da fonte e o handoff do plano.
