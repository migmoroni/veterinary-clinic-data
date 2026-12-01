# ADR 003 — Fonte Direta E Fronteira Com O Servidor

Status: adotado para o plano; implementação pendente.

## Contexto

A fonte inclui JSON, textos e mídia sincronizados fora do Git do aplicativo.
A autoria precisa escalar e o pipeline de produção pertence ao servidor Rails.
O app obtém pacotes posteriormente e mantém conhecimento disponível offline.

## Decisão

Reformar primeiro a fonte em `veterinary-clinic-data`, sem alterar nesta tarefa
os planos do servidor. Preservar unidades editoriais e ler o JSON diretamente
no DuckDB, com schemas explícitos. Não produzir um acervo intermediário para
preparação, nem outro pipeline operacional no workspace de dados.

Ferramentas locais validam a autoria e provam leitura/escala. O handoff entrega
contratos, fixtures e evidências para posterior revisão de `knowledge-server`.
Rails permanece responsável por captura, jobs, projeção SQLite, processamento
editorial, pacotes e distribuição. O app continua planejado sem catálogo
embarcado, obtendo o pacote compatível por idioma.

## Consequências

Não é necessário operar o servidor para editar ou validar um arquivo autoral.
O ensaio de leitura não prova integração do app ou compatibilidade com o SQLite
de produção; isso exige implementação posterior no repositório de código.
IDs e limites de recurso já precisam ser definidos para permitir essa integração
e suas atualizações incrementais.

Execução e provas: [fase 10](../10-scale-and-handoff.md).
