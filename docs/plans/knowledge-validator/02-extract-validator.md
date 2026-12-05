# Fase 02 — Extração E Uso Único Na Autoria

Escopo concluído: pacote de validação. Sua ampliação para produção e a fronteira
com o hub seguem o [plano do produtor](../knowledge-producer/README.md).

Estado: concluída. Aceite: [validação 02](validation-02.md). Dependência:
[01](01-package-contract.md) aprovada e ambientes preparados após autorização.

## 1. Especificação

Transformar as regras existentes no pacote instalável e adaptar todos os seus
consumidores no repositório de dados. A execução recebe uma fonte externa; o
diretório do código, os acervos do autor e o diretório corrente não são dependências.

## 2. Contrato/Schema

Aplicar a topologia de [contracts.md](contracts.md#topologia-alvo): código e
schemas normativos têm um único local canônico dentro de `src/vet_knowledge`.
O wheel inclui todos os recursos necessários e preserva refs locais. Registro de
seções e arquivos de conteúdo pertencem à composição recebida pelo chamador.

Implementar as interfaces aprovadas, com diagnósticos e limites equivalentes
para autoria local e chamada por stdin. Atualizar imports, tarefas mise, editor,
tipagem, documentação, testes, provas SQL e lock/handoff dos caminhos contratuais.
`tools/` retém apenas ferramentas do repositório, dependentes do pacote.

## 3. Teste

Criar `tests/test_validator_package.py`. Construir com o backend aprovado e, após
preparação autorizada, testar a instalação regular em ambiente temporário. Executar
fora do checkout com `-I -B`, sem rede e sem `PYTHONPATH`, contra fixtures em outra
pasta. Inspecionar os imports e o conteúdo do wheel: fonte, testes e mídia ausentes.

Cobrir os 13 perfis, refs locais, regras entre entidades, incompletude autoral,
publicação por idioma, Markdown literal, recursos, mídia em fluxo e erros seguros.
Exigir igualdade de resultado da API e das duas interfaces da CLI, incluindo
códigos e localização. Exercitar troca válida do registro de seções sem rebuild
do pacote, e recusar tentativa de carregar regras/código a partir da fonte.

Rodar a suíte existente com imports atuais, sem reduzir os casos por domínio.
Fixtures de teste continuam isoladas do registro de produção. As provas DuckDB
recebem os originais; não usar saída normalizada do validador como entrada.

## 4. Implementação Mínima

Mover e ajustar a implementação, configurar o pacote e adaptar todos os
consumidores do inventário. Remover módulos e caminhos substituídos sem reexports.
Implementar carregamento de recursos e entrypoint; manter as regras no núcleo.
Atualizar `tools.gates` para Ruff, formatação, mypy e testes incluírem `src/`.

Adicionar tarefas explícitas `package:build` e `check:package`. A primeira constrói
sem buscar dependências; a segunda usa artefato/ambiente preparados, confere sua
identidade e executa testes. Nenhuma tarefa de validação instala ou atualiza o motor.

## 5. Quality Gate

No repositório de dados, com as ferramentas de build preparadas:

```sh
mise run package:build
```

Preparar explicitamente o ambiente de aceite com esse artefato e suas dependências,
após o checkpoint de instalação. Então executar:

```sh
mise run check:package
mise run check
mise run check:publication
mise run check:duckdb
mise run check:handoff
```

Os novos comandos devem existir, executar provas reais e recusar artefatos
desatualizados. Registrar cobertura, imports, composição do wheel e resultados;
cumprir os [gates comuns](contracts.md#restrições-e-gates-comuns).
Próxima: [03](03-release-and-handoff.md).
