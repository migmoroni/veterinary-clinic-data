# Estado Do Motor Único De Validação

Atualizado em: 2026-12-05. **Plano concluído.**

## Próxima Ação

Executar [P01 — Contratos do produtor](../knowledge-producer/01-producer-contract.md).
O motor de validação entregue é reutilizado no pacote completo, cuja construção
pertence aos dados. O hub recebe pacotes prontos; sua nova fronteira tem aceite
pendente em H02/H03. [Aproveitamento da fase 02](../../../../veterinary-clinic/docs/plans/knowledge-server/phase-02-review.md).

## Entrega Verificada

- `vet-knowledge 0.1.0`, módulo `vet_knowledge`, protocolo 1 e 13 perfis na versão 1.
- Código/schemas canônicos em `src/vet_knowledge/`; autoria e ferramentas usam
  o wheel instalado. `tools/` contém apenas ferramentas de desenvolvimento.
- Código de runtime do commit `50d6d088ac6c1011408ad86845b8beaca90f1c64`.
- Wheel de 106.548 bytes, SHA-256
  `748b0a664a46703b5df1a510368f16185cc46841766bd34e14b010ebcd08201a`.
- Entrega local `.work/package/delivery/`: wheel próprio, oito wheels de runtime,
  descritor, lock e corpus separado. Hashes e identidade completos na
  [validação da licença](validation-license.md).
- Instalações regulares `.venv/` e `.work/validator-acceptance/`, preparadas após
  autorização. O aceite confere os arquivos contra os nove wheels, fora do
  checkout e sem rede. As duas instalações dos dados e a venv do hub receberam
  o wheel atual após autorização explícita, usando somente artefatos locais.
- Reprodução pelo commit com pip/Flit: dois builds iguais, sem alterar o checkout.
  Backend flit_core 4.2.0 e pip 26.3 em `.work/validator-build/`.
- Licenças por diretório: MIT no código; CC BY-SA 4.0 em taxonomias/teste;
  CC BY-NC-SA 4.0 em knowledge. Direitos de terceiros permanecem identificados.
- Formato autoral, IDs, relações e arquivos dos três acervos preservados.
  DuckDB recebe os originais; não há corpus convertido como entrada.

## Fases

| Fase | Estado | Aceite |
| --- | --- | --- |
| 01 — Contrato | Concluída | [API, protocolo, empacotamento e limites](validation-01.md) |
| 02 — Extração | Concluída | [630 testes, wheel instalado e consumidores](validation-02.md) |
| 03 — Entrega | Concluída | [649 testes, conformidade, escala e 14 gates gerais](validation-03.md) |

## Fronteiras E Decisões

[ADR 001](adr/001-validator-ownership.md): uma implementação de regras nos dados.
O [produtor](../knowledge-producer/state.md) acrescenta construção de pacotes;
o [hub](../../../../veterinary-clinic/docs/plans/knowledge-server/state.md) recebe,
verifica e distribui os resultados. As instalações/provas abaixo não aprovam
essas capacidades ainda pendentes. Sem migrations ou import de código da fonte.

## Validação

Todos os gates exigidos passaram: 649 testes dos dados sem skips, 19 de
entrega, 15 casos por três interfaces, publicação nos seis idiomas, handoff e
escala. O cenário usa 53.148 entidades e 598.386.687 bytes de JSON; outro usa
1.074.993.684 bytes de mídia. Budgets preservados, com pico de 544 MiB RSS.

A skill validate-workspace passou nos 14 comandos: 211 Vitest, 43 Rust e
143 Rails, com fonte/estado temporários e Solid Queue real. O
[aceite do servidor 02](../../../../veterinary-clinic/docs/plans/knowledge-server/validation-02.md)
registra a execução atual. Os comandos não alteraram arquivos rastreados do app. Evidências detalhadas na validação de cada
fase e em `.work/evidence/knowledge-validator/`.

O [aceite da licença](validation-license.md) verifica o wheel atual com dois
builds iguais, 22 testes de pacote, 19 de distribuição e 15 casos por três
interfaces.
