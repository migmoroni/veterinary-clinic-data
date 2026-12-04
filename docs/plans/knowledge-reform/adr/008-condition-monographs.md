# ADR 008 — Monografias E Relações Clínicas Com Fonte

Status: adotado na fase 05.

## Decisão

`condition.monograph` identifica uma condição reutilizável e não um diagnóstico
de paciente. O perfil é próprio; FHIR Condition não define sua estrutura.
Táxons relevantes, agentes biológicos e substâncias causais têm relações distintas
com fontes locais e destinos tipados. Agentes biológicos são táxons aceitos,
sem criar outro perfil que duplique a identidade de life. Não há relação de
tratamento implícita a partir de causalidade.

A organização principal usa conceitos MeSH descritivos, conforme ADR 018.
Classificações contextualizadas usam condition-classifications com fonte e contexto. Contexto jurisdiction exige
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
O contrato editorial usa seções identificadas em CommonMark, com fonte associada
à descrição e bibliografia. A publicação verifica o documento no locale escolhido;
metadados completos não substituem a monografia. Não há inventário autoral de
seções ou leitor paralelo.

A fonte ativa permanece intacta até a fase 09. Fixtures e exemplos são sintéticos.
Não há download de terminologia, dependência nova ou adaptação de Rails nesta fase.
Contrato e referências: [conditions-contract.md](../../../conditions-contract.md).
