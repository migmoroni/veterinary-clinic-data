# Contrato Do Catálogo SQLite

Os fundamentos relacionais e numéricos têm [provas aprovadas](../../veterinary-clinic/docs/plans/knowledge-server/validation-02.md).
A implementação do produtor e a aceitação pelo hub estão pendentes nos planos
[knowledge-producer](plans/knowledge-producer/README.md) e
[knowledge-server](../../veterinary-clinic/docs/plans/knowledge-server/README.md).

O [DDL testado](../../veterinary-clinic/docs/plans/knowledge-server/contracts/catalog.sql)
e a [matriz](../../veterinary-clinic/docs/plans/knowledge-server/contracts/catalog-fields.json)
têm uma única origem física. P01 transfere esses arquivos e seus testes para
`src/vet_knowledge/contracts/catalog/`; este planejamento move apenas a documentação.
Hub e app recebem o kit declarativo fixado, sem manter outra origem editável.

## Identidade E Consulta

`application_id = 1447384139`, `user_version = 2`, tabelas `STRICT` e
`WITHOUT ROWID`. Cada arquivo contém um locale, sem fallback. `catalog_metadata`
registra somente versão, locale e digest lógico; revisão, horário, commit e hash
físico ficam no relatório externo. `entities.id` conserva a identidade global.
`profiles` fecha os 13 perfis e sua versão. As tabelas de domínio usam uma coluna
de perfil gerada e FK composta, impedindo especializar um produto como táxon.

IDs de fontes, conceitos, documentos, recursos, apresentações, autorizações,
componentes e etapas são locais. As PKs e FKs incluem o proprietário. Posições
preservam ordem, não substituem IDs. Relações tipadas apontam a `(id, profile)`;
relações de um domínio apontam à sua tabela. FKs diferidas são verificadas no
commit do catálogo inteiro. A ordem dos irmãos de conceitos inclui o pai nulo.

Não há JSON de domínio como substituto das relações. Ausências são NULL ou
ausência de linha; nenhum valor clínico é preenchido com zero ou texto vazio.
Nomes, aliases, resumos, apresentações, etapas, notas e documentos selecionam
apenas o locale do arquivo. Nomes científicos, sistemas, códigos e edições são
neutros. Registros de fontes mantêm seus textos originais e direitos declarados.

## Números Exatos

Números autorais são lidos pelo produtor com `decimal.Decimal`, diretamente dos
tokens JSON originais. O leitor JSON do DuckDB arredonda certos números mesmo
quando o destino é JSON ou VARCHAR; essas transformações não fornecem os valores
numéricos do catálogo. A prova com DuckDB 2.0.1 cobre fração de 39 dígitos, inteiro
acima de 2^53, mil dígitos e expoentes de dez mil.

O produtor omite as folhas numéricas da transformação tipada DuckDB e vincula os
coeficientes/expoentes exatos por proprietário e posição/caminho em tabela
temporária interna, limitada ao lote corrente. Os demais campos vêm dos arquivos
originais lidos pelo DuckDB. Não há reescrita dos JSON nem árvore editorial
intermediária. A prova de contrato já faz JSON original → relações DuckDB →
SQLite; a projeção completa dos 13 perfis é ativada em P03.

`numbers` representa um valor por coeficiente decimal inteiro e expoente de dez.
O coeficiente não tem zeros iniciais nem finais; zero é `0e0`. Exemplos:
`12.50 → 125e-1`, `1000 → 1e3`, `-0.125 → -125e-3`. A coluna `value` verifica
exatamente essa composição. Cada quantidade, intervalo, coordenada ou contagem
referencia esse texto; unidade e base temporal permanecem em colunas próprias.
Números fracionários nunca são REAL, nem arredondados para caber em INTEGER.

O contrato aceita até 1.000 dígitos significativos e expoente entre -10.000 e
10.000. Valores autorais fora dessa representação falham explicitamente no
produtor, antes da exportação. Os limites não alteram o que a autoria permite.
Conversão usa as tuplas de `Decimal`, sem `normalize()` dependente do contexto de
precisão. Contagens clínicas também usam essa representação; apenas posições,
versões e tamanhos técnicos limitados usam INTEGER de 64 bits. Limites semânticos
de quantidades e intervalos continuam sendo validados pelo motor; o produtor
compara o valor exato e a unidade com o original. Não há tolerância de teste.

Comparações numéricas requerem o valor decimal exato. Ordenar `value` como texto
ou fazer `CAST(... AS REAL)` não constitui comparação numérica válida. Os testes
incluem muitos dígitos, expoentes, limites, Unicode, NULL e rejeição de valores
não canônicos; o app recebe os pares exatos e define sua apresentação em H05.

## Digest Lógico

SHA-256 recebe `catalog-logical-v2\n`, o SHA-256 hexadecimal dos bytes do DDL
canônico, LF, o locale e LF. Para cada tabela exceto `catalog_metadata`, em ordem
ASCII de nome, acrescenta uma linha JSON `[nome, [colunas na ordem do DDL]]` e
uma linha JSON por registro, com seus valores nessa ordem. Registros são ordenados
pela PK completa com collation BINARY; colunas geradas também participam.
Cada linha usa JSON UTF-8 compacto, sem escape ASCII obrigatório, seguida de LF.
Só há string, INTEGER e NULL nas linhas; números autorais são textos canônicos.

O produtor e Rails usam o mesmo DDL e enquadramento. Caminhos de máquina, revisão,
commit, datas de execução, release e hash físico não entram no digest. Não se
inclui o próprio `content_digest`. O arquivo fechado recebe SHA-256 físico no
descritor externo. P03 verifica o resultado do produtor; H02 confronta o
digest pelos drivers nativos dos consumidores e exige DDL/constraints aprovados.
A identidade declarada de schema não dispensa essas provas.

## Matriz De Perfis E Campos

A [matriz verificável](../../veterinary-clinic/docs/plans/knowledge-server/contracts/catalog-fields.json) associa campos, relações,
tabelas, colunas e consultas. O gate confronta seus caminhos com os exemplos da
entrega e seus destinos com `PRAGMA table_xinfo`. Locales autorais são projetados
para uma linha localizada, não multiplicados em colunas por idioma.

| Perfil | Tabelas principais | Consulta do consumidor |
| --- | --- | --- |
| `knowledge.vocabulary` | `vocabularies`, `concepts`, `concept_matches`, `selections` | Árvore, rótulos e filtros por conceitos qualificados |
| `geo.place` | `places` | Jurisdição, ancestralidade e coordenadas exatas |
| `life.taxon` | `life_taxa` | Ancestralidade científica, aceito, sinônimos e página |
| `life.breed-classification` | `breed_classifications` | Nível descritivo de raças e seu táxon científico |
| `life.entry` | `life_entries`, `life_origins`, `life_measurements` | Objetos por classificação e características, sem limitar rank |
| `substance.definition` | `substances`, `substance_names`, `substance_classifications`, `substance_relationships` | Substâncias por nome, ATCvet, MeSH/ChEBI e relações |
| `knowledge.mesh-concept` | `mesh_concepts`, `mesh_broaders`, `mesh_tree_numbers` | Um descritor compartilhado entre condições e substâncias |
| `substance.chebi-class` | `chebi_classes`, `chebi_relations` | Classes isA e papéis hasRole, com múltiplos pais |
| `condition.monograph` | `conditions`, `condition_taxa`, `condition_substances`, `condition_mesh` | Condições por classificação, táxon, agente e substância causal |
| `catalog.organization` | `organizations`, `organization_contacts`, `organization_places` | Fabricante/autoridade, contato e abrangência |
| `catalog.product` | `products`, `product_components`, `product_presentations`, `product_authorizations`, `product_regulatory` | Produto individual, composição, apresentação e regulação contextual |
| `catalog.regulatory-concept` | `regulatory_concepts`, `regulatory_jurisdictions`, `regulatory_broaders` | Sistema/edição, autoridade, jurisdição e hierarquia |
| `clinical.protocol` | `protocols`, `protocol_steps`, `protocol_dosages`, `protocol_starts`, `protocol_endings` | Ler o molde ordenado e materializar uma cópia privada independente |

Envelope, identificadores, fontes, aliases e correspondências usam tabelas
comuns. `documents`, `document_sections`, `section_sources` e
`document_references` cobrem páginas de qualquer proprietário, incluindo táxons.
`resources`, seus créditos/fontes e `resource_variants` preservam identidade local
e variantes; `media_objects` referencia bytes externos por SHA-256 e tamanho.
Caminhos autorais e seus hashes ficam na revisão, sem vazar paths no catálogo.

`content_licenses` identifica o conjunto de origem e sua licença/aviso, conforme
o LICENSE capturado: CC BY-SA 4.0 para taxonomias/teste e CC BY-NC-SA 4.0 para
knowledge. Licenças e créditos de terceiros em fontes e recursos permanecem
distintos. A composição não atribui uma licença única a todos os materiais.


## Revisão, Seleção E Relatório

O produtor captura taxonomias e um editorial, registro de seções e LICENSE,
preservando os originais e seus hashes. A revisão identifica arquivos e motor;
P01 fecha seu schema e enquadramento no contrato operacional do produtor.
Esse ID não entra no digest lógico localizado do SQLite.

Build usa revisão, locales e seleção explícita com `require-explicit`. Todas
as dependências publicáveis precisam estar incluídas. O motor preserva seus
diagnósticos; a execução distingue fonte inválida, limite, falha de leitura,
disco, timeout e cancelamento. P02/P05 comprovam captura e budgets do processo.

O relatório externo registra proveniência e hashes físicos após fechar os
arquivos. O [contrato de artefatos](knowledge-artifact-contract.md) define o
conjunto entregue. Recebimento/publicação não altera os catálogos produzidos.
O hub reabre com SQLite nativo e confere identidade, DDL e integridade.

## Banco Privado E Aceite Do App

O banco privado guarda IDs públicos e fatos próprios, sem FK entre arquivos.
Uma retirada torna a resolução indisponível, mantendo ID e fatos. Não inventar
equivalências entre UUIDs internos e IDs editoriais. O
[inventário dos consumidores](../../veterinary-clinic/docs/plans/knowledge-server/app-consumers.md)
orienta DDLs/tipos/queries em H05, sem converter bancos existentes por inferência.

Aplicar `clinical.protocol` cria IDs, etapas, períodos e opções privados.
Alterar ou retirar o catálogo não altera a instância. H05 testa aplicação,
edição independente e reabertura offline; H06 compara bytes/fatos privados
antes/depois da atualização pública.
