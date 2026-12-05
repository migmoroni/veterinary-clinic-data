# P01 — Organização Modular, Acervos E Contratos Do Produtor

Estado: pendente. Dependência: validador e contratos SQLite existentes.
Ler [state](state.md), [contratos](contracts.md), [arquitetura](architecture.md),
[ADR 004](adr/004-modular-monolith-and-data.md) e
[revisão da fase 02 do hub](../../../../veterinary-clinic/docs/plans/knowledge-server/phase-02-review.md).

## 1. Especificação

Organizar o motor existente como monólito modular e os três acervos sob `data/`
antes de acrescentar a produção. Preservar comportamento de autoria, bytes dos
acervos, relações, incompletude permitida, idiomas e licenças. Um pacote Python,
uma CLI e uma imagem futura contêm o motor completo.

Fechar a entrega ao hub; transferir o contrato SQLite, matriz e provas
pertinentes para este repositório. Reaproveitar precisão e relações; revisar
consumidores reais do app. A fase não implementa o build completo.

## 2. Contrato/Schema

Fixar no mapa a propriedade dos 13 perfis, as interfaces públicas tipadas e a
lista de imports permitidos, sem ciclos. Reorganizar os módulos existentes em
`application`, `core`, `contracts`, `domains`, `sources` e `content` conforme
suas responsabilidades. `storage`/`artifacts` recebem código somente quando a
fase introduzir sua capacidade; a topologia não obriga criar módulos vazios.
Regras e projeções pertencem ao domínio; execução de drivers a `storage`.

Fixar `data/` como raiz comum dos três acervos no checkout e os caminhos de
configuração externos equivalentes. A seleção usa taxonomias e um editorial.
Registro de seções, paths de mídia/Markdown e inventários permanecem relativos
à composição/proprietário; IDs e nomes lógicos não recebem o prefixo `data/`.
Fixar `data/LICENSE.md` como licença de conteúdo capturada; o `LICENSE.md` da
raiz mantém MIT e remete aos escopos de conteúdo. Preservar CC BY-SA 4.0 para
taxonomias/teste, CC BY-NC-SA 4.0 para oficial e atribuições de terceiros.

Definir schemas fechados de pedido de build, revisão, relatório, manifesto de
pacote, objetos e kit declarativo, conforme [artefatos](../../knowledge-artifact-contract.md).
Fechar versões independentes, bytes canônicos, IDs sem autorreferência, limites,
erros/exit codes, execução repetida, caminhos confiáveis e seleção por stdin.
O formato de delta é fechado em P06; antes disso nenhum pacote anuncia deltas.

Mover DDL/matriz únicos para `src/vet_knowledge/contracts/catalog/`, sem alterar
arbitrariamente as relações já testadas. Fechar numerais exatos, digests, locale,
proveniência e licenças. Adaptar os testes Rails/Rust que apontam ao caminho
proposto por meio do kit declarativo fixado; não importar checkout em runtime.

O kit contém somente contratos de saída, DDL, identificação/hash e casos de
conformidade. Sua materialização nos consumidores é explícita e verificável;
não carregar schemas autorais, wheel, DuckDB ou regras de domínio no hub.
Fechar API Python tipada e contrato do subcomando `build`, reutilizando a
validação de `application`. API/CLI existentes delegam às interfaces atuais,
sem reexports/aliases para conservar imports substituídos.

## 3. Teste

Conferir todos os imports e detectar ciclo, módulo desconhecido, acesso a
internos alheios, driver em domínio e dependência de runtime para tools/hub.
Exercitar violações representativas no próprio verificador de arquitetura,
incluindo imports relativos e condicionais; recusar imports dinâmicos de código
que burlem o grafo. Usar inicialmente `ast` da stdlib, sem nova dependência.

Inventariar os três acervos antes e depois da movimentação: mesmos arquivos,
bytes e IDs, descontando somente o prefixo físico. Guardar essa prova em área
de evidências, sem congelar o corpus por uma lista autoral permanente. Validar
cada editorial com taxonomias, isolamento do editorial não selecionado,
licença/seções e proteção de escrita; cobrir raiz externa somente leitura.
Conferir comandos/editor/fixtures, ausência dos caminhos operacionais removidos
e wheel instalado fora do checkout sem acervos ou ferramentas dentro dele.

Preservar os testes de comportamento de todos os domínios e suas relações.
Conferir schemas/metaschemas, refs locais, matriz completa dos 13 perfis,
fidelidade decimal, IDs globais/locais e consultas nativas existentes.
Rejeitar formatos/versões desconhecidos, locale duplicado, colisão de objetos,
manifesto autorreferente, caminhos arbitrários e pedido acima do limite.
Conferir kit materializado contra sua origem e provar ausência de motor Python.

## 4. Implementação Mínima

Executar a reorganização de código e a movimentação integral dos acervos.
Atualizar imports, descoberta dos testes, identidade do pacote, ferramentas,
`mise.toml`, editor, licenças e documentação operacional. Ajustar os consumidores
atuais afetados nos dois repositórios, inclusive referências usadas pelos gates.
Não manter layouts paralelos, cópias dos acervos, aliases ou conversores.

Mover contratos/provas e atualizar os consumidores do caminho removido na mesma
entrega coordenada. Adicionar schemas/fixtures mínimos e documentação da
interface, além de `check:architecture`, `check:data-layout` e
`check:producer-contract`. Incorporar os dois primeiros a `check`.
Não implementar lógica de snapshot/build nesta fase nem devolver sucesso
fictício para o subcomando de produção ainda pendente.

Fixar os requisitos do produtor e atualizar a versão do pacote quando seu
conteúdo mudar. Preparação/instalação de dependências segue autorização vigente.
Os contratos de captura/build/supervisão que não pertencerem à interface definida
são retirados; não conservar versões paralelas para facilitar a mudança.

## 5. Quality Gate

Neste repositório, criar e executar:

```sh
mise run check:architecture
mise run check:data-layout
mise run check:producer-contract
```

Exigir grafo sem violações, interfaces explícitas, preservação dos acervos,
licenças corretas, dois editoriais validados separadamente e pacote instalado
fora do checkout. O gate de contrato exige matriz/DDL completos, casos
positivos/negativos e comparação do kit. Executar os testes Rails/Rust de
contrato adaptados, ainda sem recebimento operacional, e os
[gates comuns](contracts.md#disciplina-e-gates-comuns).
Registrar mapa de propriedade/imports, inventário da movimentação, destinos
dos contratos e hashes. Próxima: [P02](02-source-snapshot.md).
