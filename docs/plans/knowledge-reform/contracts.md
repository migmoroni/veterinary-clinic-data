# Invariantes E Contratos Da Reforma

## Escopo

Este plano pertence a `veterinary-clinic-data`. `knowledge-taxonomies/` contém
as classificações compartilhadas. Cada operação combina essa base com um
editorial: `knowledge/` oficial ou `knowledge-test/` de testes, usando os mesmos
schemas e um índice global de identidades. Não se combinam os dois editoriais.
Contrato: [composição](../../source-composition.md).
Documentação, contratos, exemplos e verificações também ficam
neste workspace; não se copiam conteúdos reais ou mídias para o Git do app.

A entrega é o formato de autoria e o acervo reformado. A produção completa
pertence ao [plano do produtor](../knowledge-producer/README.md), neste repositório.
O ensaio DuckDB deste plano é uma prova do contrato de leitura, sem jobs,
publicação, geração de pacotes ou um segundo pipeline operacional.

## Invariantes

1. **Identidade independente da apresentação.** IDs não dependem de nome,
   tradução, caminho, posição ou hash do conteúdo. IDs existentes são preservados
   quando continuam identificando a mesma entidade. Novos IDs nunca reutilizam
   uma identidade removida. O contrato define os escopos de IDs de subitens.
2. **Uma autoria por informação.** Cada relação possui um campo canônico; não
   se escreve também sua inversa, uma lista genérica equivalente no cabeçalho
   ou uma segunda árvore global. Índices e relações inversas são derivados.
3. **Pasta como unidade editorial.** Manifesto, textos e mídias de uma entidade
   ficam próximos. Coleções de entidades não viram grandes arquivos agregados.
   Um vocabulário pequeno e coeso pode continuar em um arquivo próprio.
4. **Objetos e classificações separados.** Todos os objetos ficam em `editorial/`
   e as classificações em `taxonomies/`. A organização interna é livre; relações
   e classificações são declaradas por ID. Pastas não definem pai, rank ou escopo.
5. **Perfil por domínio.** Um envelope pequeno compartilha identidade, versão,
   identificação externa e proveniência. Campos de domínio têm schemas próprios.
   Os padrões informam esses perfis, sem promessa de conformidade integral com
   FHIR, RDF, GS1 ou Darwin Core Archive.
6. **Leitura direta.** DuckDB recebe os JSON autorais. Não existe exportação
   obrigatória para JSONL, CSV, JSON agregado ou outra representação editorial
   antes da leitura. Tabelas e consultas internas ao DuckDB são processamento
   normal; não constituem uma nova fonte autoral.
7. **Mídia externa ao JSON.** Arquivos ficam em `_media/`, com referências locais
   verificáveis. Não há base64, downloads implícitos ou hash calculado à mão.
8. **Idiomas explícitos.** Preservar `pt-BR`, `pt-PT`, `gn-PY`, `en-US`, `es-ES`
   e `fr-FR`. Ausência de tradução é identificável. Não há fallback silencioso
   nem obrigação de inventar textos para aprovar o schema.
9. **Semântica preservada.** Reformar estrutura não autoriza deduzir unidades,
   doses, validade, equivalência de substâncias, classificação científica ou
   traduções. Informação incerta exige decisão editorial registrada.
10. **Um contrato vigente.** Não criar migrations, conversores de versões,
    leitura dupla, aliases de compatibilidade ou um leitor do acervo substituído.
    Os exemplos sintéticos das fases iniciais não são outra fonte de produção.
11. **Escala demonstrada.** Validar metadados e mídias separadamente, incluindo
    muitas entidades e arquivos. A ausência atual de mídia ou o tamanho de teste
    do acervo não são critérios para simplificar suas responsabilidades.
12. **Clinical fornece moldes.** O app materializa a estrutura consumida no banco
    privado, com identidade própria e alterações permitidas pelo seu fluxo. IDs
    do template e de suas etapas organizam a autoria; a instância opera com sua
    estrutura local. Atualizações do catálogo não reescrevem instâncias existentes.

## Topologia

Cada domínio separa objetos e classificações. Preservar agrupamentos úteis
na autoria; sua estrutura interna não estabelece relações entre registros.

```text
veterinary-clinic-data/
├── knowledge-taxonomies/
│   ├── _standards/                    # registro único de seções
│   ├── biomedical/{life,substance,conditions}/taxonomies/
│   └── catalog/{manufacturers,products}/taxonomies/
├── knowledge/
│   ├── biomedical/
│   │   ├── life/editorial/
│   │   ├── substance/editorial/<substância>/
│   │   └── conditions/editorial/<condição>/
│   ├── catalog/
│   │   ├── manufacturers/editorial/<organização>/
│   │   └── products/editorial/<grupo>/<produto>/
│   ├── clinical/protocol/editorial/<nome-legível>/
│   └── geo/places/editorial/<localidade>/
├── knowledge-test/                    # somente objetos editoriais de teste
├── contracts/knowledge/
│   ├── common/                        # envelope e tipos reutilizáveis
│   ├── profiles/                      # schemas e regras por domínio
│   └── standards.lock.json            # versões e termos de referência
├── authoring/                         # modelos e configuração do editor
├── tools/                             # verificações de autoria; sem ETL
├── tests/                             # fixtures sintéticas e testes de contrato
├── docs/
│   ├── knowledge-standards.md
│   ├── meta-harness-simple.md
│   └── plans/knowledge-reform/
└── .work/                             # evidências e temporários descartáveis

<entidade>/
├── _entity.json
├── _content/<locale>.md
└── _media/<arquivos com nomes legíveis>
```

Classificações ficam em `taxonomies/` do domínio. Definições biológicas usam
`life/taxonomies/biological/`; objetos usam `life.entry` com `classification`
tipada para qualquer rank científico ou o nível terminal `breeds`. Variações
editoriais podem declarar `parentEntryId`; todos podem selecionar vocabulários. Cada definição existe uma única vez. A taxonomia biológica é
descritiva: cada nível representado tem `_entity.json` e `_content/`, com resumo
e página pelo ID do táxon, sem duplicação em `editorial/`. A estrutura de diretórios
é uma convenção de organização, sem impor relações entre os registros.

`backups/` e `nao-usar/` não participam de buscas, validação ou leitura DuckDB;
não são fallback e não são apagados por este plano. `.work/` não fica dentro da
fonte capturada. Inventários, relatórios e hashes calculados são saídas técnicas,
não arquivos que o autor precisa atualizar para conseguir editar conteúdo.

## Grafo De Dependências

```text
schemas comuns ← schemas dos perfis
schemas + regras dos perfis ← validação, testes e modelos de autoria
contratos ← manifests e configurações editoriais
manifests + Markdown + mídia ← leitor DuckDB de verificação
contratos + fonte validada ← produtor Python ← artefatos recebidos pelo hub ← app
```

A seta significa “é usado por”. Schemas não importam aplicação, Rails, SQL de
saída ou ferramentas. Perfis compartilham tipos comuns; referências entre
entidades usam IDs tipados, não importações recursivas de objetos completos.
As relações dos dados podem ligar diferentes domínios; isso não cria um ciclo
de dependências entre módulos de código. O catálogo não incorpora cópias de
fabricantes, substâncias, táxons ou condições referenciados.

## Envelope E Relações

A fase 01 fecha e valida a sintaxe exata. A base adotada é:

| Parte | Responsabilidade |
| --- | --- |
| `id` | Identidade interna estável; não é um ID externo nem um caminho |
| `profile` + `schemaVersion` | Perfil exato e versão inteira do contrato aplicável |
| `identifiers` opcional | Identificação externa com sistema, valor e contexto necessário |
| `sources` opcional/condicional | Fontes, autoria, licença e evidências, conforme o perfil |
| `data` | Campos estruturados e relações específicas do domínio |
| `localizedContent` | Nomes, aliases e textos curtos por idioma |
| `editorial` opcional | Seções, documentos e recursos editoriais da entidade |

Não tornar todo metadado obrigatório em toda entidade. Cada perfil diferencia
o mínimo de autoria, exigências de publicação e enriquecimentos opcionais.
`schemaVersion` muda com o contrato do perfil, não a cada edição de conteúdo;
versão da fonte, versão do pacote e versão do SQLite pertencem a outros contratos.

As referências precisam de matriz verificável: campo de origem, tipo de destino,
cardinalidade, escopo de identidade, política de ausência, regra de publicação e
eventual proibição de ciclos. Cabeçalho não substitui essa matriz. JSON Schema
valida estrutura local; o verificador do conjunto valida resolução e semântica
das referências. Não criar linguagem genérica de relações ou regras executáveis
em JSON para evitar escrever verificações pequenas e específicas.

## Autoria, Publicação E Proveniência

O modo de autoria aceita conteúdo em elaboração, dentro de um schema válido.
Ausência permitida e estado editorial explícito não equivalem a conteúdo revisado.
O modo de publicação valida uma seleção explícita de IDs e locale: exige os
campos necessários, resolve todas as dependências e rejeita seleção vazia,
referências indisponíveis e traduções obrigatórias ausentes. Não elimina registros
silenciosamente para obter sucesso.

Todo o acervo passa pela integridade de autoria. A fase final registra a prontidão
por idioma e as lacunas editoriais; demonstrar integridade não certifica correção
científica. Fatos clínicos e material de terceiros têm regras de fonte, revisão e
direitos proporcionais ao seu uso. Não baixar terminologias inteiras nem assumir
direito de redistribuição só porque um código pode ser consultado na internet.

## Ferramentas E Gates Comuns

**Os comandos abaixo estão implementados pela fase 01. Cada fase seguinte
acrescenta seu gate específico, sem habilitar contratos ainda não implementados.**

```bash
mise run check
mise run check:common
mise run knowledge:check -- --root knowledge --mode authoring
```

`check` executa validação dos schemas, lint, tipos estritos, testes e verificação
de documentos/modelos implementados até a fase atual. Nas fases 01–08 os testes
de dados usam fixtures; a fase 09 acrescenta a validação da fonte ativa. Isso é
uma fronteira de execução declarada, não uma flag para alternar contratos.
Todos os gates retornam 0 apenas quando todas as suas verificações passam;
um comando ausente, dependência ausente ou suíte vazia é falha, não aprovação.

Base adotada para as ferramentas: Python via mise, biblioteca
[`jsonschema`](https://python-jsonschema.readthedocs.io/en/stable/)
para Draft 2020-12,
[`markdown-it-py`](https://markdown-it-py.readthedocs.io/en/latest/)
no modo CommonMark, `unittest`, Ruff e mypy.
DuckDB participa somente da prova de leitura na fase 10. Reutilizar como ponto
de partida as versões já escolhidas no workspace do servidor — Python 3.14.10 e
DuckDB 2.0.1 — sem importar código dele. Na fase 01, verificar disponibilidade,
compatibilidade e licenças e fixar versões/hashes das dependências em arquivo
local. Dependências fixadas e revisadas estão em `requirements*.txt` e
[dependency-review.md](../../dependency-review.md). Os gates não instalam pacotes.

O validador deve operar offline após o preparo do ambiente, com resolução local
de schemas. Não reimplementar JSON Schema, parser Markdown ou parser JSON.
Informar código do erro, arquivo relativo, JSON Pointer ou linha Markdown e ID
relacionado. Rejeitar chaves JSON duplicadas, caminhos que escapam da entidade,
symlinks, valores não finitos, colisões de IDs e perfis desconhecidos. Nunca
executar código encontrado na fonte, nem resolver schemas ou mídia pela rede.

Saídas técnicas podem incluir índices temporários e hashes em fluxo. Não carregar
todos os documentos e bytes de mídia em uma estrutura única. A prova de leitura
usa tipos explícitos por perfil e trata falhas de leitura como erro; inferência
de schema por amostragem não define o contrato.

## Restrições Negativas

- Não reformar `knowledge/` antes de os contratos e fixtures correspondentes
  passarem; não editar planos de `knowledge-server` neste escopo.
- Não introduzir EAV, bags de atributos livres, `any`, supressões de tipo/lint,
  campos desconhecidos aceitos silenciosamente ou regras desabilitadas no gate.
- Não armazenar listas manuais de todos os arquivos, hashes, índices derivados,
  nomes de ancestrais ou relações inversas para o autor manter.
- Não inferir identidade por texto, geografia por idioma, rank por pasta,
  equivalência química por nome ou disponibilidade regulatória por país traduzido.
- Não agregar todo um domínio em um único arquivo, copiar mídia para o Git do
  app ou introduzir um corpus de preparação antes do DuckDB.
- Não escrever conversores, migrations, backfills ou leitores de formatos
  substituídos. As edições da fonte são a própria reforma autorizada.
- Não usar o conteúdo atual pequeno como prova de escala, nem remover informação
  para fazer os testes passarem.

## Execução E Memória

Cada fase segue Especificação → Contrato/Schema → Teste → Implementação mínima
→ Quality Gate. Antes de implementar lógica, validar os schemas e casos de
contrato daquela fase. Em seguida, revisar como auditor e executar o gate
específico junto de `mise run check`.

Atualizar [state.md](state.md) com comandos, resultados, evidências e próxima
ação. Mudanças de decisão entram em ADR curto. Ambiguidade estrutural, dado
clínico sem interpretação confirmada, conflito de requisito ou biblioteca fora
da lista declarada acionam o Stop & Ask do protocolo; não resolvê-los por palpite.
Uma fase falha não autoriza flexibilizar o contrato para obter sucesso.

Gates deste plano avaliam o workspace de dados. A futura implementação no
`veterinary-clinic` obedece aos gates e à skill de validação daquele repositório;
aprovar a fonte não prova que Rails ou o app já a consomem.
