# Fase 03 — Life Com Darwin Core

Dependência: [02](02-vocabularies-and-places.md).
Contrato: [life-contract.md](../../life-contract.md).

## Especificação

Separar a classificação biológica dos objetos de animais e raças. `editorial/`
organiza objetos livremente; `taxonomies/` define classificações referenciáveis.
A hierarquia física é uma convenção de autoria, sem estabelecer relações.

## Contrato/Schema

- `life.taxon`: termos Darwin Core, pai e nome aceito distintos, fontes e ranks.
- `life.animal`: objeto de catálogo com `taxonId` explícito.
- `life.breed`: raça/variedade concreta com táxon e relação veterinária própria.
- Vocabulários: características selecionáveis por ID; escopo e cardinalidade.
- Características veterinárias: origem e medidas parciais, com unidades, fontes
  e contexto. Campos desconhecidos não são preenchidos por inferência.

## Teste

Validar referências entre arquivos, ranks, sinônimos, ciclos, identificação
externa e fontes. Mover e renomear objetos ou definições mantém relações.
Recusar definições em editorial, objetos em taxonomies, conceitos inexistentes,
agrupadores selecionados e classificação duplicada.

## Implementação Mínima

Schemas, regras, fixtures e modelos de autoria, sem importadores ou conversores.
Definição científica não contém medidas do animal. O objeto não copia a cadeia
de ancestrais.

## Quality Gate

```bash
mise run schemas:check
mise run check:life
mise run check
```

## Handoff

Atualizar `state.md`. Aplicação às fontes e validação transversal na
[revisão 09b](09b-editorial-and-taxonomies.md).
