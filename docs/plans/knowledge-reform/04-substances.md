# Fase 04 — Princípios Ativos E Substâncias

Dependência: [02](02-vocabularies-and-places.md). Seguir a ordem do índice; ler
apenas a parte de substâncias dos padrões e os tipos comuns utilizados.

## Especificação

Definir a identidade da substância independentemente de produtos que a utilizam.
Usar conceitos selecionados de FHIR R5 SubstanceDefinition, com ChEBI como
identificação opcional. A abrangência inclui substâncias químicas e biológicas;
nenhum código externo é obrigatório para que uma entidade exista.

Registrar a distinção entre denominação, identificador, classificação e relação
entre substâncias. Não assumir que nome parecido ou mesmo princípio terapêutico
torna duas formas químicas a mesma entidade.

## Contrato/Schema

- Substância com identidade, natureza, nomes/denominações contextualizados,
  identificadores externos, classificações e fontes.
- CAS, INN/DCI, DCB, ChEBI e ATCvet ocupam papéis apropriados; sistema e contexto
  não são eliminados para transformar tudo em aliases.
- Relações entre base/sal, componentes de mistura ou natureza biológica só são
  permitidas com tipos e significado definidos. Não exigir caracterização
  química que não se aplica a uma entidade biológica.
- Papel, quantidade e concentração no produto pertencem ao vínculo de
  composição da fase 06. O perfil da substância não armazena uma dose universal.
- Definir fonte e tipo de correspondência externa; classificação mais ampla
  não é identidade equivalente.

## Teste

Fixtures de pequena molécula; sal distinto da base; substância biológica sem
ChEBI; denominações de sistemas diferentes; mesma substância usada em dois
produtos sintéticos. Recusar identificador malformado, duplicação de identidade,
equivalência não tipada, concentração fora de contexto e relação para entidade
que não é substância.

Não acessar serviços externos durante testes. Exemplos clínicos são sintéticos
e claramente identificados, sem introduzir doses ou alegações no acervo.

## Implementação Mínima

Criar schema, regras específicas, modelo mínimo e exemplo enriquecido.
Registrar o mapeamento para FHIR e as limitações de ChEBI. Manter um manifesto
por entidade e não criar cache obrigatório de ontologia externa.

## Quality Gate — Árbitro Cego

```bash
mise run schemas:check
mise run check:substances
mise run check
```

Todos retornam 0; as fixtures provam identidade e papéis dos campos. Não há
inferência de equivalência por texto nem requisição de rede.

## Handoff

Registrar evidências em [state.md](state.md). Próxima fase:
[05 — Condições](05-conditions.md).
