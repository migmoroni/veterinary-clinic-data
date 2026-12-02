# ADR 005 — Vocabulários Por Eixo E Identidade Geográfica

Status: adotado na fase 02.

## Decisão

Vocabulários usam nós aninhados com `children` como única autoria do parentesco.
Grupos e opções são distintos; referências de conceito levam vocabulário e ID
local. Cada eixo define escopo e cardinalidade; o perfil consumidor fixa o eixo
permitido no campo. Sua semântica clínica é fechada na fase de cada domínio.

Correspondências entre vocabulários são relações entre conceitos, sem fusão de
IDs ou autoria da inversa. Listas/árvores locais recebem restrições verificáveis
sem afirmar conformidade RDF/SKOS integral.

Códigos ISO ficam em `identifiers`, distintos do ID interno. Um subconjunto
revisado valida códigos efetivamente usados, sem importar listas mundiais.
Geografia possui relações próprias e coordenadas WGS 84. Origem variável ou
explicitamente desconhecida é estado da informação, sem criar um lugar.

## Consequências

A autoria preserva árvores úteis e opções pequenas por eixo. Regras de conjunto
resolvem referências tipadas, seleção, ciclos e consistência de código/país.
Os índices usados nessa verificação são temporários e não substituem o JSON
que o DuckDB lerá. Dados reais permanecem reservados à reforma da fase 09.

Contrato e matriz: [shared-contract.md](../../../shared-contract.md).
