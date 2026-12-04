# Fase 09b — Objetos E Taxonomias

Estado: concluída. Evidência: [validação 09b](validation-09b.md).

## Especificação

`editorial/` contém os objetos de cada domínio. A organização interna é livre;
a hierarquia taxonômica é uma convenção de autoria, sem valor referencial.
`taxonomies/` contém definições de classificações. Cada objeto declara as
classificações aplicáveis por ID. Nenhum pai ou rank é inferido do caminho.

## Contrato/Schema

- `life.taxon` define a classificação biológica em `life/taxonomies/biological/`,
  com os termos Darwin Core e IDs estáveis.
- `life.entry` representa objetos em `life/editorial/`, de qualquer grupo
  biológico, com `classification: {id, profile}` obrigatória. O destino pode ser
  um táxon de qualquer rank ou o nível descritivo `breeds`, inclusive com
  descendentes. Variações editoriais podem declarar `parentEntryId` de objeto
  da mesma classificação. A posição da pasta não define esses vínculos.
- Características classificatórias são seleções de `knowledge.vocabulary`.
  Braquicefalia e condição racial pertencem a eixos em `taxonomies/`.
- Todos os objetos, inclusive localidades e protocolos, ocupam `editorial/`.
  Vocabulários ocupam `taxonomies/` em seu domínio.
- Preservar nomes, IDs e fatos dos objetos mantidos. Campos científicos podem
  permanecer incompletos na autoria, com exigências de publicação explícitas.

## Teste

Provar que mover objetos e definições sem editar IDs mantém as relações;
recusar taxonomia em editorial e objeto em taxonomies; referências ausentes,
perfis incorretos, ciclos, ranks invertidos, seleção de agrupador visual e
classificações duplicadas. Validar dependências e traduções na publicação.

## Implementação Mínima

Ajustar schemas antes das regras; atualizar testes e exemplos; aplicar o
contrato às duas fontes e à documentação corrente. Usar somente os perfis atuais de animais, raças e definições taxonômicas. Não criar migrations, formatos intermediários ou fallback.
Não alterar a integração Rails/app nesta etapa.

## Quality Gate

```bash
mise run schemas:check
mise run check:life
mise run check
mise run check:corpus
mise run check:publication
```

Executar também `$validate-workspace` como gate geral final. Registrar resultados
e atualizar `state.md`; a fase 10 depende desta revisão.
