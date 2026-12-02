# ADR 008 — Monografias E Relações Clínicas Com Fonte

Status: adotado na fase 05.

## Decisão

`condition.monograph` identifica uma condição reutilizável e não um diagnóstico
de paciente. O perfil é próprio; FHIR Condition não define sua estrutura.
Táxons relevantes, agentes biológicos e substâncias causais têm relações distintas
com fontes locais e destinos tipados. Agentes biológicos são táxons aceitos,
sem criar outro perfil que duplique a identidade de life. Não há relação de
tratamento implícita a partir de causalidade.

Natureza editorial usa o vocabulário condition-types; classificações usam
condition-classifications com fonte e contexto. Contexto jurisdiction exige
lugares e data, enquanto general é uma afirmação geral explícita e revisável.
A adequação do contexto é responsabilidade editorial; não inferir obrigações
legais do idioma nem declarar revisão de legislação por teste estrutural.

Códigos são opcionais. Correspondências externas exigem relação explícita e
sistema/código/edição/fonte. SNOMED/VetSCT usa URI canônica e edição datada;
a fonte registra origem e condições de uso. As verificações são offline e não
certificam existência do conceito, equivalência clínica ou direito de distribuição.

## Consequências

O roteiro editorial inclui descrição, sinais, diagnóstico, manejo, prevenção e
referências. Descrição e referências são exigidas por locale na publicação.
A fase 07 define a sintaxe e implementa a comprovação dos documentos; não se
cria agora um resumo estruturado ou inventário manual de seções para substituí-la.
Até essa comprovação existir, o gate recusa publicação de condições, mesmo com
metadados completos. O handoff da fase 07 troca essa barreira pela verificação
efetiva; não há dois formatos de autoria ou leitor de compatibilidade.

A fonte ativa permanece intacta até a fase 09. Fixtures e exemplos são sintéticos.
Não há download de terminologia, dependência nova ou adaptação de Rails nesta fase.
Contrato e referências: [conditions-contract.md](../../../conditions-contract.md).
