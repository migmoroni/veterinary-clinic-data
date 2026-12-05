# P06 — Pacotes Incrementais

Estado: pendente. Dependência: [P05](05-corpora-and-scale.md).
Ler [state](state.md), [contratos](contracts.md) e [artefatos](../../knowledge-artifact-contract.md).

## 1. Especificação

O produtor gera snapshots e deltas entre artefatos completos e verificados.
O hub registra/distribui esses resultados; solicitações dos clientes não
iniciam builds, geração de patches ou catálogos personalizados.

## 2. Contrato/Schema

Comparar um codec binário mantido com SQLite Session, verificando suas
restrições contra o DDL real, inclusive `WITHOUT ROWID`. Pesquisar somente
fontes primárias, fechar dependências/versões/licenças e obter autorização
antes de instalar. A feature `session` existente no engine não escolhe o codec.

Fechar schema do delta, base/destino exatos, locale, formato, hashes e prova de
integridade final. Distinguir identidade lógica e bytes físicos. Primeira
obtenção, schema incompatível, base fora da janela e delta maior usam snapshot
compatível. Não acrescentar migrations ou codecs paralelos em produção.

Definir retirada de registros/arestas, objetos novos e conservação de fontes,
licenças e referências. Retenção no hub preserva todas as dependências de uma
rota publicada. O produtor recebe bases por arquivos verificados do operador,
sem consultar o banco operacional do hub.

## 3. Teste

Gerar A/B/C pelo produtor real: sem alteração, 0,1% de linhas alteradas,
tradução, fato neutro, página taxonômica, mídia, retirada e reorganização física.
Aplicar pelo decoder real que será usado no consumidor nativo; um teste só no
gerador não dá aceite. Preparar o harness nativo no monorepo quando necessário,
sem implementar ainda o fluxo de atualização do app.

Medir bytes sob a mesma compressão, RSS, tempo e disco. Para alteração pequena,
delta menor que 25% do snapshot e aplicação até 512 MiB RSS no cenário de 1 GiB.
Rejeitar base errada, corrupção, formato/schema/locale incompatível e excesso
de tamanho; conferir resultado final e ausência de retransmissão de mídia igual.

## 4. Implementação Mínima

Registrar ADR e medições da escolha, manter um codec e remover o experimento
alternativo. Implementar deltas em `artifacts`, coordenados por `application`,
com bases/destinos no manifesto; operações SQLite usam a API de `storage`.
Entregar casos positivos/negativos ao hub e app. Não criar
serviço, fila própria ou dependência do Rails para construir atualizações.

## 5. Quality Gate

```sh
mise run check:producer-delta
```

O gate executa o decoder nativo real preparado, falhando se faltar. Registrar
hashes e métricas A/B/C; completar os [gates comuns](contracts.md#disciplina-e-gates-comuns).
Próxima: [P07](07-container-and-delivery.md).
