# P03 — Projeção DuckDB E Catálogo SQLite

Estado: pendente. Dependência: [P02](02-source-snapshot.md).
Ler [state](state.md), [contratos](contracts.md) e [SQLite](../../knowledge-sqlite-contract.md).

## 1. Especificação

Construir o catálogo dos 13 perfis usando o snapshot e a seleção validados.
O primeiro corte usa `data/knowledge-test/` e `data/knowledge-taxonomies/`
em `pt-BR` e `en-US`.
SQLite é o artefato de consumo; DuckDB permanece ferramenta do produtor.

## 2. Contrato/Schema

Definir projeções tipadas de todos os campos/arestas da matriz e suas consultas.
DuckDB lê listas de `_entity.json` originais em lotes; Python/sqlite3 escreve
no DDL canônico por parâmetros e transações. Números seguem coeficiente/expoente
exatos, inclusive acima de 2^53 e com frações extensas. NULL/ausência, unidades,
ordem de templates e chaves locais qualificadas preservam a fonte.

Fixar orçamento, ordem canônica, digest lógico, metadados e relatório físico.
Reabrir cada banco após fechar e verificar DDL, integridade, FKs e digest.
Desabilitar instalação/carregamento automático de extensões e acesso à rede.
Dados editoriais declarados atravessam este corte; P04 fecha sua cobertura e
os bytes externos antes de aceitar pacotes para distribuição.

## 3. Teste

Confrontar campos, valores e joins com fontes originais e casos de conformidade.
Cobrir Unicode, decimais extremos, referências compostas, arrays ordenados,
campos opcionais, seleção incompleta e taxonomias descritivas de múltiplos pais.
Reordenar arquivos/chaves preserva digest; mudar somente uma tradução preserva
o digest do outro locale. Conferir restrições por inserções negativas nativas.

Executar pela CLI real instalada, com DuckDB/sqlite3 reais e sem código do hub.
Injetar falha de escrita/disco, cancelamento e erro na última transação: nenhum
SQLite parcial é anunciado como pacote completo.

## 4. Implementação Mínima

Implementar as projeções declarativas nos respectivos domínios e execução/
escrita/verificação em `storage`, coordenadas por `application`. Aproveitar
helpers/provas aplicáveis; drivers não entram nos módulos de domínio.
Remover caminhos de teste ou SQL substituídos dentro do escopo.
Não produzir corpus intermediário nem manter um segundo gerador nas ferramentas.
Adicionar `check:producer-build` com testemunhos de todos os perfis e números.

## 5. Quality Gate

```sh
mise run check:producer-build
```

Exigir catálogo real, confronto integral da matriz, integridade e determinismo.
Completar os [gates comuns](contracts.md#disciplina-e-gates-comuns).
Próxima: [P04](04-editorial-and-packages.md).
