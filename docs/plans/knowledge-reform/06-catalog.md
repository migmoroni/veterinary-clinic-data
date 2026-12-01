# Fase 06 — Fabricantes E Produtos

Dependências: [03](03-life.md), [04](04-substances.md), [05](05-conditions.md).

## Especificação

Definir primeiro a organização referenciada e depois a unidade de identidade do
produto: produto comercial, formulação e apresentação não podem se confundir.
Usar Schema.org/GS1 para o catálogo e conceitos selecionados FHIR/IDMP para o
perfil medicinal. Produto comum não recebe campos farmacológicos obrigatórios.

Fechar exemplos concretos antes dos schemas: organização com vários papéis,
produto não medicinal, medicamento combinado, formulação distinta e diferentes
embalagens da mesma formulação. Decidir por esses exemplos quais subitens têm
IDs locais qualificados e quais têm identidade independente, sem duplicar
monografias para representar apenas tamanho de embalagem.

## Contrato/Schema

- Organização: identidade, nomes, identificadores, contatos e localização
  aplicável. Fabricante, marca, titular de registro e distribuidor são papéis
  distintos nos vínculos do produto; GLN não é obrigatório.
- Produto: identidade estável, tipo, nome, classificações por eixo, organizações
  relacionadas, disponibilidade comercial e apresentações identificáveis.
- Perfil medicinal: forma, vias, composição e contextos de uso. Componentes
  referenciam substâncias e informam papel e concentração quando conhecidos.
  Distinguir razão/concentração, quantidade da embalagem e dose clínica.
- GTIN é string validada e ligado à unidade comercial correta. Registros
  regulatórios declaram sistema/autoridade, jurisdição e contexto, sem campos
  fixos diferentes no schema para cada país.
- Aplicabilidade usa táxons/condições ou conceitos de alvo explicitamente
  tipados. Não duplicar doenças como simples strings sem identidade.
- IDs de apresentações e composição têm escopo e estabilidade documentados;
  reordenar ou traduzir não os substitui. Composição diferente exige identidade
  coerente, não apenas alteração silenciosa de rótulo.

## Teste

Provar uma organização reutilizada em múltiplos produtos; organizações diferentes
para fabricante e marca; produto comum; medicamento com vários ingredientes;
mesmo ingrediente com concentrações diferentes; múltiplas apresentações e GTIN
com zeros iniciais. Testar pelo menos duas jurisdições e um produto sem GTIN.

Recusar papéis incompatíveis, FK para perfil errado, duplicação de GTIN no mesmo
escopo, composição ambígua, unidades incompatíveis, classificação do eixo errado
e contradição entre apresentação e formulação. Alterar a ordem de apresentações
não muda suas referências.

## Implementação Mínima

Criar schemas, verificações específicas, modelos mínimo/enriquecido e fixtures
dos casos definidos. Não implementar recursos de estoque, venda, lote,
farmacovigilância, prescrição ou exportação FHIR.

## Quality Gate — Árbitro Cego

```bash
mise run schemas:check
mise run check:catalog
mise run check
```

Todos retornam 0; as provas cobrem os vínculos de composição e apresentação,
além das referências simples. O catálogo não depende de copiar dados completos
de fabricantes ou substâncias em cada produto.

## Handoff

Registrar em [state.md](state.md) a unidade de identidade escolhida e sua matriz
de referências. Próxima fase: [07 — Editorial e mídia](07-editorial-and-media.md).
