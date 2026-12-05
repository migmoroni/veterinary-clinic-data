# Veterinary Clinic Data

`knowledge-taxonomies/` reúne classificações compartilhadas. `knowledge/` contém
objetos oficiais; `knowledge-test/` contém exemplos completos. Cada operação
combina taxonomias com um editorial, formando um catálogo único. JSON, Markdown
e mídias seguem o [contrato de composição](docs/source-composition.md) e ficam
fora do Git do aplicativo. Conteúdo pode ser sincronizado externamente pela nuvem.

Este repositório mantém dados, contratos e motor de validação. O
[plano do produtor](docs/plans/knowledge-producer/README.md) acrescenta captura,
DuckDB, SQLite por idioma, documentos/mídias, deltas e uma imagem Docker própria.
O hub Rails recebe/publica os pacotes prontos e possui outra imagem. A construção
completa e o recebimento ainda precisam dos aceites desses planos.

**Comece em [P01 — Contratos e propriedade do produtor](docs/plans/knowledge-producer/01-producer-contract.md).**
A ordem é P01–P07 nos dados e depois H02–H07 no
[plano do hub](../veterinary-clinic/docs/plans/knowledge-server/README.md).

- [Estado do produtor e próxima ação](docs/plans/knowledge-producer/state.md).
- [Contrato de entrega dos artefatos](docs/knowledge-artifact-contract.md).
- [Contrato SQLite](docs/knowledge-sqlite-contract.md).
- [Validador entregue](docs/plans/knowledge-validator/README.md) e [pacote instalado](docs/validator-package.md).
- [Padrões e escolhas](docs/knowledge-standards.md).
- [Reforma da fonte concluída](docs/plans/knowledge-reform/README.md).

O app é buildado sem catálogo e obtém o pacote por idioma após instalar.
Produtor local e ensaio das duas imagens precedem VPS/CI de executáveis.
O planejamento segue o [Meta-Harness](docs/meta-harness-simple.md).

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
