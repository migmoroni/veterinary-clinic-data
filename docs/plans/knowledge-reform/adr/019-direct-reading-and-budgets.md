# ADR 019 — Prova Direta E Orçamentos De Escala

DuckDB 2.0.1 lê os próprios `_entity.json` das duas fontes selecionadas. Cada
perfil tem uma projeção explícita e versionada em `tests/reading/types.json`;
JSON Schema e os verificadores atuais continuam decidindo validade semântica.
As consultas de verificação operam em tabelas temporárias internas, sem produzir
um corpus intermediário ou um SQLite. O ambiente dos dados tem suas próprias
dependências, sem importar o pipeline do servidor.

O leitor usa lotes de até 64 arquivos, duas threads e memory_limit de 512 MiB.
O orçamento prévio em `tests/scale/budget.json` exige 50 mil entidades e 500 MiB
de JSON, em cenário separado de 1 GiB de mídia com pelo menos dois mil arquivos
pequenos. RSS máximo de 1,5 GiB vale para cada processo medido. A medição usa
subprocessos separados, tempos máximos e espaço temporário limitado a 4 GiB.
O hardware, volumes efetivos e os resultados acompanham a evidência.

Arquivos são conferidos antes e depois da leitura. Alterações observadas,
colisões e entradas inválidas falham. Isso é prova do contrato; a captura
imutável de produção e sua atomicidade pertencem ao [produtor](../../knowledge-producer/README.md).

Hashes semânticos de cada manifesto e hashes dos seus documentos e recursos
permitem distinguir edição de objeto, tradução e mídia. Caminho físico e ordem
de chaves não definem identidade. Inventários são saídas técnicas descartáveis.
