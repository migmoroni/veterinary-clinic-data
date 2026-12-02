# Validação Da Fase 07

Data: 2026-12-02. Gates dos dados: **PASS**. Skill `validate-workspace`:
**PASS**, com os 14 comandos aprovados. Fase 07 concluída.

## Gates Dos Dados

| Comando | Resultado | Evidência |
| --- | --- | --- |
| `mise run schemas:check` | PASS | 44 schemas, referências e registros locais |
| `mise run check:editorial` | PASS | 68 testes específicos |
| `mise run check` | PASS | pip check, schemas, Ruff, formato, mypy estrito, 331 testes e diff |

Schemas e fixtures foram validados antes da implementação. A primeira execução
sem a lógica registrou falhas; a revisão ampliou os casos de mídia, arquivos,
registro e publicação. O exemplo completo passa no contrato de produção nos
seis locales. Nenhuma dependência foi adicionada.

## Identidade, Publicação E Proveniência

`editorial.documents` declara documentos por locale, ID estável e revisão.
Seções usam CommonMark `## [Título](#sectionKey)`, sem dependência de posição,
título traduzido ou HTML. O registro local fecha regras e títulos por perfil.
Reordenar seções e traduzir títulos preserva identidade. H3–H6 são subtítulos.
Autoria pode estar incompleta; publicação não usa fallback.

Fontes são descritas uma vez na entidade. Citações e `sectionSources` vinculam
cada fonte à seção; a bibliografia publicada precisa listar as fontes usadas.
Condição publicável exige descrição, referências, fonte associada à descrição,
fonte da definição e documento revisado. Metadados sozinhos continuam insuficientes.
Links `entity:` resolvem identidades e exigem seleção fechada na publicação.

O parser CommonMark verifica links inline/por referência, autolinks e imagens;
texto em código não produz vínculos. HTML é texto literal. Os testes recusam
esquemas proibidos, escapes de caminhos, recursos inexistentes, arquivos órfãos,
symlinks, FIFO, fontes quebradas, seções inválidas e duplicações de IDs.
O limite global de diagnósticos também inclui as verificações editoriais.
Regressão reproduz quatro aprovações indevidas de seção vazia antes da correção;
subtítulo, separador e código vazio não contam como conteúdo obrigatório.

## Mídias E Limites Da Prova

Recursos possuem IDs locais independentes de nome/hash, natureza, uso e variantes.
Um recurso é compartilhado ou possui variantes por locale. A publicação verifica
as variantes utilizadas, criadores, licença, alt/legenda no idioma solicitado.
Renomear mídia preserva sua identidade. Imagem, áudio, vídeo e documento têm
casos sintéticos; nenhuma ausência de mídia real é usada como prova de escala.

Bytes são lidos em blocos de 1 MiB; até 64 KiB de cabeçalho são retidos. São
verificados extensão, MIME, natureza e cabeçalho estrutural de PNG/JPEG/WebP,
WAVE/MP3, MP4 e PDF. Isso não é decodificação completa, scanner de conteúdo ativo
ou prova de reprodução; o exemplo de vídeo é uma fixture estrutural de cabeçalho.
O contrato não promete essas propriedades. Limites: 4 MiB por Markdown e 8 GiB
por mídia. A prova geral de volume/memória permanece na fase 10.

O inventário JSONL é saída técnica opcional fora da fonte, contendo identidade,
variante, tamanho e SHA-256. É publicado atomicamente somente com validação
aprovada; falha preserva a saída existente. Não é corpus intermediário nem
entrada do DuckDB. As leituras detectam mudanças durante o acesso.

Contrato: [editorial-contract.md](../../editorial-contract.md).
Decisão: [ADR 010](adr/010-editorial-identity.md).
Exemplo: [autoria editorial](../../../authoring/examples/editorial/README.md).

## Skill No Repositório Do App

Skill: `veterinary-clinic/.agents/skills/validate-workspace/SKILL.md`.
Execução sequencial com runtimes instalados, sem downloads. Rails usa fonte
vazia, estado, banco, cache e credenciais temporários; os testes mantêm Solid
Queue e processos reais. A raiz temporária é removida ao encerrar.

| Comando | Resultado |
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

Vitest: 211 testes. Rust: 40 testes. Rails: 112 runs, 5324 assertions,
0 failures, 0 errors, 0 skips. O ensaio de escala integra a suíte Rails;
a prova de escala da fonte reformada permanece na fase 10.
Versões conferidas: Node 22.21.1, pnpm 11.28.12, Rust/Cargo 1.95.0,
Ruby 4.0.10, RubyGems/Bundler 4.0.20 e Rails 8.1.4.1.
O status do app está vazio antes/depois; as ferramentas não alteram arquivos
rastreados. Logs locais em `.work/evidence/phase07/`.

## Integridade E Handoff

Os 720 arquivos ativos preservam seus SHA-256. O acervo é reformado na fase 09;
os planos knowledge-server e o consumo no Rails/app não mudam nesta fase. Não há migration, conversor, leitor
paralelo, download de mídia ou acervo intermediário. Próxima fase:
[08 — Protocolos](08-treatment-protocols.md).
