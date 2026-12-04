# Contrato Comum De Autoria

Contrato comum validado pelo metaschema Draft 2020-12. Os perfis dos domínios
são definidos nas fases seguintes. Os perfis compartilhados vigentes estão em
[shared-contract.md](shared-contract.md), e os perfis life em
[life-contract.md](life-contract.md). Substâncias seguem
[substances-contract.md](substances-contract.md), e condições
[conditions-contract.md](conditions-contract.md). Organizações e produtos seguem
[catalog-contract.md](catalog-contract.md), e protocolos
[protocols-contract.md](protocols-contract.md). Os acervos oficial e de teste
seguem o mesmo contrato.
Os exemplos de teste não são fonte de produção.

## Identidade E Envelope

`_entity.json` é um objeto JSON UTF-8, com `id`, `profile`, `schemaVersion`,
`data` e `localizedContent`. Aceita opcionalmente `identifiers`, `sources` e `editorial`.
Outros campos são erros. Documentos e recursos seguem o
[contrato editorial](editorial-contract.md). Cada perfil fecha também os campos de `data`.

IDs de entidades são únicos em toda a fonte e sensíveis a maiúsculas. Aceitam
1–200 caracteres ASCII: letra ou número inicial, seguidos de letras, números,
ponto, hífen, sublinhado ou dois-pontos. São valores opacos; pontos não criam
ancestrais. IDs existentes compatíveis são preservados. Para uma entidade nova,
usar UUID aleatório é uma opção prática. Nunca gerar ID de nome, caminho ou hash.

IDs de fontes são únicos apenas dentro de uma entidade. IDs de conceitos,
subitens editoriais e etapas têm seus escopos fixados pelos respectivos perfis.
Referências entre entidades são tipadas por `profile` e `id`, ou por campos de
ID cujo destino é fixado pelo perfil. Não levam uma cópia do objeto de destino.

`schemaVersion` é a versão inteira do contrato do perfil. Não registra alterações
no conteúdo. O registro `src/vet_knowledge/contracts/knowledge/profiles.json` aceita uma única
versão vigente por perfil; perfil ou versão não registrados são erros. Versões
de pacotes e revisões da fonte pertencem ao consumidor futuro.

## Textos, Ausência E Proveniência

Mantemos os mapas por campo: `localizedContent.name` contém nomes por locale;
`aliases` contém listas e `summary` contém textos curtos, quando presentes.
Os seis locales permitidos são `pt-BR`, `pt-PT`, `gn-PY`, `en-US`, `es-ES` e
`fr-FR`. A ordem das chaves não tem significado. `name: {}` é autoria incompleta;
um nome preenchido não pode ser vazio nem conter somente espaços. Uma lista
vazia de aliases representa ausência de aliases; não é uma tradução de nome.

Campo opcional ausente significa informação não declarada. `null` não é aceito
pelos tipos comuns. Informação explicitamente desconhecida exige um estado
específico no perfil que a utiliza, sem placeholder. Não deduzir equivalência
entre ausência, desconhecimento e uma coleção vazia.

Identificador externo contém `system` como URI absoluta HTTP, HTTPS ou URN
(subconjunto aceito pelo contrato) e `value` como texto;
`version` e `sourceId` são opcionais. O código é texto, preservando zeros iniciais.
Identificador não é classificação nem correspondência aproximada. `sourceId`
aponta para uma fonte da própria entidade. Uma fonte exige `id` e `title`;
URL, autores, licença, data de publicação e data de acesso são enriquecimentos
opcionais. Datas completas usam ISO 8601 (`YYYY-MM-DD`). Ano isolado não é
convertido em data inventada. URLs são identificadores, nunca downloads.

Quantidades têm `value` numérico finito e `unit` UCUM. Intervalos têm `unit` e
ao menos um de `min`/`max`; quando ambos existem, `min <= max`. A lista inicial
de unidades está em `common/unit.schema.json`. O perfil define contexto e limites
clínicos. Períodos/faixas de tempo usam tipos discriminados de calendário e
tempo decorrido; meses/anos civis usam nomes próprios no contrato temporal,
sem inserir `mo`/`a` no conjunto de unidades físicas ou convertê-los em dias.

## Referências E Modos

A matriz abaixo é documental; não é uma linguagem executável de regras.
Novos campos de domínio recebem matriz e verificação específicas em sua fase.

| Origem | Destino e escopo | Cardinalidade/ausência | Autoria e publicação |
| --- | --- | --- | --- |
| `/identifiers/*/sourceId` | `/sources/*/id` da mesma entidade | 0..1; ausência permitida | Presente exige fonte existente; sem ciclos por construção |
| Referência tipada do perfil | Entidade global com `id` e `profile` compatíveis | Definida pelo perfil | Presente sempre resolve; publicação exige destino na seleção |
| `test.record/data/related` | Outra entidade `test.record`, global | 0..1; ausência permitida | Mesmas regras; somente fixture de teste, sem restrição de ciclos |

`authoring` verifica estrutura, IDs e referências presentes, permitindo tradução
incompleta. `publication` recebe IDs explícitos (opção `--id` repetível) e um
`--locale`. A seleção não pode ser vazia, repetida ou conter IDs ausentes. Todas
as suas dependências devem estar selecionadas; cada entidade selecionada deve
ter nome no idioma pedido. Não completar seleção nem idioma silenciosamente.
Exigências editoriais e clínicas adicionais são implementadas pelos perfis.

## Descoberta E Limites

O comando recebe o editorial `knowledge` ou `knowledge-test` e o combina com a
pasta irmã obrigatória `knowledge-taxonomies`. Varre somente essas duas fontes,
sem seguir symlinks. Caminhos de diagnóstico incluem o nome da fonte. `backups/` e `nao-usar/` externos nunca são consultados.
Dentro da raiz, `.git` e `.work` são diretórios técnicos excluídos; qualquer
symlink encontrado, inclusive na entrada de uma exclusão, é erro. Diretórios
reservados desconhecidos são erros. `_entity.json` define um proprietário;
`_content/` e `_media/` pertencem exclusivamente ao manifesto da pasta imediata.
Entidades descendentes têm sua própria propriedade, sem herança de arquivos.

São aceitos manifestos e `README.md` como guias. `_content/` e `_media/` têm
propriedade imediata e todos os seus arquivos precisam estar declarados.
`knowledge-taxonomies/_standards/sections.json` registra seções e regras
editoriais compartilhadas.
Outros arquivos na fonte são erros; não se ignora JSON desconhecido. Não executar
código, seguir URLs, resolver schemas remotos ou escrever dentro da fonte.

Manifestos têm no máximo 2 MiB e profundidade JSON 64. A descoberta tem limite
inicial de 500 mil entradas e 100 mil entidades na composição inteira; exceder um limite é falha
explícita. Mídia é verificada em fluxo; Markdown tem limite de 4 MiB por documento e mídia
de 8 GiB por arquivo. A prova geral de escala pertence à fase 10. Cada manifesto é processado separadamente;
o índice retém só identidade, caminho, locales e referências necessárias.

O relatório é limitado a mil diagnósticos e um erro explícito de limite,
sem transformar truncamento em sucesso.

Diagnósticos incluem `code`, `file` relativo, `pointer` JSON Pointer e `message`;
`line`, `column` e `relatedId` entram quando aplicáveis. Um JSON malformado aponta
linha/coluna; duplicatas e valores não finitos apontam seu campo. Relatórios
seguem o [protocolo do pacote](validator-package.md#resultado-e-limites), com
[resposta](../src/vet_knowledge/contracts/validation/response.schema.json) e
[report](../src/vet_knowledge/contracts/validation/report.schema.json) separados.
Fonte válida retorna 0; fonte inválida, 1; chamada inválida, 2; falha interna, 3;
identidade incompatível, 4.

## Ferramentas E Fronteiras

Schemas usam Draft 2020-12, referências relativas entre arquivos locais,
`FormatChecker` explícito e um registro local fechado.
Referência externa desconhecida falha antes de qualquer tentativa de acesso à
rede. Os metaschemas vêm da dependência fixada `jsonschema-specifications`.
Formatos sem verificador explícito são rejeitados. Os tipos de `jsonschema`
usados pelo validador estão declarados em `typings/jsonschema/`.
O registro de padrões é declarativo e não instala ou atualiza padrões externos.

Python 3.14.10 é executado pelo mise. Dependências e hashes ficam em
`requirements*.txt`; licenças e fontes estão em `docs/toolchain.md`.
As tarefas não instalam dependências automaticamente. O comando
`mise run setup` prepara o ambiente somente por ação explícita do operador.

Os módulos seguem `io/model/values → schemas/shared/life/substances/conditions/catalog/media/editorial/protocols → validation → cli`;
testes usam essas
interfaces. Schemas não importam código e o validador não importa Rails nem
DuckDB. Os perfis de testes ficam em `tests/contracts/`, fora do registro
de produção. Cada perfil registrado também exige uma função específica de verificações;
registrar somente seu schema não habilita publicação.
O comando do acervo nunca recebe um parâmetro para trocar por esse
registro; os testes constroem sua instância isolada.

## Acervos Oficial E De Teste

`knowledge/` e `knowledge-test/` seguem o mesmo contrato. O primeiro é a fonte
oficial; o segundo reúne exemplos completos para testes de integração e autoria,
sem certificação factual. Cada validação combina um editorial com a base única
`knowledge-taxonomies/`; ambos resolvem no mesmo índice. Os editoriais não são
combinados. Colisões de ID falham, sem precedência entre fontes.
Contrato: [composição](source-composition.md).

Fatos desconhecidos são omitidos na autoria. Completar um cadastro não exige
inventar nome científico, rank, natureza ou fonte. A publicação exige os campos
de cada perfil, dependências e traduções. Integridade dos valores e relações
presentes continua obrigatória. Decisão: [ADR 013](plans/knowledge-reform/adr/013-authoring-and-test-corpus.md).
