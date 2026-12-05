# Fase 03 — Entrega Versionada Para O Hub

Escopo concluído: pacote de validação. Sua ampliação para produção e a fronteira
com o hub seguem o [plano do produtor](../knowledge-producer/README.md).

Estado: concluída. Aceite: [validação 03](validation-03.md). Dependência:
[02](02-extract-validator.md) aprovada na [validação 02](validation-02.md).

## 1. Especificação

Entregar o pacote e suas dependências verificáveis para uso local e composição do produtor.
A autoria e o produtor usam a mesma implementação; o destino instala uma versão
específica sem acessar o checkout dos dados em runtime.

## 2. Contrato/Schema

Fixar wheel, versão, commit de origem, SHA-256, digest normativo, protocolo,
inventário e requisitos de Python/plataforma. O descritor identifica os artefatos
necessários e seus hashes. Incluir casos sintéticos de conformidade e resultados
esperados como material de teste separado, nunca dentro do pacote de runtime.

Preparar uma pasta de entrega local fora das raízes autorais. Documentar como o
consumidor Python verifica, instala e fixa a dependência e os wheels de terceiros aprovados.
Instalação usa arquivos locais e hashes, sem resolver versões na rede. Artefatos
gerados não são commitados como código; origem, locks e evidências são registrados.

Fechar um comando reproduzível que construa o wheel em diretórios temporários
distintos com o mesmo código, dependências e ambiente controlado. Se um artefato
de entrega identifica um commit, os bytes precisam corresponder a esse código.
Ensaios de checkout modificado são identificados e não recebem proveniência falsa.

A tarefa `package:delivery` recebe os artefatos já preparados e escreve
`.work/package/delivery/`: descritor `delivery.json`, `runtime.txt`, `wheels/`
e `conformance.zip`. Não constrói banco, não instala e não acessa a rede.
`check:distribution` confere os arquivos, a origem do código e as instalações
preparadas. O ambiente de aceite dessa entrega é `.work/validator-acceptance/`.

O corpus separado tem `cases.json` conforme
[validator-conformance.schema.json](../../../tests/contracts/validator-conformance.schema.json),
fontes sintéticas e `verify.py`. Cada caso fixa modo, seleção/idioma quando
aplicável, exit code e report completo esperado. A prova usa API e CLI do pacote
instalado, sem importar ferramentas ou regras do checkout. Casos válidos cobrem
os 13 perfis e seis idiomas; casos negativos fixam JSON malformado, versão de
perfil, referência ausente e código Python indevido na fonte. O descritor aprovado fornece a identidade esperada.

## 3. Teste

Criar `tests/test_validator_distribution.py` e a tarefa `check:distribution`.
Exigir dois builds equivalentes e comparar hashes; inspecionar inventário e excluir
conteúdo autoral. Em ambiente preparado somente com os artefatos da entrega,
executar fixtures copiadas para outra pasta sem acesso ao checkout de origem.

Provar pacote ausente, wheel alterado, identidade/digest incompatíveis, recurso
contratual ausente, versão de perfil não aceita e tentativa de obter código da
fonte. A chamada válida devolve os mesmos diagnósticos das provas de autoria.

Executar composição oficial em autoria e seleção publicável, e composição de
teste nos seis locales, em cópias temporárias quando o ensaio requer isolamento.
Editar conteúdo permitido não muda versão/hash do pacote. Mudança em regra exige
novo artefato mesmo quando os schemas normativos não mudam.

Reutilizar o ensaio de escala dos dados com o pacote instalado. Medir tempo/RSS e
streaming nos cenários completos já fixados; não elevar budgets nem reduzir a
entrada para acomodar a extração. Essa prova valida o motor, não o produtor completo.

## 4. Implementação Mínima

Concluir comandos de build/entrega, metadados, dependências fixadas, documentação
e casos de conformidade. Usar ferramentas de empacotamento aprovadas e os runners
existentes; não criar registry, novo serviço ou segundo pipeline de produção.

Atualizar `docs/validator-package.md`, contrato de entrada e handoff com referências
ao pacote e à matriz de responsabilidades. Atualizar o state dos dois planos:
próxima execução é [P01 do produtor](../knowledge-producer/01-producer-contract.md).
Captura/build pertencem ao produtor; a retirada das regras autorais do hub
pertence a H03. Os aceites são próprios; não anunciar essas capacidades aqui.

## 5. Quality Gate

No repositório de dados, com ambientes e dependências previamente preparados:

```sh
mise run check:distribution
mise run check
mise run check:publication
mise run check:scale
mise run check:handoff
```

O gate falha se a entrega ou algum teste estiver ausente. Cumprir os
[gates comuns](contracts.md#restrições-e-gates-comuns), registrar artefatos, hashes,
reprodução isolada, escala e limitações. A evolução segue P01 do produtor.
