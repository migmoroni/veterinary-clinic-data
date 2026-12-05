# ADR 003 — Fonte Direta E Fronteira Com Os Consumidores

Status: fonte entregue; produção e distribuição têm planos próprios.

## Decisão

Preservar unidades editoriais e ler JSON original no DuckDB com tipos explícitos.
JSON, Markdown e mídias pertencem aos dados, fora do Git do app. Não produzir
corpus intermediário para preparar a leitura. Ferramentas locais validam autoria
e provam leitura/escala, com contratos, fixtures e evidências no handoff.

O [produtor completo](../../knowledge-producer/README.md) mantém captura,
validação, DuckDB, SQLite, editorial/mídia e pacotes no repositório dos dados.
O hub recebe e distribui artefatos prontos. O app é buildado sem catálogo e
obtém o conteúdo compatível depois de instalar, com uso offline.

## Consequências

Autoria e geração funcionam sem Rails. O ensaio de leitura da reforma não
aprova construção de pacotes, recebimento ou integração no app. Cada plano
tem seus gates de integridade, compatibilidade, atualização e escala.

Provas da fonte: [fase 10](../10-scale-and-handoff.md).
