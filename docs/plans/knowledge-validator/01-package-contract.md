# Fase 01 — Contrato Do Pacote E Do Processo

Escopo concluído: pacote de validação. Sua ampliação para produção e a fronteira
com o hub seguem o [plano do produtor](../knowledge-producer/README.md).

Estado: concluída. Aceite: [validação 01](validation-01.md). Dependência: contrato vigente dos dados.
Ler [índice](README.md), [contratos](contracts.md) e [state](state.md).

Entregas: [especificação](../../validator-package.md),
[inventário](../../validator-inventory.md), schemas em `src/vet_knowledge/contracts/validation/`
e 28 testes contratuais. Backend flit_core 4.2.0 preparado após autorização;
a extração e seu aceite estão na fase 02.

## 1. Especificação

Delimitar o motor `vet-knowledge` / módulo `vet_knowledge`, reutilizando as regras
existentes. Fechar sua chamada pela autoria e pelos consumidores Python antes de mover código.
O pacote não contém DuckDB nem controla captura, fila, SQLite público ou releases.

## 2. Contrato/Schema

Inventariar módulos de `tools/`, imports, schemas, recursos e consumidores.
Classificar cada responsabilidade como motor, ferramenta de desenvolvimento ou
operação do consumidor Python. Incluir editor, exemplos, corpus, provas DuckDB, handoff e testes.

Especificar API tipada, CLI, requisição por stdin, resposta, identidade e descritor
de entrega. Criar os schemas do protocolo em
`src/vet_knowledge/contracts/validation/`, com refs locais. Fixar quais chamadas
aceitam opções autorais e quais exigem identidade do pacote. Fechar tamanhos e
exit codes, seleção grande, diagnósticos e destinos de inventários técnicos.

Documentar em `docs/validator-package.md` o conteúdo do wheel, carregamento de
recursos, composição de `validationContractDigest`, versão inicial e atualização
explícita. Distinguir registro de seções capturado de schema instalado. Não usar
o fingerprint completo de leitura dos dados como digest do motor.

Escolher backend e ferramentas de build usando fontes primárias; registrar
versões, dependências, licenças, hashes e comandos propostos. A escolha não é
autorização para instalar. Reutilizar o runtime Python e bibliotecas já fixados.

## 3. Teste

Criar `tests/test_validator_contract.py` usando o validador de JSON Schema existente.
Cobrir schemas e exemplos válidos/inválidos de pedidos, identidade, respostas e
descritor. Testar opções incompatíveis, campos desconhecidos, composição, limites,
100 mil IDs, diagnósticos truncados com erro e separação entre os digests.

Os testes verificam o contrato proposto sem exigir uma CLI já implementada.
Preservar casos de domínio existentes e registrar sua cobertura como obrigação
da extração, com expectativas explícitas; não copiar outro motor como oráculo.

## 4. Implementação Mínima

Entregar schemas, testes contratuais, inventário de movimentação, especificação
e decisão do empacotamento. Definir a preparação autorizada dos ambientes para
a fase 02; comandos de gate não instalam ferramentas silenciosamente.
Não modificar o formato do acervo para facilitar a extração.

## 5. Quality Gate

No repositório de dados:

```sh
.venv/bin/python -m tools.testing --pattern test_validator_contract.py
mise run check
```

Exigir contratos verificáveis, limites fechados e inventário completo. Cumprir os
[gates comuns](contracts.md#restrições-e-gates-comuns) e registrar estado real das
dependências, sem marcar o pacote como disponível. Próxima: [02](02-extract-validator.md).
