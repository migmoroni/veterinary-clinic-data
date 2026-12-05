# Composição Da Fonte De Conhecimento

Uma coleção tem três pastas irmãs. `knowledge-taxonomies/` contém somente as
taxonomias compartilhadas; `knowledge/` contém objetos oficiais; `knowledge-test/`
contém objetos demonstrativos. A seleção combina a primeira com exatamente um
editorial, formando um catálogo com identidade global e referências entre fontes.

```text
veterinary-clinic-data/
  knowledge-taxonomies/
    _standards/sections.json
    biomedical/life/taxonomies/biological/...
    biomedical/substance/taxonomies/{mesh,chebi}/...
    biomedical/conditions/taxonomies/{mesh,classifications}/...
    catalog/products/taxonomies/...
  knowledge/<domínio>/editorial/...
  knowledge-test/<domínio>/editorial/...
```

Cada classificação mantém `_entity.json`, `_content/` e `_media/` junto de seu
proprietário. Objetos mantêm a mesma organização em seu editorial. Nomes de pastas
não geram relações: IDs e referências explícitas continuam sendo o contrato.
O registro de seções é único em `knowledge-taxonomies/_standards/sections.json`;
`authoring/sections.json` é o modelo de autoria desse registro.

## Interface E Invariantes

A API `vet_knowledge.api.validate` recebe um `AuthoringRequest` ou
`PublicationRequest`. A CLI `python -m vet_knowledge validate --root` seleciona
a pasta editorial chamada `knowledge` ou `knowledge-test`. A pasta irmã `knowledge-taxonomies` é
obrigatória. Ambas são diretórios reais, sem symlinks nos ancestrais ou conteúdo.
Fontes vazias são permitidas individualmente; uma composição sem entidades falha.
Não é permitido combinar os dois editoriais na mesma execução.

O leitor enumera somente as duas fontes selecionadas e lê seus arquivos originais
diretamente. Diagnósticos, inventários de mídia e caminhos de manifestos incluem
o nome da fonte, relativos à pasta comum. Limites de descoberta são globais à
composição. O mesmo ID em dois arquivos falha, mesmo se os bytes forem iguais.
Nenhuma fonte sobrescreve outra. Dependências e fechamento de publicação são
resolvidos sobre o índice único, preservando locale, documentos e segurança de mídia.

Perfis classificatórios (`knowledge.vocabulary`, `life.taxon`,
`life.breed-classification`, `knowledge.mesh-concept`, `substance.chebi-class`,
`catalog.regulatory-concept`) pertencem a `knowledge-taxonomies` e `taxonomies/`.
Objetos pertencem ao editorial selecionado; classificações não podem ser copiadas
para ele. Regras de domínio continuam exigindo a localização correspondente. MeSH usa
knowledge.mesh-concept nos domínios substance e conditions, com código único
e referências entre ambos; nenhuma cópia de conceito é criada por domínio.
Autoridades regulatórias e localidades são objetos: cada editorial fornece as
identidades referenciadas pelas taxonomias compartilhadas.

Markdown e mídia usam caminhos locais ao proprietário; referências a entidades
podem atravessar fontes por ID. Saídas operacionais ficam fora das três fontes.
Autoria incompleta é permitida; publicação exige o fechamento e o idioma pedidos.

## Dependências E Consumo

Descoberta segura → leitura JSON original → schemas e índices de domínio →
referências/publicação. O índice editorial lê Markdown e mídia no local original.
Não há corpus intermediário, conversão de versões, fallback ou cópia operacional.

Na prova DuckDB e no produtor completo, o par selecionado fornece entradas diretas
para um único SQLite. A adaptação do servidor/app pertence à entrega posterior
do contrato. A separação de pastas não define dois bancos nem dois pacotes.
