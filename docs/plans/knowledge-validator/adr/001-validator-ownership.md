# ADR 001 — Motor De Autoria Pertence Ao Repositório Dos Dados

Status: adotada para implementação neste plano e nas fases 02/03 do servidor.

## Decisão

`veterinary-clinic-data` mantém código, schemas, padrões e testes do motor único
de validade da fonte. O pacote Python `vet-knowledge` é executado pela autoria
local e pelo worker Rails. Mudanças nas regras e schemas são revisadas juntas.
Editar conteúdo não exige nova versão do motor.

O hub fixa o artefato e suas dependências, inclui-os no ambiente/imagem e invoca
o pacote sobre uma composição capturada. Não importa código de um checkout irmão
ou da pasta sincronizada. A execução é offline e não instala dependências.

Rails mantém API, autenticação, captura, fila, supervisão e publicação. DuckDB e
o DDL SQLite permanecem no hub. A validação autoral é do pacote; a verificação
do banco e dos objetos gerados é do produtor e de seus consumidores.

## Consequências

As regras de domínio são implementadas uma vez e exercitadas nos dois contextos.
A autoria funciona sem Rails. O servidor depende de um artefato pequeno de código
e contratos, com identidade verificável, sem levar o acervo junto da dependência.

A extração adapta todos os consumidores atuais e elimina módulos substituídos.
A entrega dos dados precede a integração contratual e operacional no servidor.
O plano não acrescenta serviço, registry obrigatório ou formato de autoria.

Execução: [índice](../README.md). Fronteiras: [contratos](../contracts.md).
