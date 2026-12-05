# P02 — Captura Imutável E Validação Autônoma

Estado: pendente. Dependência: [P01](01-producer-contract.md).
Ler [state](state.md) e [contratos](contracts.md).

## 1. Especificação

O motor descobre e captura a composição escolhida sem Rails. A revisão contém
os arquivos originais necessários e permite validação/build offline, mesmo
depois que a fonte sincronizada mudar ou sair do local.

## 2. Contrato/Schema

Fechar raiz de entrada, editorial, workspace, revisão e inventário de arquivos.
A fonte é `data/` ou sua raiz sincronizada externa; licença é `LICENSE.md` nessa
raiz, seções estão em `knowledge-taxonomies/_standards/sections.json`.
Paths do inventário são relativos à composição, conforme [arquitetura](architecture.md).
Diretórios de fonte/estado/saída são externos, disjuntos e definidos pelo operador.
Incluir licença, registro de seções, ambas as raízes da composição e identidade
do motor. Não incluir o outro editorial ou diretórios proibidos na descoberta.

Validar a revisão em autoria e a seleção publicável por locale com a mesma API
Python do validador. Preservar diagnósticos autorais e distinguir falhas de
captura, limite, disco, timeout e cancelamento. Fixar budgets antes dos testes.
CLI e API usam uma implementação; a CLI é a entrada operacional inicial.

## 3. Teste

Executar o pacote instalado fora do checkout, sem Rails/rede, sobre fixtures
externas. Conferir bytes/hash antes/depois, duas raízes e seleção explícita.
Cobrir edição concorrente, repetição, falha no meio da cópia, SIGTERM, falta de
espaço, symlink/traversal, arquivos especiais, placeholder e mistura de editoriais.
Mover pastas mantendo IDs preserva a semântica; nenhum dado é inferido da árvore.
Rascunho válido fora da seleção é permitido; fechamento incompleto falha.

## 4. Implementação Mínima

Adicionar captura, inventário e revisão a `sources`; `application` coordena
workspace, validação e seleção pelas APIs públicas, respeitando o grafo de P01.
Aproveitar controles de filesystem pertinentes mediante transferência
ou implementação idiomática; não envolver o Rails para conservar seus serviços.
Fechar revisão por escrita/sincronização/rename no mesmo filesystem. Falha não
torna revisão parcial utilizável. Não reescrever os arquivos de autoria.
Adicionar `check:producer-snapshot` e preparar somente fixtures temporárias.

## 5. Quality Gate

```sh
mise run check:producer-snapshot
```

Exigir CLI/API reais, pacote instalado, casos de falha e comprovação de fonte
inalterada. Executar os [gates comuns](contracts.md#disciplina-e-gates-comuns).
Próxima: [P03](03-duckdb-build.md).
