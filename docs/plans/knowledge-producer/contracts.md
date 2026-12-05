# Contratos Comuns Do Produtor

## Invariantes

1. Código, schemas de autoria, projeções, DDL de saída e empacotamento têm um
   proprietário: `veterinary-clinic-data`. O pacote `vet-knowledge` mantém o
   validador existente e acrescenta módulos de produção, com versão atualizada.
   É um monólito modular: um pacote/CLI/imagem, APIs internas explícitas e grafo
   acíclico verificado. Regras/projeções pertencem ao domínio; drivers a storage.
2. Uma execução combina `data/knowledge-taxonomies/` com exatamente um editorial,
   `data/knowledge/` ou `data/knowledge-test/`. A raiz sincronizada é configurável.
   A captura preserva JSON, Markdown, mídia, registro de seções e LICENSE;
   a fonte é somente leitura. Identidade e classificação vêm dos campos, nunca das pastas.
3. DuckDB lê os `_entity.json` originais em lotes tipados. Não produzir JSONL,
   CSV, JSON normalizado ou outra árvore editorial para alimentá-lo. Índices e
   tabelas técnicas internas limitadas são permitidos.
4. O motor valida autoria e seleção publicável. Rascunhos podem existir fora
   da seleção; dados inválidos, tradução exigida ausente e dependência não
   selecionada falham explicitamente. Não completar fatos nem traduzir por fallback.
5. Um SQLite reúne os domínios selecionados em um locale. Documentos e descritores
   pertencem ao banco; bytes de mídia são objetos externos identificados por hash.
6. A saída é fechada e imutável. O hub recebe pacotes; não interpreta autoria,
   importa Python, executa DuckDB ou gera deltas. Receber não significa publicar.
7. A construção funciona localmente e na imagem independente. Não depende de
   Rails, app, serviço HTTP do produtor, fila própria ou sincronizador de nuvem.
8. IDs públicos são estáveis. Clinical fornece moldes; instâncias privadas são
   independentes. Atualizações preservam fatos e referências privadas no app.

## Topologia E Dependências

O [mapa de arquitetura](architecture.md) é a definição única dos módulos,
propriedade dos 13 perfis, recursos canônicos, interfaces e imports permitidos.
P01 implementa a reorganização do validador e dos acervos e seus dois gates;
as fases seguintes acrescentam o produtor respeitando essas mesmas fronteiras.

```text
veterinary-clinic-data/
  data/{knowledge,knowledge-test,knowledge-taxonomies}/
  data/LICENSE.md                  termos de conteúdo da composição
  src/vet_knowledge/               monólito modular, contratos e motor único
  tests/, tools/, authoring/, docs/
  LICENSE.md                       MIT e referência aos escopos de conteúdo
  Dockerfile, .dockerignore        imagem do produtor; exclui data/ e estado
<fonte configurada>/               conteúdo de data/, somente leitura
<work configurado>/                snapshots, spill e staging limitados
<outbox configurado>/ready/        pacotes concluídos disponíveis para recebimento
```

Setas significam depende de; os imports internos detalhados estão no mapa:

```mermaid
flowchart TD
    CLI[CLI e API Python tipada] --> APP[Coordenação da aplicação]
    APP --> DOM[Domínios e regras autorais]
    APP --> SOURCES[Fontes e conteúdo]
    APP --> BUILD[Armazenamento e artefatos]
    DOM --> AUTHOR[Contratos de autoria]
    BUILD --> OUTPUT[DDL e contratos de artefatos]
    BUILD --> SQL[DuckDB e sqlite3 em storage]
    TOOLS[Ferramentas e testes] --> CLI
    HUB[Hub Rails] --> KIT[Kit declarativo de saída]
    ENGINE[Engine do app] --> KIT
    KIT --> OUTPUT
```

Hub e app recebem somente recursos declarativos de saída versionados e fixtures
pelo kit de conformidade. Não importam o pacote Python. Cópias de dependências
declarativas são materializadas por ferramenta com hashes; somente a origem
no produtor é editável. O runtime usa o pacote instalado, sem `PYTHONPATH`,
instalação editable, checkout irmão, `tools/` ou código da pasta sincronizada.

## Fonte, Captura E Seleção

O [contrato de entrada](../../knowledge-source-contract.md) define os 13 perfis,
limites por arquivo, relações e diagnósticos. Descoberta exclui `.git`, `backups`,
`nao-usar` e o editorial não escolhido antes de descer nesses diretórios.
Não acessar pastas proibidas durante desenvolvimento, testes ou inventários.
P01 adapta esse contrato ao layout sob `data/` e à licença de conteúdo na raiz
comum. Inventários usam `knowledge*/...` relativos à composição, sem prefixar
`data/` em IDs, nomes lógicos de fonte ou paths de manifesto. Fonte, workspace
e saída são disjuntos; artefatos gerados nunca são escritos dentro de `data/`.

A captura descobre arquivos e produz inventário técnico de caminhos, tamanhos
e SHA-256. Confere origem e snapshot antes de fechar a revisão; alteração
observada, placeholder, symlink, traversal ou arquivo especial falham. A
sincronização deve terminar antes da captura. Nenhuma leitura posterior do build
consulta a fonte mutável. Inventários são resultados operacionais, não listas autorais.

CLI e API compartilham a mesma implementação. O comando de build recebe pedido
JSON limitado por stdin/arquivo confiável; seleção grande não vai em argv.
Seleção de até 100 mil IDs de até 200 caracteres e locales explícitos tem
fechamento `require-explicit`. A origem de teste permanece identificada no pacote.
Não publicar automaticamente a base oficial inteira nem descartar rascunhos em silêncio.

## SQLite, Conteúdo E Identidades

O [contrato SQLite](../../knowledge-sqlite-contract.md) preserva IDs globais,
IDs locais qualificados, FKs, ausência de valores, ordem dos templates e números
exatos. O DDL e a matriz existentes têm uma única origem até sua transferência
coordenada em P01; não copiar contratos para manter dois caminhos operacionais.

Folhas numéricas são lidas dos tokens JSON com Decimal/int exatos e relacionadas
em tabelas técnicas limitadas. Não passam por DOUBLE/REAL nem pelo leitor JSON
do DuckDB quando ele arredonda o valor. Confrontar cada projeção com o original.

Separar versão do motor, contrato de autoria, revisão da fonte, schema SQLite,
formato de pacote, digest lógico por locale e hash físico do arquivo. Editar
conteúdo não exige reconstruir o motor ou a imagem. Alterar o contrato exige
nova entrega compatível dos consumidores. O relatório contém proveniência;
caminhos, horários e commit não alteram a identidade lógica de outros idiomas.

Markdown, referências e mídia usam a análise existente do pacote. Preparação
de HTML preserva a semântica e protege a saída. DuckDB não interpreta Markdown
nem transcodifica mídia. Objetos são copiados/verificados em fluxo, com deduplicação
por bytes e metadados editoriais próprios. Não agregar binários em memória.
MIT rege o código; taxonomias/teste usam CC BY-SA 4.0 e knowledge CC BY-NC-SA 4.0.
Licenças e atribuições de terceiros atravessam os pacotes conforme a origem.

## Entrega, Delta E Execução

O [contrato de artefatos](../../knowledge-artifact-contract.md) é a fronteira.
O produtor escreve staging privado e somente expõe `ready/<id>` após fechar,
reabrir, verificar e sincronizar o conjunto. Rename exige o mesmo filesystem.
Erro, interrupção ou falha no último locale não deixam um pacote recebível.

Deltas partem de artefatos base/destino verificados. Um codec é escolhido com
provas no decoder real do consumidor; não acoplar atualização de conteúdo à
sincronização privada. Mídias iguais não são retransmitidas. Bases fora da
janela, mudança de schema, primeira obtenção e delta maior seguem snapshot
compatível conforme o contrato, sem converter catálogos anteriores.

O produtor executa como tarefa finita, com workspace exclusivo, lock, logs,
cancelamento, encerramento dos filhos e limpeza limitada ao próprio staging.
Repetir o mesmo pedido não sobrescreve bytes concluídos. Não possui servidor,
credenciais de publicação, catálogo de clientes ou banco operacional Rails.

## Recursos E Restrições

Python 3.14.10 e DuckDB 2.0.1 são as bases fixadas existentes; P01 fecha seus
locks de runtime e contratos. `sqlite3` é da biblioteca padrão. Ferramentas
Docker/Kamal, imagens base e arquitetura são fixadas nas fases de empacotamento.
Uma dependência ausente ou nova exige o checkpoint aplicável, sem auto-install.

Antes da implementação, declarar budgets de arquivos, total da fonte, snapshot,
spill, staging, saída, diagnósticos, tempo e processos. Conservar limites autorais
existentes; o orçamento de produção é explícito e testado. DuckDB começa em
512 MiB; RSS agregado do produtor e filhos tem teto de 1 GiB. Medir um e seis
locales com pelo menos 1 GiB de dados/textos e outro cenário com 1 GiB de mídia.
Não confundir memory_limit do DuckDB com RSS nem elevar limites para encobrir falha.

- Sem migrations, backfills, conversores, leitura dupla, aliases ou flags de transição.
- Sem novo motor de regras em SQL, Ruby ou ferramentas de teste.
- Sem ciclos, imports de internos de outro módulo ou drivers fora de `storage`.
- Sem serviços, filas, pacotes distribuídos ou frameworks adicionais por módulo.
- Sem duplicação de schemas, acervos ou licenças para conservar caminhos substituídos.
- Sem schemas editáveis vindos da fonte, execução de SQL autoral ou instalação em runtime.
- Sem banco/acervo embutido na imagem, scripts que alterem o corpus real ou segredos no Git.
- Sem downloads de extensões DuckDB, dependência de rede para build ou exposição HTTP do produtor.
- Sem tipos soltos, supressões, testes ignorados ou zero testes como sucesso.

## Disciplina E Gates Comuns

Cada fase segue especificação → contrato/schema → teste → implementação mínima
→ quality gate. Executar o auditor depois da implementação, confrontando
resultados com fontes, contratos e restrições. Os comandos `check:producer-*`
citados nas fases são tarefas a implementar em `mise.toml`, sem instalação
automática, com falha se testes obrigatórios não forem descobertos/executados.
P01 também cria `check:architecture` e `check:data-layout`, conforme o mapa;
os dois passam a verificar cada fase implementada e entram no gate `check`.

Em cada fase implementada, executar os testes específicos e, neste repositório:

```sh
git diff --check
mise run check
mise run check:package
mise run check:handoff
```

Adaptar os gates existentes ao pacote atual quando sua composição mudar; não
preservar expectativas de runtime substituídas nem reduzir as provas de domínio.
Rodar Ruff, formatação, mypy estrito e todos os testes descobertos pelo gate
`check`. Instalações locais regulares e reproduções usam artefatos preparados
após autorização; gates nunca instalam ou baixam dependências.

Concluir cada implementação com a
[skill validate-workspace](../../../../veterinary-clinic/.agents/skills/validate-workspace/SKILL.md)
no monorepo. Seu resultado geral é obrigatório, com ambiente temporário e
checkpoints de autorização vigentes. O planejamento documental tem auditoria
própria em [validation-plan.md](validation-plan.md), sem alegar execução do motor.
Atualizar o state com comandos, testes, hashes, limites da prova e próxima ação.
