# Contrato De Protocolos Reutilizáveis

`clinical.protocol` versão 1 é o primeiro perfil de molde em `clinical`.
A fase 09 estabelece a pasta `clinical/protocol/<nome-legível>/`, com identidade
no manifesto. Aplicações realizadas, agendamento e prescrição não são executados
pelo validador de autoria.

## Clinical E Instanciação No App

Todo conteúdo de `clinical` é um template: fornece uma organização padronizada
para o fluxo que o consome. Ao confirmar seu uso, o app materializa a estrutura
e os parâmetros necessários no banco privado, com identidade própria. No protocolo,
isso inclui a sequência, os períodos e as relações internas do molde aplicado.

A instância passa a pertencer ao app. O fluxo pode permitir que o usuário altere
sua organização e seus valores. A leitura e a edição dessa instância usam os
registros locais; os IDs do template e de suas etapas não governam sua estrutura.
Atualizar ou retirar o template do catálogo não reescreve a instância criada.

O ID do template identifica o conteúdo de conhecimento para seleção e distribuição.
Os IDs de etapas resolvem relações dentro do próprio molde, como `ending.fromStepId`.
Na instanciação, essas relações são materializadas na estrutura local. Referências
a produtos, substâncias e condições continuam relações de catálogo com seus
próprios contratos; não transformam a instância em um vínculo vivo com o molde.

A [ADR 012](plans/knowledge-reform/adr/012-clinical-templates.md) fixa essa fronteira.
A integração e os testes de independência da instância pertencem à futura
adaptação do servidor/app, após concluir esta reforma.

## Sequência E Identidade

`data.steps` é a sequência ordenada. Sua ordem aparece uma vez, no array; não há
`sortOrder` nem uma segunda lista de sucessores para manter. Cada etapa tem `id`
estável e `localizedContent.name`. O papel `kind` (`initial`, `continuation`,
`booster`) é opcional e só é informado quando a fonte o afirma; a posição não
fornece uma classificação clínica.
O ID da etapa é local ao molde. Reordenar muda a sequência, mas preserva a
identidade autoral e o destino de `ending.fromStepId`. Não usar posição, rótulo
ordinal ou hash para identificar uma etapa. Rótulos traduzidos não são quantidades
administradas. Esses IDs não identificam os registros da instância no app.

`intervalToNext` pertence à etapa de origem e informa a espera até o próximo
item. Esse significado é confirmado pelo autor. Não representa duração de
proteção, validade de medicamento ou idade do animal.

`ending` declara o encerramento da sequência:

- `kind: stop`: a última etapa encerra e não declara intervalo para sucessor.
- `kind: repeat`: a última etapa usa seu intervalo para retornar a `fromStepId`.
  `mode: continuous` é repetição explícita. `mode: finite` exige
  `additionalCycles`, número inteiro positivo de ciclos adicionais do segmento
  que começa em `fromStepId` e termina na última etapa.

Não há repetição por omissão. Em autoria, o último item pode ter um período
com encerramento ainda não declarado. Publicação exige `ending`, intervalos nas
transições e destino de retorno existente. `stop` com período final é contraditório
já na autoria. A sequência pode ter uma única etapa; repetir esse item exige
retorno explícito ao próprio ID. Isso descreve o molde, sem criar engine de execução.
Os períodos finais do acervo são revisados na fase 09; não se descarta um valor
ou presume uma repetição para eliminar a pendência.

## Tempo, Idade E Início

Período é um objeto com `basis`, `value` positivo e `unit`:

| Basis | Unidades | Valores |
| --- | --- | --- |
| `calendar` | `day`, `week`, `month`, `year` | Inteiro positivo; calendário civil gregoriano |
| `elapsed` | `s`, `min`, `h`, `d` | Número positivo; tempo decorrido em unidades UCUM |

Não existe conversão automática entre calendário e tempo decorrido. Mês e ano de
calendário não são números fixos de dias. A política de datas de fim de mês e fuso
pertence ao consumidor futuro; esta fase não calcula datas ou converte unidades.

Faixas temporais usam `basis`, `unit` e ao menos um de `min`/`max`, não negativos;
`min <= max`. Em calendário os limites são inteiros. Esse tipo também é canônico
para `features.measurements[*].context.age` de life, sem formato alternativo.
Idade, período entre etapas e duração têm campos diferentes.

`start` descreve a condição de início: `onUse` (confirmação do uso), `age` (faixa
etária com fonte) ou `condition` (condição referenciada com fonte). Não avalia um
paciente. `courseDuration`, opcional, declara duração do tratamento com período
e fonte. Repetição contínua e duração total finita são contraditórias neste
molde; não se cria parada implícita pela duração. Não derivar proteção biológica.

## Aplicabilidade E Alvos

`kind` começa com `vaccine` e `antiparasitic`. `applicability` lista `subject`
tipado (`life.taxon`, `life.breed`, `life.group`) e `sourceId`. Táxon direto precisa
ser aceito. Não resolver sinônimo ou extrair geografia do idioma.

`productOptions` lista alternativas medicinais por `productId`, `sourceId` e,
opcionalmente, `presentationId`. Não afirma equivalência clínica entre produtos.
Apresentação resolve no produto correto; componentes não são apresentações.
`substanceOptions` identifica alternativas por `substanceId` e fonte.
`indications` identifica condições por `conditionId` e fonte. Não há cópias dos
objetos ou relação inversa manual nas entidades de destino.

`steps[*].dosages`, quando informadas, exigem alvo tipado de produto/substância,
`amount` positivo com unidade e `sourceId`. O alvo pertence às opções do molde.
`perBodyMass` é denominador positivo explícito em kg/g; sua ausência representa
quantidade por aplicação, sem correção automática por peso. Uma quantidade
administrada pode ser fracionária, inclusive com unidade `1`; contagem de
embalagem tem outro contrato. Não há fórmula livre.
`route`, opcional em autoria e obrigatória ao publicar uma dosagem, seleciona um
conceito de `administration-routes`. Não calcular concentração, volume, potência,
equivalência sal/base ou quantidade a partir de rótulo ordinal. Quantidade de
embalagem e força do produto continuam campos distintos.

## Fontes, Revisão E Publicação

`data: {}` é rascunho válido. Qualquer referência presente resolve em autoria;
IDs de etapas e opções não podem se repetir. Campos desconhecidos são erros.

Publicação por ID/locale exige nome, tipo, fonte da definição, aplicabilidade,
ao menos uma opção de produto/substância, início, sequência, encerramento,
fonte e rótulo de cada etapa, intervalos das transições e revisão declarada.
`review` contém `reviewer`, `reviewedOn` e `sourceIds` locais. A ferramenta
verifica a declaração; não certifica revisão científica ou uso clínico.
Todos os alvos e dependências estruturadas pertencem à seleção.

Markdown e mídia são opcionais e seguem o [contrato editorial](editorial-contract.md).
Se presentes, sua revisão, locale, bibliografia, direitos e referências também
são verificados. O registro editorial inclui o perfil; seções opcionais não
viram requisito de preencher texto inexistente. Exemplos são exclusivamente
sintéticos e não são orientações de vacinação ou prescrição.

## Matriz De Referências

| Origem | Destino e escopo | Regra |
| --- | --- | --- |
| `definitionSourceId`, fontes das etapas/opções/revisão/tempo | `sources[*].id` local | Presente sempre resolve |
| `applicability[*].subject` | Entidade life global e perfil declarado | Táxon direto aceito; seleção fechada |
| `productOptions[*].productId` | `catalog.product` global | Produto medicinal |
| `productOptions[*].presentationId` | Apresentação local do produto | Referência qualificada; sem componente |
| `substanceOptions[*].substanceId` | `substance.definition` global | Seleção fechada |
| `indications[*].conditionId`, início por condição | `condition.monograph` global | Seleção e editorial da condição |
| `ending.fromStepId` | `steps[*].id` do mesmo protocolo | Existe; não depende da posição |
| `dosages[*].target` | Opção tipada do molde | Não aceitar outro alvo só por existir no acervo |
| `dosages[*].route` | Conceito de `administration-routes` | Eixo permite o perfil e opção existe |

Não há migration, conversor, compatibilidade, corpus intermediário ou adaptação
do servidor/app. A fase 09 reforma os registros ativos. DuckDB lê os JSON autorais
na fase 10. Gate: `schemas:check`, `check:protocols`, `check` via mise.
