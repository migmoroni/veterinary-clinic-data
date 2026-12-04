# 09e — Regulação De Produtos

## Invariantes E Fronteiras

O domínio regulatório pertence a catalog/products. Substâncias mantêm identidade,
ciência e classificações MeSH/ChEBI. Conceitos descritivos ocupam pastas próprias
sob catalog/products/taxonomies/regulatory/, com manifesto e Markdown. Produtos
referenciam conceitos, jurisdição e autoridade; nunca inferem condição comercial
da composição. A fonte permanece JSON/Markdown diretamente legível pelo DuckDB.

O grafo é produto → conceito regulatório → autoridade/lugares e conceitos mais
amplos. Autorizações e apresentações têm IDs locais ao produto. O app, o servidor
e seu SQLite não mudam nesta fase. Não há dependência nova, migration, leitor de
compatibilidade, corpus intermediário ou motor de decisão jurídica.

## Especificação

- catalog.regulatory-concept guarda sistema, código, origem do código, edição,
  tipo, modo de atribuição, autoridade, jurisdições cobertas e fonte. Pais são
  explícitos e acíclicos. Resumos por apresentação não equivalem a condições diretas.
- catalog.product.data.regulatory guarda conceito, país/região, autoridade,
  fonte da atribuição, data da verificação e escopo explícito de produto ou
  apresentações. Vigência e vínculo à autorização são opcionais quando conhecidos.
- Autorizações têm id local. Referenciá-las exige jurisdição/autoridade/escopo
  compatíveis. Datas inválidas, colisões e atribuições incompatíveis são erros.
- Autoria incompleta é válida. Publicação exige documento revisado no idioma,
  descrição, referências e fechamento das dependências. Desconhecido não significa
  livre, permitido ou não controlado. Notas não são condições executáveis.
- Conceitos oficiais e termos locais fundamentados em normas são identificados
  distintamente. Listas não se fundem por tradução, país ou autoridade.

## Contrato → Testes → Implementação

1. Validar schemas fechados antes da lógica: mise run schemas:check.
2. Escrever testes de estrutura, escopos, fontes, jurisdições, autorizações,
   datas, conflitos, independência da substância, publicação e acervos reais.
3. Implementar inspeção/referências e índice compacto de integridade.
4. Retirar o vocabulário regulatório de substance e seus consumidores correntes;
   cadastrar os conceitos em products e exemplos rigorosos no acervo de teste.
5. Atualizar contrato, guia de autoria, ADR e estado.

## Quality Gate

mise run check:product-regulatory, mise run check:catalog, mise run check:corpus,
mise run check:publication e mise run check devem retornar zero, sem skips.
Em seguida executar validate-workspace no repositório do app e registrar cada
comando. A autorização já concedida permite corrigir falhas encontradas no plano.

## Estado

Concluída. Os 39 testes específicos, 516 testes dos dados e 14 verificações
gerais passaram. Evidências e prontidão editorial: [validação 09e](validation-09e.md).
