# Fase 02 — Vocabulários E Localidades

Dependência: [01](01-common-contract.md). Esta fase entrega os dados de referência
compartilhados que os demais perfis precisam resolver.

## Especificação

Definir vocabulários controlados pequenos e localidades reutilizáveis, mantendo
seus contextos editoriais. Inspecionar `taxonomies/` e `geo/places/editorial/` apenas para
fechar os casos de contrato. Não reformar ainda os registros ativos.

Separar conceitos selecionáveis, agrupadores e rótulos de interface. Um eixo
como via de administração não deve ser confundido com tipo de produto só porque
ambos aparecem em classificações. Não deduzir pais por prefixos de chaves.

## Contrato/Schema

- Vocabulário: ID, escopo, finalidade, conceitos identificáveis, rótulos por
  locale e relações inspiradas em SKOS. Definir árvore/lista e cardinalidade
  de seleção por eixo; hierarquia com múltiplos pais só quando necessária.
- Manter uma única representação autoral do parentesco do vocabulário. Se usar
  `children`, não exigir também `parentId`; ordem editorial não cria identidade.
- Localidade: identidade interna, tipo, nomes, pai opcional, códigos ISO e
  coordenadas opcionais com sistema/unidade definidos. Alpha-2 usa maiúsculas;
  IDs internos existentes não se tornam códigos de país por convenção.
- Relações de cobertura/jurisdição/origem têm tipos distintos. Resolver o caso
  “origem variável” como estado de uma informação, não como lugar geográfico.
- Fechar unicidade de conceitos, referências qualificadas pelo vocabulário,
  ausência de ciclos e papel de cada conceito usado pelos outros domínios.

## Teste

Provar rótulo traduzido sem troca de identidade; referência entre vocabulários;
duas opções de eixos diferentes; agrupador não selecionável; colisão de ID;
termo inexistente; ciclo; cardinalidade incorreta; código ISO inválido;
subdivisão/país distintos; coordenada fora dos limites; origem variável sem
falsa localidade. Diferenciar ID interno `br` de código externo `BR` nas fixtures.

## Implementação Mínima

Criar schemas de vocabulário e localidade, regras específicas, fixtures e modelos
em `authoring/`. Registrar os termos SKOS e os códigos/unidades efetivamente
usados, com fonte e data. Não importar ontologias ou listas mundiais inteiras
para validar uma necessidade pequena.

Documentar a matriz dos eixos de classificação. O perfil de `life` será definido
na fase 03; não recriar sua árvore biológica como vocabulário genérico nesta fase.

## Quality Gate — Árbitro Cego

```bash
mise run schemas:check
mise run check:shared
mise run check
```

Os três comandos retornam 0; a suíte comprova resolução por tipo e escopo, não
apenas existência de uma string. Fixtures inválidas são recusadas com o campo
e o destino problemático. A fonte ativa continua inalterada.

## Handoff

Atualizar [state.md](state.md) com schemas e matriz de referências aprovados.
Próxima fase: [03 — Life](03-life.md).
