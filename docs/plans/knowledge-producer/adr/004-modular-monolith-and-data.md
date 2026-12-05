# ADR 004 — Monólito Modular E Acervos Sob data/

Status: adotada; reorganização e gates pendentes em P01.

## Decisão

O motor é um monólito modular dentro de `vet-knowledge`: um pacote Python,
uma CLI, uma versão e uma imagem. Domínios, leitura/captura, conteúdo editorial,
armazenamento e artefatos têm interfaces públicas e dependências acíclicas.
`application` coordena a validação e a produção; regras/projeções pertencem ao
domínio e os drivers pertencem a `storage`. O
[mapa de arquitetura](../architecture.md) define responsabilidades e imports.

Os três acervos ficam sob `data/`: `knowledge`, `knowledge-test` e
`knowledge-taxonomies`. Cada execução escolhe um editorial e as taxonomias.
A licença de conteúdo fica em `data/LICENSE.md`; MIT continua no `LICENSE.md`
da raiz, que aponta os escopos de conteúdo. IDs, referências, organização interna
e nomes lógicos das fontes são independentes do prefixo físico `data/`.

## Motivo E Consequências

As etapas compartilham contratos e compõem uma operação local de produção.
Fronteiras verificáveis permitem expandir os domínios e o processamento mantendo
uma única implementação. Não exigem serviços internos, rede, filas adicionais
ou instalações separadas por módulo.

P01 reorganiza o código existente e os acervos, ajusta todos os consumidores de
caminhos/imports afetados e comprova preservação de conteúdo e comportamento.
Os gates de arquitetura/layout continuam obrigatórios nas fases seguintes.
Módulos de produção surgem conforme suas capacidades são implementadas.

A pasta sincronizada de entrada pode ser montada diretamente como raiz da
composição, somente leitura; geração e temporários ficam fora dela. Acervos
não entram no wheel/imagem. Hub e app consomem contratos/artefatos, sem importar
módulos do motor. As duas imagens e a sequência P01 → P07 → H02 → H07 permanecem.
