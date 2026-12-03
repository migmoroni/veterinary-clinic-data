# Validação Da Organização De Knowledge-Test

Data: 2026-12-02. Gates dos dados: **PASS**.
Skill `validate-workspace`: **PASS**, com os 14 checks aprovados.

## Revisão Dos Dados

`knowledge-test/` contém 155 entidades nos dez perfis, 240 documentos localizados
e quatro mídias funcionais, em 401 arquivos. Os seis idiomas passam na publicação
integral, com todas as relações resolvidas dentro da própria raiz.

Os produtos são Drontal Plus, Drontal Puppy, Defensor e Synulox 50 mg, cada um
com identidade própria. Componentes são substâncias; caixas e frascos são
apresentações. A árvore de life segue domínios e parentesco explícito, com espécies,
raças, variedade e grupos nos contextos correspondentes. Toxocara canis ocupa um
ramo de nematódeos separado dos hospedeiros caninos.

As substâncias têm nomes e relações químicas/biológicas concretos. Toxocaríase,
raiva e piodermite têm monografias próprias. Os fabricantes têm identidades reais;
as mídias de controle pertencem à organização Zoetis. Os protocolos caninos de
vermifugação e vacinação antirrábica referenciam produtos das categorias pertinentes.
Nomes reais e valores ilustrativos não equivalem a conferência científica.

Os três testes novos falham com o acervo anterior e passam com a revisão:

- raízes taxonômicas do recorte representam domínios biológicos;
- população atendida não é reutilizada como alvo terapêutico do mesmo produto;
- produtos de protocolos pertencem ao domínio vacinal/antiparasitário correspondente.

A fonte oficial mantém os **606 arquivos e seus SHA-256**, com 604 entidades.
Os hashes da fonte oficial e do teste são conferidos novamente após os gates.
O inventário de preservação, seu schema e sua auditoria permanecem preservados;
o autor aprova separar a comparação congelada da validação do estado corrente.
Nenhum schema de domínio, validação de referências, tipo ou publicação é relaxado.

Organização: [guia do acervo](../../../knowledge-test/README.md),
[política](../../knowledge-test-organization.md) e [revisão](corpus-review.md).

## Gates Dos Dados

| Comando | Resultado |
| --- | --- |
| `mise run schemas:check` | PASS — 50 schemas locais |
| `mise run check` | PASS — dependências, schemas, Ruff, formato, mypy estrito, 407 testes e diff |
| `mise run knowledge:check -- --root knowledge --mode authoring` | PASS — 604 entidades |
| `mise run check:corpus` | PASS — duas raízes e seus contratos atuais |
| `mise run check:publication` | PASS — todas as 155 entidades de teste nos seis idiomas |
| `git diff --cached --check` | PASS — inclui arquivos novos |

A seleção oficial de 95 localidades/vocabulários permanece publicável nos seis
idiomas. A seleção oficial integral tem 334 diagnósticos de pendência por idioma;
essas lacunas editoriais continuam explícitas. Os seis testes de documentação
e ferramentas passam novamente após os ajustes finais de links e relatórios.

## Skill No Workspace Do App

Execução sequencial, sem instalações ou rede. Rails usa fonte vazia, banco,
estado, cache e credenciais temporários, removidos ao encerrar. Os processos e
Solid Queue reais são preservados nos testes. Comandos Ruby/Rails executados
em `apps/hub-server`:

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

Vitest: 211 testes. Rust: 40 testes. Rails: 112 runs, 5439 assertions, 0 failures, 0 errors, 0 skips.
Versões: Node 22.21.1, pnpm 11.28.12, Rust/Cargo 1.95.0, Ruby 4.0.10,
RubyGems/Bundler 4.0.20 e Rails 8.1.4.1. O status do app está vazio antes e depois;
nenhum arquivo rastreado é alterado pelas ferramentas. Solid Queue aprova a
configuração padrão, com aviso de ausência de `config/recurring.yml`.

## Encerramento

Evidências locais: `.work/evidence/knowledge-test-review/`, incluindo inventários,
hashes, teste de regressão anterior à correção, relatórios, versões e logs.
A reforma mantém um único contrato autoral, sem migrations, aliases ou acervo
intermediário. A leitura direta pelo DuckDB e a escala pertencem à
[fase 10](10-scale-and-handoff.md). O gate Rails valida o código atual do servidor;
não afirma integração com o acervo reformado.
