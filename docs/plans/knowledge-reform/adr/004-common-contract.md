# ADR 004 — Identidade Global E Contratos Locais

Status: adotado e implementado na fase 01.

## Decisão

IDs de entidades são globais, opacos e independentes de perfil, pasta e nome.
Fontes têm IDs locais à entidade. Subitens de domínio têm seu escopo definido
pelo respectivo perfil. Preservamos mapas de textos por campo e locale.

Cada perfil possui uma única versão vigente no registro. O envelope não dá
liberdade ao corpo: cada perfil fecha seu próprio `data`. Perfis sintéticos
ficam fora do registro de produção e não são selecionáveis pela CLI do acervo.

Schemas usam referências relativas a arquivos locais, compatíveis com edição
local. A validação usa registro fechado e não resolve referências pela rede.
Não é necessário cadastrar um domínio HTTP de schemas nem manter suas cópias
embutidas em configurações de editor.

A publicação recebe uma seleção explícita, fechada sob suas dependências, e
um locale; não adiciona dependências ou traduções silenciosamente. Autoria
aceita tradução incompleta, mantendo integridade das referências presentes.

## Consequências

Mover pastas ou corrigir textos preserva identidade. O consumidor pode usar o
ID público sem incluir o caminho. Novos perfis acrescentam regras específicas,
sem uma DSL de relações. O contrato técnico fica em
[common-contract.md](../../../common-contract.md).

O snippet de autoria fica em `.vscode/knowledge.code-snippets`, onde o editor
o reconhece automaticamente. Ele usa a variável nativa `UUID`; modelos de
entidade são testados contra os schemas, sem inventários autorais.
