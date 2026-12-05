# Ferramentas Da Fonte De Conhecimento

O runtime é **CPython 3.14.10**, selecionado em `mise.toml`. As dependências
foram revisadas e instaladas no ambiente virtual local, com versões exatas e
hashes em `requirements.txt` e `requirements-dev.txt`, para Linux x86_64.
A [revisão de segurança e licenças](dependency-review.md) registra os pacotes fixados e o DuckDB usado na prova de leitura.

O preparo inicial é uma ação explícita do operador:

```bash
mise trust
mise run setup
```

`setup` cria `.venv/` e instala somente wheels fixados pelo lock de requisitos,
usando o PyPI oficial. O Python precisa estar previamente disponível pelo mise;
instalações automáticas de ferramentas estão desabilitadas neste projeto.
O preparo não modifica o Python global.

O motor é uma dependência local instalada por wheel. Com as dependências do
ambiente de desenvolvimento preparadas, o backend usa ambiente separado:

```bash
mise exec -- python -m venv .work/validator-build
.work/validator-build/bin/python -m pip --isolated install --index-url https://pypi.org/simple --only-binary=:all: --require-hashes --no-deps -r requirements-build.txt
mise run package:build
```

Cada instalação exige autorização prévia. O build funciona offline e produz
`.work/package/build.json`, `dist/*.whl` e `project.txt`, que fixa o SHA-256.
Preparar a instalação regular e o ambiente de aceitação explicitamente:

```bash
.venv/bin/python -m pip --isolated install --no-index --no-deps --force-reinstall --require-hashes -r .work/package/project.txt
mise exec -- python -m venv .work/validator-acceptance
.work/validator-acceptance/bin/python -m pip --isolated install --index-url https://pypi.org/simple --only-binary=:all: --require-hashes --no-deps -r requirements.txt
.work/validator-acceptance/bin/python -m pip --isolated install --no-index --no-deps --force-reinstall --require-hashes -r .work/package/project.txt
```

Alterar código, schemas ou metadados de runtime exige reconstruir e reinstalar
o wheel explicitamente. `check` e `check:package` rejeitam artefato/instalação
desatualizados; nunca os corrigem instalando. Não usar editable ou `PYTHONPATH`.
O [contrato do pacote](validator-package.md) define identidade e proveniência.

Após o preparo, os gates funcionam offline e não instalam dependências:

```bash
mise run check:package
mise run schemas:check
mise run check:common
mise run check:shared
mise run check:life
mise run check:substances
mise run check:conditions
mise run check:catalog
mise run check:editorial
mise run check:protocols
mise run check
```

`check` exige dependências coerentes, schemas válidos, Ruff sem supressões,
formatação, mypy estrito, testes sem casos ignorados e diff íntegro. Os testes
usam unittest; suíte vazia é falha. O parser CommonMark também verifica os links
dos documentos e o modelo de autoria.

O registro contém vocabulário, localidade, táxon, classificação de raças, objeto
de life, conceitos MeSH/ChEBI, substância, condição, organização, produto, conceito
regulatório e protocolo clínico. Documentos e mídias seguem o [contrato editorial](editorial-contract.md). `knowledge:check` fornece a interface do
contrato atual: `--root` escolhe `knowledge/` ou `knowledge-test/`, combinado
com a pasta irmã obrigatória `knowledge-taxonomies/`. As três fontes usam somente
os perfis de produção. Registros do catálogo privado de testes unitários não
integram nenhum desses acervos.

```bash
mkdir -p .work
mise run knowledge:check -- --root knowledge --mode authoring --media-inventory .work/media.jsonl
mise run knowledge:check -- --root knowledge-test --mode authoring
mise run knowledge:check -- --root knowledge --mode publication --id br --locale pt-BR
```

JSON Schema e a resolução de schemas são locais. A configuração de editor
em `.vscode/settings.json` cobre as três fontes e os modelos pelo envelope comum;
a CLI verifica também o perfil e as relações. O snippet
`.vscode/knowledge.code-snippets` gera um UUID novo, exige escolher um perfil
e preencher seu corpo.

DuckDB 2.0.1 participa da prova direta de leitura, como dependência de desenvolvimento
fixada localmente. Este ambiente não importa código do pipeline Rails.
`check:duckdb` verifica fontes e exemplos, `check:scale` executa os cenários integrais
e `check:handoff` confere hashes, projeções, campos exercitados e documentação.
O [contrato de entrega](knowledge-source-contract.md) reúne as interfaces e limites.

Os gates dos acervos são `mise run check:corpus` (contratos e referências das duas
raízes) e `mise run check:publication` (seleções de teste e prontidão por locale).
A autoria cotidiana usa `knowledge:check` e não mantém inventário manual global.

A entrega local e sua reprodução usam `mise run package:reproduce -- --commit SHA`,
`mise run package:delivery` e `mise run check:distribution`. O diretório de entrega
deve ser novo. O aceite reutiliza `.work/validator-acceptance/` e confere seus
arquivos contra os wheels, sem instalar novamente. Consulte as etapas e artefatos
em [validator-package.md](validator-package.md#entrega-local-e-conformidade).
