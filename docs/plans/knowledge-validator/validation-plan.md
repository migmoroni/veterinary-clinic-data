# Validação Documental Do Plano Do Motor

Revisão em 2026-12-04. Escopo: criar o plano do pacote único de validação e
alinhar seus pontos de entrada com o servidor.

## Verificações

Conferir links locais e âncoras nos dois repositórios, cinco passos obrigatórios
nas três fases, identidade do pacote, fronteiras, ordem de dependências e estados
pendentes. Conferir `git diff --check` e alterações limitadas a Markdown.
Relatório local: `/tmp/knowledge-validator-plan-review.json`.

Resultado: **PASS** — 24 documentos, 253 links locais e 13 fases com os cinco
passos obrigatórios. Sequência e estados estão coerentes nos dois repositórios.
`git diff --check` passou; as alterações estão limitadas a Markdown.

## Alcance

O [state](state.md) registra o aceite da [fase 01](validation-01.md) e aponta
para a extração na fase 02. O artefato de runtime permanece uma entrega pendente. A extração
preserva o contrato da fonte; sua validação existente não comprova o wheel.

Gates específicos e validate-workspace pertencem às fases implementadas. A
[validação do plano do servidor](../../../../veterinary-clinic/docs/plans/knowledge-server/validation-plan.md)
registra a mesma sequência e a delimitação das responsabilidades.
