# Reforma Da Fonte De Conhecimento

## Invariantes E Fronteiras

A autoria usa `knowledge-taxonomies/` para classificações compartilhadas e
`knowledge/` ou `knowledge-test/` para objetos oficiais ou demonstrativos.
Cada composição combina a base compartilhada com um único editorial.
Objetos ficam em `editorial/`, classificações em `taxonomies/`; a organização
de pastas é livre. IDs estáveis, relações
explícitas, padrões adequados a cada domínio e leitura direta pelo DuckDB
orientam o contrato. Não há acervo intermediário, suporte paralelo a formatos
substituídos nem dependência do aplicativo para editar os dados.

As fronteiras, a topologia e as restrições estão em [contracts.md](contracts.md).
As escolhas de padrões estão em [knowledge-standards.md](../../knowledge-standards.md).

## Comece Aqui

**Reforma concluída. [Validação final](validation-10.md).**
O [validador único](../knowledge-validator/README.md) está entregue.
Próxima execução: [P01 do produtor](../knowledge-producer/01-producer-contract.md).
As fases 01–10 e revisões 09b–09g estão concluídas. O [state](state.md) registra
a base compartilhada de taxonomias e os dois editoriais independentes.
Os [gates de life](validation-life-entry.md) registram 579 testes dos dados e
14 verificações gerais em PASS. A [validação 10](validation-10.md) registra
o ensaio de escala. A leitura direta e o contrato estão documentados no
[contrato de entrega](../../knowledge-source-contract.md). A composição de teste publica nos
seis locales; a oficial mantém suas pendências editoriais e seleção publicável.
O [contrato de composição](../../source-composition.md) define a leitura direta
de `knowledge-taxonomies/` com o editorial escolhido em um catálogo único.
A [revisão temporal](protocol-time-review.md) registra a semântica confirmada.
A [ADR 012](adr/012-clinical-templates.md) define `clinical` como moldes que o app
materializa com estrutura própria; a fase 09 adota `clinical/protocol/editorial/`.
Os [gates do ajuste de clinical](validation-clinical-templates.md) estão aprovados.

Contratos: [comum](../../common-contract.md), [compartilhados](../../shared-contract.md),
[life](../../life-contract.md), [substâncias](../../substances-contract.md) e
[condições](../../conditions-contract.md), [catálogo](../../catalog-contract.md),
[regulação](../../product-regulatory.md), [editorial](../../editorial-contract.md)
e [protocolos](../../protocols-contract.md).
Evidências: [01](validation-01.md), [02](validation-02.md),
[03](validation-03.md), [04](validation-04.md), [05](validation-05.md), [06](validation-06.md), [07](validation-07.md) e [08](validation-08.md) e [09](validation-09.md).

Leia este índice, os contratos, o [state](state.md) e somente a fase em execução.
O [Meta-Harness](../../meta-harness-simple.md) é uma cópia integral do protocolo
indicado pelo usuário, mantida aqui para que o plano seja autocontido.

## Sequência

| Fase | Entrega verificável | Depende de |
| --- | --- | --- |
| [01](01-common-contract.md) | Envelope, schemas comuns e validação local | — |
| [02](02-vocabularies-and-places.md) | Vocabulários e localidades referenciáveis | 01 |
| [03](03-life.md) | Definições Darwin Core e objetos editoriais classificados | 02 |
| [04](04-substances.md) | Princípios ativos e identidade de substâncias | 02 |
| [05](05-conditions.md) | Monografias de condições veterinárias | 03, 04 |
| [06](06-catalog.md) | Fabricantes, produtos, composição e apresentações | 03, 04, 05 |
| [07](07-editorial-and-media.md) | Markdown, idiomas, referências e mídias | 01–06 |
| [08](08-treatment-protocols.md) | Protocolos clínicos reutilizáveis | 03–07 |
| [09](09-corpus-reform.md) | Acervo ativo reformado, revisado e validado | 01–08 |
| [09b](09b-editorial-and-taxonomies.md) | Objetos, classificações e organização livre em todos os domínios | 09 |
| [09c](09c-descriptive-taxonomy.md) | Táxons com resumo, documentos e página próprios | 09b |
| [09d](09d-substance-taxonomies.md) | MeSH e ChEBI descritivos, vínculos e publicação | 09c |
| [09e](09e-product-regulatory.md) | Conceitos regulatórios e aplicações por produto/apresentação | 09d |
| [09f](09f-shared-taxonomies.md) | Taxonomias compartilhadas e composição com um editorial | 09e |
| [09g](09g-conditions-mesh.md) | MeSH descritivo de condições, identidade compartilhada e múltiplos vínculos | 09f |
| [10](10-scale-and-handoff.md) | Prova de leitura direta, escala e entrega ao servidor | 09g |

Nas fases 01–08, schemas e exemplos sintéticos estabelecem o contrato; o acervo
ativo é reformado na fase 09. Essa ordem evita alterar centenas de registros
antes de comprovar como suas relações serão representadas. Cada fase contém
seu próprio ciclo de especificação, contrato, teste, implementação e gate.

## Encerramento

O plano termina quando o acervo segue um único contrato, preserva suas
identidades e informações, tem autoria documentada e passa pelos gates de
integridade, idiomas, mídia, leitura direta e escala. A evidência e as limitações
editoriais ficam registradas em [state.md](state.md).

A construção SQLite e sua imagem pertencem ao [produtor](../knowledge-producer/README.md).
Recebimento, publicação e app pertencem a `knowledge-server`. Esses aceites, CI
e implantação não pertencem a esta reforma. O usuário autoriza as correções de falhas do gate
geral durante este plano, conforme [state.md](state.md).
