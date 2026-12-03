# ADR 012 — Templates Clínicos E Instâncias Locais

Status: adotado; semântica e nome de diretório confirmados pelo autor.

Todo conteúdo de `clinical` é um molde que fornece organização padronizada ao
fluxo consumidor. O protocolo é o primeiro perfil, `clinical.protocol`. Seus
objetos ficam em `clinical/protocol/editorial/`, com identidade própria.
A organização interna das pastas é livre.

Ao aplicar um molde, o app materializa sua estrutura e parâmetros no banco
privado, com identidade e relações próprias. No protocolo, isso inclui sequência,
períodos e eventuais retornos. O fluxo decide quais alterações o usuário pode
fazer na instância. A leitura da organização local independe de consultar o
molde ou suas etapas por ID; atualizações e retirada do template não reescrevem
instâncias existentes.

IDs de conteúdo identificam o molde para autoria, seleção e distribuição. IDs de
etapas são locais e resolvem relações internas, como `ending.fromStepId`.
Referências a produtos, substâncias e condições continuam relações de catálogo,
com política de disponibilidade tratada pelo consumidor.

Esta reforma define a fonte e a fronteira de consumo. Persistência, instanciação
e seus testes pertencem à futura adaptação do servidor/app, após concluir este
plano. Não criar motor de execução ou persistência de prontuário no repo de dados.

Contrato: [protocols-contract.md](../../../protocols-contract.md).
Handoff: [fase 10](../10-scale-and-handoff.md).
