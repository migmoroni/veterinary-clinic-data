# Veterinary Clinic Data

`knowledge-taxonomies/` reúne as taxonomias compartilhadas. Os objetos oficiais
ficam em `knowledge/`; os exemplos completos ficam em `knowledge-test/`.
Cada operação combina as taxonomias com apenas um editorial, formando um catálogo
único. Veja o [contrato de composição](docs/source-composition.md). JSON, Markdown e mídias locais são
sincronizados com a nuvem. Seus arquivos permanecem fora do Git do aplicativo.

A validação local cobre contratos comuns, vocabulários, localidades, life,
substâncias, condições, organizações, produtos e o componente editorial de
Markdown, idiomas, mídias e protocolos clínicos reutilizáveis. A reforma
do acervo segue o plano:

- [Comece pelo plano de reforma](docs/plans/knowledge-reform/README.md).
- [Padrões e escolhas dos dados](docs/knowledge-standards.md).
- [Estado e próxima ação](docs/plans/knowledge-reform/state.md).

Este trabalho define e reforma a fonte de conhecimento. Depois de sua conclusão,
os planos de `docs/plans/knowledge-server`, no repositório `veterinary-clinic`,
serão ajustados para que o Rails opere DuckDB, gere SQLite e distribua os pacotes.

Os acervos seguem o contrato da reforma; a prova de leitura e escala é a fase 10.
O plano segue o
[protocolo Meta-Harness](docs/meta-harness-simple.md).

Prepare o ambiente e consulte os comandos em [toolchain.md](docs/toolchain.md).
Resultados: [fase 01](docs/plans/knowledge-reform/validation-01.md) e
[fase 02](docs/plans/knowledge-reform/validation-02.md) e
[fase 03](docs/plans/knowledge-reform/validation-03.md) e
[fase 04](docs/plans/knowledge-reform/validation-04.md) e
[fase 05](docs/plans/knowledge-reform/validation-05.md) e
[fase 06](docs/plans/knowledge-reform/validation-06.md) e
[fase 07](docs/plans/knowledge-reform/validation-07.md) e
[fase 08](docs/plans/knowledge-reform/validation-08.md) e
[fase 09](docs/plans/knowledge-reform/validation-09.md) e
[revisão de knowledge-test](docs/plans/knowledge-reform/validation-test-corpus.md) e
[objetos e taxonomias](docs/plans/knowledge-reform/validation-09b.md) e
[taxonomia descritiva](docs/plans/knowledge-reform/validation-09c.md).
