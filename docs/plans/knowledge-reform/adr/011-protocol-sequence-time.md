# ADR 011 — Molde De Sequência E Intervalo Para O Próximo Item

Status: adotado na fase 08; semântica confirmada pelo autor.

O protocolo é um molde para organizar uma sequência ao confirmar seu uso no app.
Seus períodos são a espera entre o item de origem e o próximo item da sequência.
A confirmação está na [revisão temporal](../protocol-time-review.md).

O array de etapas é a única ordem autoral. IDs locais sobrevivem a reordenação
e tradução. `intervalToNext` informa a espera; `ending` declara parada ou retorno
a um ID local com repetição finita/contínua explícita. Não deduzir repetição anual
ou duração de proteção. Uma lacuna de sucessor é autoria incompleta e impede
publicação, preservando o período para revisão do acervo na fase 09.

Calendário civil e tempo decorrido têm tipos discriminados. Idade, intervalo e
duração ocupam campos próprios; não há conversão automática ou engine de datas.
O retorno resolve uma etapa dentro do próprio molde. A instância no banco do app
segue a [ADR 012](012-clinical-templates.md), com identidade e estrutura próprias.
Fontes e revisão são exigidas para publicação estrutural, que não certifica
adequação clínica.

Contrato: [protocols-contract.md](../../../protocols-contract.md).
