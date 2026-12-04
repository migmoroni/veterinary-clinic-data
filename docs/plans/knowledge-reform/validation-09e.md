# Validação 09e — Regulação De Produtos

Data: 2026-12-03. Estado: PASS nos gates técnicos exigidos.

## Resultado Implementado

- O perfil catalog.regulatory-concept descreve 19 conceitos de fornecimento,
  controle especial, prescrição e restrição de uso, com sete organizações de
  referência. Conceitos possuem fontes, edição, código, cobertura e páginas.
- Produtos medicinais registram suas atribuições com jurisdição, autoridade,
  evidência, data de verificação e escopo de produto ou apresentações. Vigência
  e autorização local são opcionais quando conhecidas.
- Resumos de diferenças entre apresentações são distintos das condições diretas.
  A validação verifica dependências, ciclos, códigos, conflitos, datas, idiomas
  e compatibilidade com autorizações. Ausência não significa liberação.
- Substance mantém identidade, ciência, MeSH e ChEBI. Restrições comerciais
  pertencem a products, sem inferência automática a partir da composição.
- 56 schemas e 14 perfis registrados. Nenhuma dependência foi acrescentada.
  A fonte permanece JSON/Markdown, com leitura e validação locais.

## Acervos E Prontidão

| Fonte | Entidades | Documentos | Resultado |
| --- | ---: | ---: | --- |
| knowledge | 1.444 | 844 | Autoria PASS; documentos em draft |
| knowledge-test | 996 | 5.358 | Publicação integral PASS nos seis locales |
| Seleção oficial | 93 | — | Publicação PASS nos seis locales |

O oficial admite autoria incompleta. Os conceitos regulatórios têm páginas em
rascunho no idioma da referência; produtos oficiais não recebem atribuições
regulatórias presumidas. O relatório de prontidão do acervo oficial integral
continua apresentando pendências editoriais e não o considera publicável.

Quatro produtos de teste exercitam apresentações, jurisdições, vigência e vínculo
com autorização local. As fontes identificam expressamente os cenários como
demonstrativos. Revisão estrutural não certifica a situação jurídica de uma marca
nem fornece uma tradução oficial das referências.

## Gates Dos Dados

| Comando | Estado | Evidência |
| --- | --- | --- |
| mise run schemas:check | PASS | 56 schemas e referências locais |
| mise run check:product-regulatory | PASS | 39 testes de contrato, integridade, publicação e acervos |
| mise run check:catalog | PASS | 63 testes de catálogo e consumidores |
| mise run check:corpus | PASS | Autoria íntegra nos dois acervos |
| mise run check:publication | PASS | Teste integral e seleção oficial nos seis locales |
| mise run check | PASS | 516 testes, pip check, Ruff, formato, mypy strict em 36 arquivos e diff |

O ajuste final do cenário demonstrativo da vacina foi seguido pelos 39 testes
regulatórios e pelo gate de publicação, que também verifica a autoria dos dois
acervos. Não há testes ignorados nem instalação de dependências.

## Skill validate-workspace

Executada depois dos testes específicos, a partir de veterinary-clinic.
Node 22.21.1 via instalação local NVM, pnpm 11.22.0, Rust/Cargo 1.95.0;
mise 2026.11.15, Ruby 4.0.10, Rails 8.1.4.1, RubyGems/Bundler 4.0.20.
As versões Ruby/Rails/Bundler correspondem ao mise.toml, Gemfile e lockfile.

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

Vitest: 211 testes. Rust: 40 testes. Rails: 112 testes,
5512 assertions, zero falhas, erros ou skips. RuboCop, Zeitwerk e
Solid Queue também aprovados.

Rails usou fonte vazia, estado e banco temporários, tokens aleatórios não
impressos, Bundler frozen e instalação automática desativada. A raiz temporária
foi removida ao encerrar. Nenhum banco ou credencial da operação foi utilizado.

O git status do aplicativo estava limpo antes e depois. As alterações existentes
no repositório de dados foram preservadas; os arquivos desta implementação
pertencem ao escopo autorizado. Logs e caches ficam ignorados em
.work/evidence/product-regulatory/.

## Entrega

[Contrato](../../product-regulatory.md),
[guia de autoria](../../../authoring/models/product-regulatory.md),
[ADR 016](adr/016-product-regulatory.md) e [fase 10](10-scale-and-handoff.md).
O gate geral verifica a saúde atual do workspace. A integração do contrato
reformado com o pipeline Rails/DuckDB, o SQLite e o app depende da etapa de entrega.
