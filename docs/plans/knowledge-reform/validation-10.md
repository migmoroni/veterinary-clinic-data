# Validação 10 — Leitura Direta, Escala E Handoff

Status: PASS. A fase 10 e o plano knowledge-reform estão concluídos.
Verificação em 2026-12-04.

## Leitura E Entrega

DuckDB 2.0.1 lê os `_entity.json` originais da base compartilhada com um editorial.
As duas composições foram verificadas separadamente: 3.598 entidades oficiais e
3.148 de teste. Os 14 perfis e todos os campos de domínio têm testemunhos entre
as fontes e os exemplos de produção. O gate verificou 13 composições/exemplos,
incluindo o exemplo editorial multimídia e a fixture regulatória sintética.

Tipos explícitos, comparação integral de valores e joins internos preservam
campos, relações e IDs. Não existe corpus intermediário. Markdown e mídia ficam
junto dos proprietários, inclusive na taxonomia; hashes em fluxo registram sua
origem. Alterações observadas desde o início da validação até o final da leitura
falham. Symlinks, colisões, dados inválidos e perda de projeção são rejeitados.

Os testemunhos SQL de knowledge-test comprovaram cinco cadeias de raças até
ancestrais científicos, uma aresta MeSH entre domínios, nove vínculos de produto
com substância, dois de protocolo com produto e 19 de conceito regulatório com
autoridade. A revisão de DX exercitou criação, referência, tradução, mídia,
movimentação de pasta e correção de erro sem inventário global manual.

O [contrato de entrega](../../knowledge-source-contract.md) reúne perfis, versões,
matriz de IDs/referências, idiomas, proveniência, limites e responsabilidades
do consumidor. O [lock](../../../tests/reading/source.lock.json) fixa os hashes
dos schemas e artefatos. O gate de handoff verifica hashes, cobertura e links.

## Escala

Orçamento fixado antes dos ensaios: [budget.json](../../../tests/scale/budget.json).
Hardware registrado: Intel Core i5-12450H, 31 GiB de RAM, filesystem local NVMe,
Linux x86_64. Cada processo usa medição independente de RSS e tempo; DuckDB usa
duas threads, lotes de 64 e memory_limit de 512 MiB. O máximo permitido por
processo é 1,5 GiB RSS e os temporários têm limite de 4 GiB.

- Metadados: 53,148 entidades, 600,772,498 bytes de
  JSON (572.94 MiB), 14 perfis e 110,900 referências
  verificadas em SQL.
- Mídia: 1,074,993,684 bytes (1.0012 GiB),
  um WAV grande e dois mil PDFs pequenos adicionais; a leitura conferiu
  2,004 arquivos pequenos, contando os quatro controles existentes.

| Cenário / processo | Tempo | Pico RSS | Estado |
| --- | --- | --- | --- |
| metadata / generation | 46.867 s | 114.77 MiB | PASS |
| metadata / validation | 203.781 s | 177.20 MiB | PASS |
| metadata / reading | 315.640 s | 504.98 MiB | PASS |
| media / generation | 8.460 s | 77.89 MiB | PASS |
| media / validation | 51.755 s | 71.97 MiB | PASS |
| media / reading | 66.388 s | 417.30 MiB | PASS |

O ensaio manteve todos os volumes exigidos, sem elevar os orçamentos para obter
aprovação. Zero bytes temporários foram observados após as consultas; o limite
do DuckDB permanece imposto. Os contadores readSyscallBytes/storageReadBytes e
os volumes lógicos estão no relatório, distinguindo leitura do cache do sistema
de I/O físico. Os tempos são medições desta máquina, sem promessa para uma VPS.
As fixtures grandes foram removidas; os relatórios permanecem em `.work/`.

## Gates Dos Dados

| Comando | Estado | Resultado |
| --- | --- | --- |
| `mise run check` | PASS | pip check, 58 schemas, Ruff, formatação, mypy estrito e 575 testes |
| `mise run knowledge:check -- --root knowledge --mode authoring` | PASS | Integridade oficial comprovada também pelo gate de publicação e leitor |
| `mise run check:publication` | PASS | Seleção oficial de 93 e composição de teste de 3.148 nos seis locales |
| `mise run check:duckdb` | PASS | Fontes originais, tipos, valores, referências e exemplos dos 14 perfis |
| `mise run check:scale` | PASS | Seis processos medidos dentro dos limites |
| `mise run check:handoff` | PASS | Hashes, campos exercitados, testemunhos e links |

Os comandos das tarefas foram executados pelo Python fixado de `.venv/`,
conforme mise.toml. Os 13 testes específicos de leitura e os 13 descritivos
passaram; a suíte integral não tem casos ignorados ou falhas esperadas.
A primeira execução integral apontou seleções de teste sem a nova classificação
do exemplo life. As seleções e rótulos do vocabulário foram corrigidos;
o fechamento de publicação continua obrigatório e a suíte integral foi repetida.
O diagnóstico de prontidão do editorial oficial completo preserva suas lacunas;
a autoria incompleta continua válida e não representa publicação integral.

DuckDB foi adicionado somente às dependências de desenvolvimento do repositório
de dados, com autorização expressa, wheel oficial e SHA-256 fixado. Não foram
adicionados extras ou dependências ao app. Python 3.14.10 e DuckDB 2.0.1.

## Validate-workspace

Skill: `veterinary-clinic/.agents/skills/validate-workspace/SKILL.md`.
Node 22.21.1, pnpm 11.22.0, Rust/Cargo 1.95.0, mise 2026.11.15, Ruby 4.0.10,
Rails 8.1.4.1 e RubyGems/Bundler 4.0.20. Comandos separados e em sequência.
Rails usou fonte vazia, estado e banco temporários, credenciais efêmeras e Solid
Queue real; a área temporária foi removida ao encerrar.

| Comando | Estado |
| --- | --- |
| `git diff --check` | PASS |
| `pnpm check` | PASS |
| `pnpm test:run` | PASS |
| `pnpm build` | PASS |
| `cargo fmt --all -- --check` | PASS |
| `cargo check --workspace --all-targets` | PASS |
| `cargo clippy --workspace --all-targets -- -D warnings` | PASS |
| `cargo test --workspace --all-targets` | PASS |
| `mise exec -- bundle check` | PASS |
| `mise exec -- bin/rails hub:db:init` | PASS |
| `mise exec -- ruby -e 'tests = Dir["test/**/*_test.rb"].sort; abort "Nenhum teste Rails encontrado" if tests.empty?; exec("bin/rails", "test", *tests)'` | PASS |
| `mise exec -- bin/rails zeitwerk:check` | PASS |
| `mise exec -- bin/jobs check` | PASS |
| `mise exec -- bin/rubocop` | PASS |

Resultados: 211 testes Vitest, 40 Rust e 112 Rails (7220 assertions),
sem falhas ou casos ignorados. Svelte check sem erros ou avisos. O status Git
de veterinary-clinic ficou vazio antes e depois; as alterações pertencem ao
repositório de dados.

Evidências: `.work/evidence/phase10/` contém versões, hardware, leitura, escala,
publicação, handoff, testes específicos, gate integral, links e logs workspace.
O relatório de escala reproduzível também fica em `.work/scale/report.json`.

## Próxima Fronteira

Revisar os planos de knowledge-server em veterinary-clinic com base no contrato
entregue. Esta fase não gera o SQLite de produção nem adapta Rails ou o app.
O handoff exige captura consistente das duas fontes, projeção SQLite, publicação,
atualizações, mídia e consumo por idioma. Inclui a política para referências a
catálogos retirados e a independência das instâncias locais dos moldes clinical.
O aplicativo obtém knowledge após a instalação, sem catálogo inicial embarcado.
