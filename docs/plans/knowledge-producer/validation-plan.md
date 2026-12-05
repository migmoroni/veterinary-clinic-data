# Validação Documental Do Plano Do Produtor

Data: 2026-12-05. Escopo: planos, fronteiras e links; implementação pendente.

## Itens De Auditoria

- Invariantes, topologia e dependências unidirecionais em [contracts.md](contracts.md).
- Sete fases separadas, cada uma com especificação, contrato/schema, teste,
  implementação mínima e quality gate executável a entregar.
- Próxima ação única P01; P07 entrega ao hub antes de H02. Sem ciclo de execução.
- SQLite, validação e produção têm um proprietário; o hub recebe pacote/kit declarativo.
- Duas imagens, entrada somente leitura, outbox/estado externos e operação local.
- Rascunhos, IDs, templates independentes, números exatos, idiomas, mídias e direitos preservados.
- Gates gerais previstos sem instalação automática, skips ou inferência de aceite.

Resultado: **PASS** — 66 documentos presentes conferidos na árvore de trabalho,
12 documentos substituídos/removidos, 525 links locais e 19 âncoras válidos.
As 14 fases têm os cinco passos obrigatórios e comandos de gate; o grafo de
fases não tem ciclos e a próxima execução é P01.

A auditoria do mapa confirma os 13 perfis com proprietário único em
7 módulos de domínio e um grafo planejado de 17 módulos/entradas sem ciclos.
P01 contém os gates de arquitetura/layout; P02–P07 os exigem pelos gates comuns.
Acervos sob `data/`, licença de conteúdo e mounts estão alinhados entre fases.
A verificação é documental; não afirma que o código já segue esse grafo.

`git diff --check` passou nos dois repositórios. Somente Markdown de planos foi
alterado nesta ampliação, e o hash do DDL permanece íntegro.
`PYTHONDONTWRITEBYTECODE=1 mise run check:handoff` retornou validade verdadeira,
sem erros (exit 0), sobre o layout operacional existente.
Relatórios: `/tmp/knowledge-producer-planning/review.json` e
`/tmp/knowledge-modular-plan/modularity-review.json`.

## Limites

Somente documentação é alterada. A geração SQLite completa, kit declarativo,
imagem do produtor, recebimento no hub e ensaio conjunto ainda não têm aceite.
O [state](state.md) registra essa distinção. A skill validate-workspace é gate
das implementações, conforme [contratos](contracts.md#disciplina-e-gates-comuns).
