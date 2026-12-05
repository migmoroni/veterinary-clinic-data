# P05 — Acervos, Idiomas E Escala Do Produtor

Estado: pendente. Dependência: [P04](04-editorial-and-packages.md).
Ler [state](state.md) e [contratos](contracts.md).

## 1. Especificação

Comprovar produção completa usando separadamente os editoriais oficial e de
teste sob `data/`, sempre com `data/knowledge-taxonomies/`. O corpus de teste cobre o
contrato inteiro; o oficial permanece incompleto e usa seleção publicável explícita.

## 2. Contrato/Schema

Idiomas: `pt-BR`, `pt-PT`, `gn-PY`, `en-US`, `es-ES`, `fr-FR`, sem fallback.
Fixar matriz de cobertura e métricas antes de medir: hardware, versões, tempo,
RSS agregado do produtor/filhos, disco, contagens, hashes e duração de cada etapa.

O cenário de dados/textos tem pelo menos 1 GiB e 50 mil entidades, respeitando
100 mil entidades e os limites por arquivo. Outro cenário tem pelo menos 1 GiB
de mídia e dois mil arquivos pequenos. Rodar um e seis locales. DuckDB tem
512 MiB e o conjunto produtor/filhos teto de 1 GiB RSS. Fixar os demais budgets
antes do ensaio; contabilizar snapshot, spill, staging, objetos e saída.

## 3. Teste

Executar a CLI instalada sem Rails; confrontar todos os campos/joins, páginas,
mídias, direitos e locales com os originais. Exercitar campo opcional ausente,
rascunho fora da seleção e seleção inválida, sem modificar os acervos.
Criar volumes sintéticos fora do Git no formato autoral real.

Falha no sexto locale não disponibiliza pacote parcial. Mudar texto localizado,
fato neutro ou mídia altera somente as unidades cabíveis. Provar limites,
encerramento de filhos, recuperação, repetição e limpeza dos próprios temporários.
Teste de leitura isolada ou medição de apenas DuckDB não aprova o produtor inteiro.

## 4. Implementação Mínima

Completar projeções, índices, processamento em lotes e instrumentação com os
mesmos caminhos operacionais. Acrescentar gates que geram suas fixtures e
recusam volumes menores ou testes ignorados. Não preencher o acervo oficial
com exemplos nem editar dados para acomodar uma deficiência do produtor.

## 5. Quality Gate

```sh
mise run check:producer-corpus
mise run check:producer-scale
```

Registrar relatório reproduzível com limites, contagens, versões e hashes.
Excesso de budget é falha e exige diagnóstico, não reajuste automático.
Completar os [gates comuns](contracts.md#disciplina-e-gates-comuns).
Próxima: [P06](06-incremental-format.md).
