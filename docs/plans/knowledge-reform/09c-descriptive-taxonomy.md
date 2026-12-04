# Fase 09c — Taxonomia Biológica Descritiva

Estado: concluída. Evidência: [validação 09c](validation-09c.md).
Dependência: [09b](09b-editorial-and-taxonomies.md).

## Invariantes E Fronteiras

Cada táxon é uma entidade classificatória com identidade e conteúdo próprios.
Os objetos editoriais referenciam o táxon por ID. A autoria admite incompletude;
a publicação exige os dados e documentos do locale selecionado. Não duplicar
entidades para lhes dar página, inferir relações de pastas, herdar conteúdo,
introduzir migrações, conversores ou mudanças no servidor/app.

Topologia: `life/taxonomies/biological/<nível>/{_entity.json,_content/<locale>.md}`;
objetos em `life/editorial/`. Dependências: perfis → envelope e contratos comuns;
validadores → contratos; exemplos/fontes → perfis. Nenhum contrato importa apps.

## Especificação → Contrato/Schema

[Taxonomias descritivas](../../descriptive-taxonomies.md) define resumo, página,
relações e incompletude. Usar o envelope existente, sem novos campos redundantes.
`life.taxon` usa `localizedContent.summary` e `editorial.documents`.
Publicação exige documento com description; o registro não pode remover esse
mínimo. `life.breed-classification` define o nível terminal `breeds`, ligado
por `taxonId` à espécie/subespécie; não recebe rank científico. Objetos de raças
usam `classification` com perfil `life.breed-classification`, sem duplicar o vínculo ao táxon. Há no máximo uma
classificação de raças por táxon. Seu documento segue o mesmo mínimo editorial.
Validar schemas antes de implementar regras.

## Teste → Implementação Mínima

Provar publicação de níveis sem objetos duplicados; relações de objetos e links
por ID; isolamento do conteúdo entre pai e filho; ausência/tradução/rascunho de
página; integridade dos recursos; classificação terminal de raças com pai
científico válido, unicidade, referências tipadas, contexto da variedade e seleção
fechada. Objetos de raças ficam somente em editorial. Exercitar todos os níveis de biological e seis
locales no teste, com rascunhos no oficial. Não completar fatos oficiais por inferência.
Adaptar fixtures e modelos ao contrato atual. Documentar a aplicação posterior
em conditions/substance, sem alterar os perfis desses domínios nesta fase.

## Quality Gate

```bash
mise run schemas:check
mise run check:life
mise run check:descriptive-taxonomies
mise run check:breed-classifications
mise run check:editorial
mise run check
mise run check:corpus
mise run check:publication
```

Executar `$validate-workspace` depois dos testes específicos. Registrar evidências,
revisar como auditor e atualizar o estado e a entrega da fase 10.
