# Revisão Das Dependências

Revisão realizada em **2026-12-01**, antes da instalação autorizada pelo usuário.
O conjunto abaixo é adequado à validação local de autoria. A análise cobre
procedência declarada, artefatos, licenças e alertas conhecidos; não certifica
ausência de vulnerabilidades desconhecidas ou de falhas no uso das bibliotecas.

## Conjunto Fixado

| Pacote | Versão | Uso | Licença principal |
| --- | --- | --- | --- |
| [ast_serialize](https://pypi.org/project/ast_serialize/0.13.1/) | 0.13.1 | Parser de mypy | MIT |
| [attrs](https://pypi.org/project/attrs/26.1.0/) | 26.1.0 | jsonschema | MIT |
| [jsonschema](https://pypi.org/project/jsonschema/4.26.0/) | 4.26.0 | JSON Schema | MIT |
| [jsonschema-specifications](https://pypi.org/project/jsonschema-specifications/2025.9.1/) | 2025.9.1 | Metaschemas locais | MIT |
| [librt](https://pypi.org/project/librt/0.17.0/) | 0.17.0 | Runtime de mypy | MIT |
| [markdown-it-py](https://pypi.org/project/markdown-it-py/4.3.0/) | 4.3.0 | CommonMark; editorial na fase 07 | MIT |
| [mdurl](https://pypi.org/project/mdurl/0.1.2/) | 0.1.2 | URLs de Markdown | MIT |
| [mypy](https://pypi.org/project/mypy/2.4.1/) | 2.4.1 | Tipos estritos | MIT |
| [mypy_extensions](https://pypi.org/project/mypy_extensions/1.2.0/) | 1.2.0 | Tipos auxiliares de mypy | MIT |
| [pathspec](https://pypi.org/project/pathspec/1.1.1/) | 1.1.1 | Seleção de caminhos de mypy | MPL-2.0 |
| [referencing](https://pypi.org/project/referencing/0.37.0/) | 0.37.0 | Referências locais | MIT |
| [rpds-py](https://pypi.org/project/rpds-py/2026.9.1/) | 2026.9.1 | Estruturas usadas por referencing | MIT |
| [ruff](https://pypi.org/project/ruff/0.17.6/) | 0.17.6 | Lint e formatação | MIT |
| [typing_extensions](https://pypi.org/project/typing_extensions/4.16.0/) | 4.16.0 | Tipos auxiliares | PSF-2.0 |

Mypy inclui typeshed sob Apache-2.0. As licenças foram conferidas nos arquivos
dos wheels, inclusive quando o campo de licença do PyPI estava vazio. Pathspec
usa MPL-2.0 e entra como ferramenta de desenvolvimento transitiva de mypy.
Nenhum desses pacotes é incorporado ao aplicativo nesta entrega.

## Procedência E Integridade

Os projetos diretos são mantidos em
[python-jsonschema](https://github.com/python-jsonschema/jsonschema),
[Executable Books](https://github.com/executablebooks/markdown-it-py),
[Astral](https://github.com/astral-sh/ruff) e
[python/mypy](https://github.com/python/mypy). As dependências transitivas foram
conferidas contra seus repositórios declarados no PyPI, incluindo python-attrs,
python-jsonschema, crate-py, mypyc, python e python-pathspec.

- Resolução explícita no índice `https://pypi.org/simple`, para CPython 3.14 /
  Linux x86_64, com `--only-binary=:all:` e sem executar builds de fontes.
- Nenhuma das 14 versões foi marcada como retirada (`yanked`).
- SHA-256 de cada wheel conferido com o metadado oficial do PyPI e novamente
  pelo pip com `--require-hashes`, instalando offline dos artefatos revisados.
- Wheels inspecionados para arquivos de licença e ausência de arquivos `.pth`.
- Instalação restrita a `.venv/`, sem packages no Python global. Isso isola
  dependências; não constitui sandbox de execução.
- Proveniência publicada no PyPI foi consultada para os projetos diretos.
  Nem todos publicam attestations: mypy 2.4.1 não publica. Não afirmamos
  ter feito verificação criptográfica de attestations ou auditoria de todo código.

## Alertas Consultados

Foram consultados o campo `vulnerabilities` da API oficial
[`/pypi/<pacote>/<versão>/json`](https://docs.pypi.org/api/json/) e o
[`querybatch` do OSV](https://google.github.io/osv.dev/api/#operation/querybatch),
com ecossistema `PyPI` e nome/versão exatos das 14 distribuições.
**Nenhum alerta aplicável foi retornado nas duas consultas.**

A evidência bruta fica em `.work/evidence/phase01/dependency-audit.json`, saída
local descartável. As versões e hashes reproduzíveis ficam em
`requirements.txt` e `requirements-dev.txt`. Reavaliar alertas antes de atualizar
ou preparar uma futura implantação; o gate offline não faz consultas pela rede.

## Uso Das Bibliotecas

JSON Schema resolve somente schemas registrados localmente, rejeita formatos
sem verificador explícito e usa `date` e o subconjunto HTTP/HTTPS/URN de `uri`.
A verificação de URI usa `urllib.parse` da biblioteca padrão e não abre conexões.
O pacote jsonschema não fornece tipos PEP 561 nesta versão; `typings/jsonschema/`
declara apenas a interface realmente usada, sem `Any` nem supressões.

Markdown usa o parser CommonMark, com HTML desabilitado. A configuração segue a
[orientação de segurança do projeto](https://markdown-it-py.readthedocs.io/en/latest/security.html).
Na fase 01 ele verifica links dos documentos e modelos, sem processar o acervo
ativo ou implementar seu contrato editorial. Não há plugins adicionais.

## DuckDB Na Prova De Leitura

DuckDB 2.0.1 é a versão prevista na fase 10 e já fixada no workspace do servidor.
O pin local pertence a `requirements-dev.txt`: o validador de autoria não exige
DuckDB em produção. A instalação no ambiente de dados foi autorizada pelo usuário e concluída
com o wheel fixado, sem extras ou dependências adicionais.

Consulta de procedência em 2026-12-04:

- Publicação oficial: [duckdb 2.0.1 no PyPI](https://pypi.org/project/duckdb/2.0.1/).
  DuckDB Foundation; projeto [duckdb-python](https://github.com/duckdb/duckdb-python).
- Licença MIT; Python >= 3.11, com compatibilidade declarada para Python 3.14.
- Wheel Linux x86_64 `duckdb-2.0.1-cp312-abi3-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl`.
  SHA-256 `39ffeb136abed770a496e5592a464f18a07b1543e7ddb1ff6453215e179f1647`,
  conferido com o metadado oficial e com o pin do servidor.
- A versão não está retirada; a API do PyPI não retornou vulnerabilidades.
  Essa consulta não certifica ausência de falhas e não constitui nova auditoria OSV.
- Nenhum extra (`all`, pandas, numpy ou pyarrow) é necessário. O wheel não tem
  dependências de runtime obrigatórias adicionais.

O comando proposto usa somente wheels, versão e hash exatos, sem resolução de
dependências ou compilação. As extensões e configurações de leitura seguirão a
[documentação de segurança do DuckDB](https://duckdb.org/docs/2.0/operations_manual/securing_duckdb/overview).
Nenhum SQL vem dos dados de autoria. O ensaio não importa o pipeline Rails.
