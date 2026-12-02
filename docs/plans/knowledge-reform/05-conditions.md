# Fase 05 — Condições Veterinárias

Dependências: [03](03-life.md), [04](04-substances.md).

## Especificação

Definir condições como monografias públicas reutilizáveis, separadas de eventos
de prontuário. Determinar o que merece dado estruturado e o que permanece texto
editorial, sem tentar tornar toda frase clínica uma relação de banco.

Codificação VetSCT/SNOMED CT é opcional. A entrega não depende de baixar ou
redistribuir terminologias; qualquer uso real exige edição/fonte e condições
aplicáveis documentadas.

## Contrato/Schema

- Identidade, nomes e aliases por locale; classificação e referências externas
  contextualizadas; escopo veterinário e espécies relevantes quando conhecidos.
- Relações tipadas para agentes, táxons ou substâncias apenas onde há significado
  sustentado por fonte. Um grupo de alvos de produto não vira automaticamente
  um registro de doença ou agente etiológico.
- Estrutura editorial para descrição, sinais, diagnóstico, manejo, prevenção
  e referências, com regras de autoria/publicação. A sintaxe dos documentos
  será fechada na fase 07.
- Proveniência de alegações e distinção entre código equivalente e associação
  mais ampla. Não usar campos de paciente, ocorrência ou diagnóstico individual.

## Teste

Fixtures de monografia sem código externo, condição com codificação contextual,
doença e agente em entidades diferentes e condição relevante para vários táxons.
Recusar referência a perfil errado, código sem sistema, campo de paciente,
equivalência ambígua e publicação sem os elementos editoriais exigidos.

## Implementação Mínima

Criar schema, matriz de relações, regras específicas e modelos editoriais.
Documentar requisitos de uso de codificações sem incluir uma terminologia real
inteira nas fixtures ou bloquear a autoria por falta dela.

## Quality Gate — Árbitro Cego

```bash
mise run schemas:check
mise run check:conditions
mise run check
```

Todos retornam 0, com casos positivos e negativos verificando o domínio da
relação. O teste de publicação estrutural não é apresentado como revisão clínica.

## Fronteira Editorial Da Entrega

O contrato de domínio e o roteiro de redação estão em
[conditions-contract.md](../../conditions-contract.md). A fase 07 é responsável
pela sintaxe e comprovação dos documentos. Até ela existir, publicação de
condições retorna `condition.publication_editorial`; metadados completos não
substituem texto verificado. Os testes desta fase comprovam essa recusa e as
regras de fontes/referências, sem simular aprovação editorial ou clínica.

## Handoff

Atualizar [state.md](state.md). Próxima fase:
[06 — Fabricantes e produtos](06-catalog.md).
