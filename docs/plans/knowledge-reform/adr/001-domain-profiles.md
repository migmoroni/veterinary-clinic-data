# ADR 001 — Envelope Comum E Perfis Por Domínio

Status: adotado para o plano; implementação pendente.

## Contexto

O acervo reúne entidades científicas, comerciais, clínicas e editoriais com
semânticas distintas. A autoria precisa de relações verificáveis e padrões
reconhecidos, mantendo pequena a quantidade de informação técnica por registro.

## Decisão

Usar um envelope pequeno de identidade/versão/proveniência e corpos tipados por
perfil. Selecionar termos de Darwin Core, Schema.org, GS1, FHIR e SKOS conforme
o domínio, com extensões veterinárias explícitas. JSON Schema define a forma;
verificações específicas comprovam relações entre arquivos.

Cada relação tem um único campo canônico. Não repetir vínculos em um cabeçalho
genérico, não adotar EAV e não exigir JSON-LD/RDF na autoria. Usar padrões como
referência semântica não declara conformidade integral com sua serialização.

## Consequências

É possível ampliar um domínio sem obrigar os demais a carregar seus campos.
Precisamos manter schemas, mapeamentos e verificações pequenas, mas não um
motor genérico de transformação. Mapeamento para tabelas SQLite continua sendo
responsabilidade explícita do pipeline consumidor.

Detalhes e fontes: [padrões](../../../knowledge-standards.md) e
[contratos](../contracts.md).
