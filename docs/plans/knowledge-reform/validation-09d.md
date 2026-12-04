# Validação 09d — Taxonomias De Substâncias

Data: 2026-12-03. Estado: PASS nos gates técnicos exigidos.

## Resultado Implementado

- MeSH 2026: 589 conceitos, incluindo a subárvore Pharmacologic Actions e
  ancestrais; ChEBI 257: 223 classes químicas/papéis e seus ancestrais.
- Cada conceito tem manifesto e página em sua taxonomia. MeSH preserva
  broaderIds; ChEBI diferencia parentIds (is_a) e roleIds (has_role).
- Substâncias mantêm seus IDs e apontam aos conceitos em classifications,
  com relation e fonte da atribuição. Os nomes/códigos da fonte foram conferidos;
  os objetos moleculares não são duplicados como conceitos classificatórios.
- 148 conceitos MeSH e 78 ChEBI têm múltiplos pais; a organização física alcança
  12 níveis. A validação de ciclos também foi exercitada com 2.200 níveis,
  sem recursão Python.
- 54 schemas; os perfis novos são substance.mesh-class e substance.chebi-class.
  Nenhuma dependência foi acrescentada. A validação funciona offline.

## Acervos E Prontidão

| Fonte | Entidades | Documentos | Resultado |
| --- | ---: | ---: | --- |
| knowledge | 1.419 | 825 | Autoria PASS; páginas em rascunho |
| knowledge-test | 971 | 5.244 | Publicação integral PASS nos seis locales |
| Seleção oficial | 94 | — | Publicação PASS nos seis locales |

As 812 páginas novas do acervo oficial preservam as definições de origem em
inglês, em draft. Sua tradução e revisão editorial não são simuladas para
aprovar publicação. A leitura integral de prontidão do oficial continua registrando
pendências. O teste usa nomes canônicos e definições de origem nos exemplos por
locale; não representa tradução oficial nem validação clínica.

MeSH foi conferido nos arquivos desc2026.gz e pa2026.xml; os checksums estão no
[contrato](../../substance-taxonomies.md). ChEBI foi consultado em EMBL-EBI/OLS,
com edição 257 confirmada antes e depois da coleta. Os créditos da NLM estão
nos próprios metadados; fontes ChEBI declaram CC BY 4.0. A fase 10 exige preservar
edição, proveniência e atribuições na leitura/exportação.

## Gates Dos Dados

| Comando | Estado | Evidência |
| --- | --- | --- |
| mise run schemas:check | PASS | 54 schemas e referências locais |
| mise run check:substance-taxonomies | PASS | 28 testes de relações, edição, identidade, idiomas, páginas, ciclos e testemunhos oficiais |
| mise run check:substances | PASS | 36 testes de substâncias e consumidores |
| mise run check | PASS | 477 testes, dependências, Ruff, formato, mypy strict em 34 arquivos e diff |
| mise run check:corpus | PASS | As duas fontes íntegras, inclusive após completar créditos NLM |
| mise run check:publication | PASS | Teste integral e seleção oficial nos seis locales |

O gate de publicação também é executado na suíte completa, após o ajuste final
dos schemas de código/edição. Códigos e edições recusam quebras de linha; ChEBI
exige uma edição numérica fixa. Autoria incompleta e ausência de classificação
continuam permitidas, sem aceitar referências inválidas quando declaradas.

## Skill validate-workspace

Executada depois dos testes específicos, a partir de veterinary-clinic.
Node 22.21.1 via instalação local NVM, pnpm 11.22.0, Rust/Cargo 1.95.0;
Ruby 4.0.10, Rails 8.1.4.1, RubyGems/Bundler 4.0.20 via mise.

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
| `mise exec -- ruby -e (descoberta explícita de test/**/*_test.rb; execução de todos os arquivos)` | PASS |
| `mise exec -- bin/rails zeitwerk:check` | PASS |
| `mise exec -- bin/jobs check` | PASS |
| `mise exec -- bin/rubocop` | PASS |

Vitest: 211 testes. Rust: 40 testes. Rails: 112 testes, 5.451 assertions,
zero falhas, erros ou skips. RuboCop, Zeitwerk e Solid Queue também aprovados.

Rails usou fonte vazia, estado e banco temporários, com tokens aleatórios não
impressos, Bundler frozen e instalação automática desativada. A raiz temporária
foi removida ao encerrar. Nenhum banco ou credencial da operação foi utilizado.

O git status do aplicativo estava limpo antes e depois. No repositório de dados,
as alterações pertencem à implementação autorizada; logs e caches ficam ignorados
em .work/evidence/substance-taxonomies/. A auditoria adicional dos arquivos de
texto novos/modificados não encontrou whitespace final.

## Handoff

[Contrato](../../substance-taxonomies.md),
[modelo de autoria](../../../authoring/models/substance-classification.md),
[ADR 015](adr/015-substance-taxonomies.md) e [fase 10](10-scale-and-handoff.md).
A validação geral verifica a saúde atual do workspace; a adaptação do consumidor
Rails/DuckDB e do app ao contrato reformado permanece na etapa de entrega.
