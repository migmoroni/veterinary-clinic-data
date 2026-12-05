# P04 — Documentos, Mídias E Pacotes Completos

Estado: pendente. Dependência: [P03](03-duckdb-build.md).
Ler [state](state.md), [contratos](contracts.md) e [artefatos](../../knowledge-artifact-contract.md).

## 1. Especificação

Gerar pacotes de consumo completos: SQLite localizado, documentos preparados,
objetos de mídia e manifesto. Objetos editoriais e classificações descritivas
possuem páginas, fontes, seções, referências e direitos preservados.

## 2. Contrato/Schema

Fechar renderização com o parser Python já usado pelo motor, proteção da saída,
links de entidade/fonte/seção e referências aos objetos locais. HTML autoral
segue a semântica literal do contrato; não executar embeds ou resolver recursos
remotos durante o build. Não criar outro parser ou outro validador editorial.

Separar identidade editorial de recurso/variante e identidade dos bytes.
Conservar locale, uso, MIME, fontes, autoria, direitos, alt e legendas conforme
o contrato. Copiar/verificar arquivos em fluxo; deduplicar por hash sem perder
descritores. Preservar licença de cada origem, sem uma licença única inventada.

Fechar pacote completo por manifesto canônico e inventário verificável. Staging
e `ready` compartilham filesystem; só o conjunto íntegro é movido para o destino
imutável. Objetos referenciados precisam estar disponíveis no conjunto entregue.
O hub poderá copiar/deduplicar seus bytes ao receber, sem consultar a autoria.

## 3. Teste

Cobrir páginas taxonômicas, todos os perfis com conteúdo, múltiplas seções,
variantes e locales, fontes/atribuições e resolução de referências no catálogo.
Conferir HTML seguro e compatível com o renderer do app por fixtures públicas.
Mídias sintéticas cobrem bytes corrompidos, extensão/MIME, alt e caminhos inválidos.

Interromper em cada fechamento, inclusive no último locale/objeto. Uma saída
parcial permanece indisponível; pacotes concluídos não são sobrescritos.
Conferir SHA-256 físicos, digest lógico, inventário exaustivo e fonte inalterada.

## 4. Implementação Mínima

Adicionar preparação editorial em `content` e armazenamento de objetos/
fechamento do manifesto em `artifacts`, coordenados por `application`.
Nenhum JSONL ou catálogo normalizado é persistido
como entrada de DuckDB. Preparar fixtures completas de artefatos, independentes
do acervo real, para os verificadores Ruby/Rust. Adicionar o gate correspondente.

## 5. Quality Gate

```sh
mise run check:producer-artifacts
```

Gerar o pacote completo pelo processo instalado e verificar conteúdo, arquivos,
direitos e falhas. Completar os [gates comuns](contracts.md#disciplina-e-gates-comuns).
Próxima: [P05](05-corpora-and-scale.md).
