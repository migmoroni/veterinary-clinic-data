# 09f — Taxonomias Compartilhadas

Depende de 09e. Contrato: [composição](../../source-composition.md).
Decisão: [ADR 017](adr/017-shared-taxonomies.md).

## Invariantes E Fronteiras

Uma base de taxonomias e um editorial por execução, IDs globais sem sobrescrita,
leitura direta, páginas/mídias locais e limites de segurança para a composição.
Os perfis e as relações mantêm seu significado. A topologia e o grafo de
dependências estão no contrato. Rails/app e geração de produção ficam fora desta fase.

## Especificação → Contrato

Registrar topologia, seleção de fontes, origem dos caminhos, papel dos perfis,
registro único de seções e fechamento de publicação. A decisão do usuário
seleciona integralmente as taxonomias completas de knowledge-test como oficiais
compartilhadas; as cópias de knowledge são descartadas.
Validar os schemas existentes antes de implementar.

## Testes → Implementação Mínima

Provar referências entre fontes, isolamento dos editoriais, colisão de IDs,
papéis de diretórios, falta de raiz, symlinks, limites globais, publicação e
inventários de mídia. Ajustar fixtures e exemplos ao contrato atual.
Mover as taxonomias escolhidas, preservando bytes, IDs e recursos; adaptar
validação, corpus, editor e guias. Não criar conversores permanentes, corpus
intermediário, fallbacks, supressões de lint ou testes ignorados.

## Quality Gate

```sh
.venv/bin/python -m tools.schemas
.venv/bin/python -m tools.testing --pattern test_composition.py
.venv/bin/python -m tools.gates
.venv/bin/python -m tools.corpus corpus
.venv/bin/python -m tools.corpus publication
git diff --check
```

Auditar fingerprints das taxonomias escolhidas e objetos preservados. Executar
validate-workspace após os testes específicos e registrar resultados em
validation-09f.md. Atualizar state, índice e fase 10 para a leitura composta.
