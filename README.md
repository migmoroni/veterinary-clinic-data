# Veterinary Clinic Data

O acervo de autoria fica em `knowledge/`, com JSON, Markdown e mídias locais,
sincronizados com a nuvem. Seus arquivos permanecem fora do Git do aplicativo.

A reforma da estrutura está planejada, com execução ainda pendente:

- [Comece pelo plano de reforma](docs/plans/knowledge-reform/README.md).
- [Padrões e escolhas dos dados](docs/knowledge-standards.md).
- [Estado e próxima ação](docs/plans/knowledge-reform/state.md).

Este trabalho define e reforma a fonte de conhecimento. Depois de sua conclusão,
os planos de `docs/plans/knowledge-server`, no repositório `veterinary-clinic`,
serão ajustados para que o Rails opere DuckDB, gere SQLite e distribua os pacotes.

Criar esta documentação não altera o acervo nem indica que o novo contrato já
está implementado. O plano segue o [protocolo Meta-Harness](docs/meta-harness-simple.md).
