# P07 — Imagem Do Produtor E Entrega Aos Consumidores

Estado: pendente. Dependência: [P06](06-incremental-format.md).
Ler [state](state.md), [contratos](contracts.md) e [ADR 003](adr/003-two-images.md).

## 1. Especificação

Entregar uma imagem própria do motor Python/DuckDB, ensaiada localmente, e o kit
de contratos/fixtures para hub e app. O container executa uma tarefa e termina.
Não depende de VPS, API Rails, registry remoto ou serviço permanente do produtor.

## 2. Contrato/Schema

Fixar Docker/Buildx, base por digest, arquitetura testada, Python, DuckDB,
sqlite3 e dependências por hashes. Código vem do pacote instalado; acervo,
segredos, artefatos, testes e checkout não entram na imagem de runtime.
Pacotes são preparados após os checkpoints; não instalar nada ao iniciar.

Definir Dockerfile, contexto mínimo, `.dockerignore`, usuário sem privilégios,
entrypoint, stdin/exit codes, parada, limits de CPU/RSS/disco e mounts:
fonte somente leitura, workspace próprio e outbox gravável persistente.
Execução usa rede desabilitada e não monta socket Docker ou código do host.
O build fecha a entrega em `ready`; a imagem nunca embute um catálogo.
A raiz montada corresponde ao conteúdo de `data/`, incluindo sua licença e
os acervos; a execução lê somente a composição selecionada. `.dockerignore`
exclui `data/` inteira, e workspace/outbox ficam fora dela. O container usa o
mesmo monólito modular aprovado nos gates de arquitetura/layout, sem serviços
internos ou instalações independentes por domínio.

O kit declarativo identifica versão/hash dos schemas/DDL e inclui fixtures
geradas, resultados esperados e A/B/C. É pequeno e independente do runtime
Python; artefatos de teste/delivery ficam fora do Git. Uma atualização do acervo
reutiliza a imagem. Alteração de arquitetura exige novo build e ensaio.

## 3. Teste

Construir a imagem e executar o mesmo pedido fora do checkout, com fontes
externas somente leitura. Conferir resultados com os gates P03–P06, identidade
do produtor, hashes e limites. Recriar o container preserva pacotes concluídos;
interromper um build não modifica a fonte ou uma saída já fechada.

Inspecionar a imagem para provar ausência de acervos e dependências Rails.
Conferir CLI instalada e container com o mesmo toolchain: identidades lógicas
iguais e, sob o mesmo ambiente fixado, bytes reproduzíveis. Conferir kit/fixtures
sem imports do checkout dos dados. Docker ausente não permite pular o gate.

## 4. Implementação Mínima

Adicionar imagem, tarefas de build/teste e preparo do kit, sem outra API/fila.
Documentar geração local, logs, parada, limpeza do próprio staging e entrega
da outbox. Registrar imagem por digest, commits, arquitetura e proveniência.
O operador inicia a tarefa; acionamento automático pelo Rails não faz parte
deste contrato. O ensaio com hub e app pertence a H07.

## 5. Quality Gate

```sh
mise run producer:image
mise run check:producer-container
mise run check:producer-delivery
```

Os comandos são implementados nesta fase; o teste usa a imagem produzida e
containers reais. Não publicar em registry ou acessar VPS para este aceite.
Completar os [gates comuns](contracts.md#disciplina-e-gates-comuns).
Próxima: [H02](../../../../veterinary-clinic/docs/plans/knowledge-server/02-package-contract.md).
