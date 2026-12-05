# Estado Do Motor Único De Validação

Atualizado em: 2026-12-04. **Plano concluído.**

## Próxima Ação

Retomar a [fase 02 de knowledge-server](../../../../veterinary-clinic/docs/plans/knowledge-server/02-source-revisions.md)
no repositório da aplicação: fixar o pacote entregue, sua invocação, revisão
composta, seleção e DDL SQLite. A captura/build operacionais e a remoção das
regras autorais Ruby têm aceite na fase 03 do servidor.

## Entrega Verificada

- `vet-knowledge 0.1.0`, módulo `vet_knowledge`, protocolo 1 e 13 perfis na versão 1.
- Código/schemas canônicos em `src/vet_knowledge/`; autoria e ferramentas usam
  o wheel instalado. `tools/` contém apenas ferramentas de desenvolvimento.
- Código de runtime do commit `6b80a146f61ffc5a4f56e270f6c695703a5e955c`.
- Wheel de 106.001 bytes, SHA-256
  `13765e6cff8238899f2dd27525873fbfee6a36f906b2e035ccf4b7df164c6f2c`.
- Entrega local `.work/package/delivery/`: wheel próprio, oito wheels de runtime,
  descritor, lock e corpus separado. Hashes e identidade completos na
  [validação 03](validation-03.md).
- Instalações regulares `.venv/` e `.work/validator-acceptance/`, preparadas após
  autorização. O aceite confere os arquivos contra os nove wheels, fora do
  checkout e sem rede. Nenhuma instalação adicional na fase 03.
- Reprodução pelo commit com pip/Flit: dois builds iguais, sem alterar o checkout.
  Backend flit_core 4.2.0 e pip 26.3 em `.work/validator-build/`.
- Formato autoral, IDs, relações e arquivos dos três acervos preservados.
  DuckDB recebe os originais; não há corpus convertido como entrada.

## Fases

| Fase | Estado | Aceite |
| --- | --- | --- |
| 01 — Contrato | Concluída | [API, protocolo, empacotamento e limites](validation-01.md) |
| 02 — Extração | Concluída | [630 testes, wheel instalado e consumidores](validation-02.md) |
| 03 — Entrega | Concluída | [649 testes, conformidade, escala e 14 gates gerais](validation-03.md) |

## Fronteiras E Decisões

[ADR 001](adr/001-validator-ownership.md): os dados mantêm uma implementação das
regras; Rails usa o pacote e mantém autenticação, captura, fila, supervisão,
DuckDB/SQLite e publicação. A integração operacional e o app têm seus próprios
aceites no [plano do servidor](../../../../veterinary-clinic/docs/plans/knowledge-server/state.md).
Não há migrations, compatibilidade de formatos ou import de código da fonte.

## Validação

Todos os gates exigidos passaram: 649 testes dos dados sem skips, 19 de
entrega, 15 casos por três interfaces, publicação nos seis idiomas, handoff e
escala. O cenário usa 53.148 entidades e 598.386.687 bytes de JSON; outro usa
1.074.993.684 bytes de mídia. Budgets preservados, com pico de 544 MiB RSS.

A skill validate-workspace passou nos 14 comandos: 211 Vitest, 40 Rust e
112 Rails, com fonte/estado temporários e Solid Queue real. Os comandos não
alteraram arquivos rastreados do app. Evidências detalhadas na validação de cada
fase e em `.work/evidence/knowledge-validator/`.
