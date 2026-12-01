# Estado Da Reforma De Knowledge

## Situação

Planejamento criado em 2026-12-01. **Execução não iniciada.** Nenhum schema,
validador ou comando de gate deste plano está implementado por esta entrega.
O acervo ativo não foi alterado para criar estes documentos.

Verificações do planejamento: links locais resolvidos, dez fases com o ciclo
completo e comandos de gate, e cópia do Meta-Harness idêntica ao original.
Essas verificações documentais não são os gates de implementação das fases.

Fonte do trabalho: `veterinary-clinic-data/knowledge/`. O plano e os documentos
vivem no workspace de dados. Os planos `knowledge-server` do repositório do
aplicativo ficam para a tarefa posterior à conclusão desta reforma.

## Próxima Ação

Executar [01 — Contrato comum e validação](01-common-contract.md), começando por
especificação, inventário de requisitos e schemas, antes da lógica de validação.
Consultar [contracts.md](contracts.md) e
[knowledge-standards.md](../../knowledge-standards.md).

## Fases

| Fase | Estado | Evidência |
| --- | --- | --- |
| 01 — Contrato comum | Pendente | — |
| 02 — Vocabulários/localidades | Pendente | — |
| 03 — Life | Pendente | — |
| 04 — Substâncias | Pendente | — |
| 05 — Condições | Pendente | — |
| 06 — Fabricantes/produtos | Pendente | — |
| 07 — Editorial/mídia | Pendente | — |
| 08 — Protocolos | Pendente | — |
| 09 — Reforma do acervo | Pendente | — |
| 10 — Escala/entrega | Pendente | — |

## Decisões Registradas

- [ADR 001](adr/001-domain-profiles.md): envelope pequeno e perfis de domínio.
- [ADR 002](adr/002-life-hierarchy.md): hierarquia física e relações taxonômicas.
- [ADR 003](adr/003-source-and-consumers.md): fonte direta e fronteira com servidor.

## Pontos A Fechar Na Fase Correspondente

| Fase | Decisão que precisa de evidência antes da implementação |
| --- | --- |
| 01 | Sintaxe completa, escopos de ID, dependências fixadas e modos de validação |
| 02 | Eixos selecionáveis, agrupadores e representação de origem variável |
| 03 | Perfis de táxon/raça/grupo e regras físicas para cada vínculo |
| 04 | Tipos de substância e nomenclaturas, sem inferir equivalência |
| 05 | Escopo das relações clínicas e eventual uso real de codificação externa |
| 06 | Unidade de identidade de produto, composição e apresentação |
| 07 | Sintaxe de seções, requisitos de publicação e propriedade de mídia |
| 08 | Significado dos parâmetros temporais presentes nos protocolos |
| 09 | Preservação semântica, prontidão por idioma e lacunas editoriais |
| 10 | Limites de tempo/espaço por máquina antes dos ensaios e evidência de escala |

Decisões já estabelecidas nos contratos não precisam de nova aprovação por
rotina. Ambiguidades estruturais, clínicas ou dependências fora do escopo seguem
o Stop & Ask do protocolo, com pergunta específica e evidência do conflito.

## Registro De Execução

Ao aprovar uma fase, registrar aqui data, comandos, códigos de saída, caminho
das evidências e próxima ação. Falhas ou decisões pendentes permanecem explícitas.
Manter este arquivo compacto; detalhes de decisão ficam em ADRs e medições em
relatórios. Não marcar gate aprovado por existir um arquivo ou exemplo.
