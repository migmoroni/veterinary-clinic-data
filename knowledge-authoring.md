# Autoria De Conhecimento

`knowledge/` contém somente `source.json` e seus JSONs tabulares, documentos e
mídias inventariados. Esta pasta inteira é sincronizada e materializada na
máquina que opera o Rails. Cada registro declara IDs e relações; pastas e nomes
de arquivos organizam a edição e não definem identidades.

Os contratos técnicos ficam em `../veterinary-clinic/apps/hub-server/contracts/`.
JSON contém arrays de um único tipo, selecionado pelo inventário. Há seis
traduções explícitas por entidade; `life.name` é nulo e o nome está no termo
apontado por `taxonId`. Espécies e raças usam os IDs canônicos do app. Os demais
termos têm IDs autorais persistentes; editar o texto ou mover um termo conserva
seu ID. Cada seção declara proprietário, chave, ordem, títulos e seis caminhos
Markdown. Cada mídia declara `assetKey`, proprietário, caminho, tipo, legendas e
alternativas. Bytes ficam fora do SQLite e são compartilhados por SHA-256.

`authoring/section-templates.json` é uma referência editorial de seções; não é
entrada do build nem outro validador. Os registros de seção e os contratos do
Rails definem o conteúdo efetivamente construído.

Depois de editar os dados, declarar novos caminhos/tipos em `source.json`, e
executar em `../veterinary-clinic/apps/hub-server`, com o ambiente do operador:

```sh
mise exec -- bin/rails hub:source:seal
mise exec -- bin/rails hub:source:audit
```

O primeiro comando atualiza tamanhos/hashes dos caminhos declarados. Não gera
catálogos. O segundo confere bytes, campos, IDs, relações e cobertura; imprime o
relatório sem gravá-lo na fonte. Também é possível auditar a partir do monorepo:

```sh
pnpm knowledge:audit -- --source ../veterinary-clinic-data/knowledge
```

Captura e build são solicitados pela API Rails (`/admin/source-revisions` e
`/admin/builds`). A raiz operacional é disjunta da autoria. O worker usa a revisão
fechada, gera um SQLite por idioma e objetos de mídia; o app recebe os artefatos.
O perfil e os limites de autoria/escala estão em `contracts/corpus.md` no hub.
Textos demonstrativos e traduções existentes requerem revisão editorial antes
de uma publicação clínica; a validação técnica não certifica seu conteúdo.
