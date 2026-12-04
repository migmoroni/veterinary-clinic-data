# Modelos De Protocolos

O [contrato de protocolos](../../../docs/protocols-contract.md) define sequência,
intervalos, encerramento, população, quantidades e revisão. Os exemplos são
sintéticos e não indicam uma conduta clínica. A revisão declarada na fixture
não corresponde a uma revisão científica real.

Todo `clinical` fornece moldes. Ao aplicar um protocolo, o app materializa a
estrutura e os períodos no banco privado, com IDs próprios. A instância pode ser
editada conforme o fluxo e mantém sua organização independentemente de mudanças
ou retirada do molde. IDs de etapas servem às relações internas da autoria.

`minimal/knowledge` demonstra identidade em rascunho, sem inventar sequência,
produtos, tradução ou períodos. Para criar uma entidade real, usar ID novo.

`enriched/knowledge` reúne dois moldes completos (parada e retorno finito), um
rascunho e suas dependências. A ordem do array é a sequência; a etapa de origem
informa `intervalToNext`. O último item com parada não tem intervalo de saída.
O retorno declara `fromStepId`, `mode` e, quando finito, `additionalCycles`.

```bash
mise run knowledge:check -- --root authoring/examples/protocols/minimal/knowledge --mode authoring
mise run knowledge:check -- --root authoring/examples/protocols/enriched/knowledge --mode authoring
```

Para publicar uma seleção real, informar todos os IDs e o locale desejado.
Selecionar um rascunho falha explicitamente; o validador não o omite. Exemplos
estruturais aprovados não se tornam instruções clínicas para um paciente.

Cada exemplo completo usa um par de pastas irmãs: `knowledge/` para objetos
e `knowledge-taxonomies/` para classificações e registro de seções. Valide
com `--root <exemplo>/knowledge`; mantenha o par ao copiar um exemplo.
