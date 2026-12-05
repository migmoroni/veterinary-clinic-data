# Produtor De Pacotes De Conhecimento

## Invariantes E Fronteiras

`veterinary-clinic-data` mantém o motor Python completo: captura consistente,
validação, DuckDB, SQLite por idioma, documentos, mídias e deltas. O pacote
`vet-knowledge` é um monólito modular, com uma implementação das regras e
interfaces/dependências verificadas. A fonte combina `data/knowledge-taxonomies/`
com exatamente um editorial, `data/knowledge/` ou `data/knowledge-test/`,
preservando os arquivos originais e sua organização interna.

O hub Rails recebe artefatos concluídos, verifica, registra, publica e distribui.
Seu runtime não depende do motor Python nem da fonte de autoria. O app é
empacotado sem conhecimento e obtém o catálogo compatível após instalar.

Há duas imagens independentes: produtor Python/DuckDB e hub Rails. A operação
começa localmente; ambas podem executar na mesma VPS posteriormente. O produtor
é uma tarefa finita; o hub mantém a API e seu worker. Acervo e resultados são
armazenamento externo às imagens. VPS e CI do executável têm execução futura.
Fronteiras, topologia, dependências e restrições: [contracts.md](contracts.md).

## Comece Aqui

**Próxima execução: [01 — Organização modular, acervos e contratos](01-producer-contract.md).**
Ler este índice, [state](state.md), contratos comuns e somente a fase em execução.
Este plano segue o [Meta-Harness](../../meta-harness-simple.md).

O [validador entregue](../knowledge-validator/state.md) é a base do motor.
O [aproveitamento da fase 02 do hub](../../../../veterinary-clinic/docs/plans/knowledge-server/phase-02-review.md)
identifica DDL, matriz, precisão e provas a transferir, além da integração Rails
a retirar. O planejamento não comprova geração de pacotes nem altera o runtime.

## Sequência Única Entre Os Repositórios

| Fase | Entrega | Depende de |
| --- | --- | --- |
| [P01](01-producer-contract.md) | Monólito modular, acervos sob `data/`, contratos e gates | Validador e provas existentes |
| [P02](02-source-snapshot.md) | Captura imutável e validação pelo motor autônomo | P01 |
| [P03](03-duckdb-build.md) | SQLite dos 13 perfis a partir dos JSON originais | P02 |
| [P04](04-editorial-and-packages.md) | Documentos, mídias e pacote completo fechado | P03 |
| [P05](05-corpora-and-scale.md) | Dois editoriais, seis idiomas e escala integral | P04 |
| [P06](06-incremental-format.md) | Codec único, deltas e prova com consumidor nativo | P05 |
| [P07](07-container-and-delivery.md) | Imagem do produtor e entrega reproduzível para consumidores | P06 |
| [H02–H07](../../../../veterinary-clinic/docs/plans/knowledge-server/README.md) | Recebimento, publicação, app e ensaio das duas imagens | P07 |

P identifica este plano; H identifica `knowledge-server`. H01, a infraestrutura
Rails, já tem aceite. A ordem operacional é P01 → P07 → H02 → H07. Contratos
de consumo são revisados em P01 para evitar descobrir incompatibilidades no fim;
essa revisão não exige um serviço Rails funcionando para construir os dados.

## Decisões E Aceite

- [ADR 001](adr/001-producer-ownership.md): motor completo junto dos contratos de autoria.
- [ADR 002](adr/002-artifact-boundary.md): pacote fechado como fronteira com o hub.
- [ADR 003](adr/003-two-images.md): duas imagens, armazenamento externo e execução finita.
- [ADR 004](adr/004-modular-monolith-and-data.md): monólito modular e acervos sob `data/`.
- [Arquitetura](architecture.md): propriedade dos módulos, contratos e imports permitidos.
- [Contrato de artefatos](../../knowledge-artifact-contract.md) e
  [contrato SQLite](../../knowledge-sqlite-contract.md): especificações a implementar.

O aceite exige executar o mesmo motor instalado fora do checkout e dentro da
imagem, sem Rails, rede ou código montado. Produzir e conferir A/B/C, mídias,
locales, deltas, proveniência e falhas. A prova conjunta de distribuição e uso
pelo app pertence a H07. Comandos planejados precisam existir, executar testes
reais e cumprir os gates; documentação ou fixtures isoladas não dão aceite.
