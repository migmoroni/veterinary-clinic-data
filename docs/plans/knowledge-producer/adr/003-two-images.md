# ADR 003 — Duas Imagens E Operação Local

Status: adotada; empacotamento pendente em P07 e H07.

## Decisão

O produtor tem imagem Python/DuckDB própria; o hub tem imagem Rails própria.
Podem executar na mesma máquina, primeiro localmente e depois na VPS. O produtor
é uma tarefa finita iniciada pelo operador. O hub mantém web e worker separados
a partir de sua imagem. São duas imagens de aplicação, podendo haver três
containers enquanto gerador, web e worker executam simultaneamente.

A fonte é montada somente para leitura no produtor. Workspace/outbox e bancos/
objetos/releases do hub são persistentes, externos e com permissões distintas.
Outbox pronta é montada somente para leitura no hub; ele registra sua cópia
verificada. Retenção do produtor não pode apagar arquivos publicados pelo hub.

## Motivo E Consequências

O ciclo de atualização e os limites de recursos do gerador são independentes
da distribuição. Conteúdo novo não exige reconstruir imagens. A contrapartida
é manter dois builds de imagem e um contrato explícito de recebimento.

Kamal empacota/implanta o hub; o produtor executa como tarefa Docker separada.
Não usar dois papéis Kamal como se implicassem imagens distintas, nem dar ao
Rails acesso ao socket Docker para iniciar o gerador. Deploy remoto, registry,
agendamento e domínio são definidos em uma execução futura solicitada.

Referências: [processos por container](https://docs.docker.com/engine/containers/multi-service_container/),
[volumes](https://docs.docker.com/engine/storage/volumes/),
[bind mounts](https://docs.docker.com/engine/storage/bind-mounts/) e
[papéis Kamal](https://kamal-deploy.org/docs/configuration/roles/).
Ensaio integrado: [H07](../../../../../veterinary-clinic/docs/plans/knowledge-server/07-deployment.md).
