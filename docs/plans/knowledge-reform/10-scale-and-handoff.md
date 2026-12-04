# Fase 10 — Leitura Direta, Escala E Entrega Ao Servidor

Status: concluída. [Gates e evidências](validation-10.md) aprovados.

Dependência: [09g](09g-conditions-mesh.md). Esta fase prova que o contrato de
autoria é consumível; não implementa o pipeline Rails ou o banco SQLite de produção.
Cada ensaio lê diretamente `knowledge-taxonomies/` e um editorial escolhido:
`knowledge/` ou `knowledge-test/`. A composição forma um único catálogo e o
handoff define a entrada para um único SQLite. IDs duplicados falham, sem
precedência entre fontes. Ver [composição](../../source-composition.md). Autoria incompleta não se torna
publicável; o acervo de teste comprova o contrato preenchido sem certificação factual.

## Especificação

Demonstrar que DuckDB lê os JSON autorais com relações e tipos previsíveis,
sem uma exportação editorial intermediária. Exercitar autoria em pequena
escala e processamento em escala separadamente. Um benchmark de mídia sozinho
não comprova que o modelo funciona com centenas de megabytes de JSON.

Definir o contrato de entrega que permitirá revisar `knowledge-server` em uma
tarefa posterior. Deixar explícito o que o consumidor ainda deverá implementar:
captura consistente das duas fontes, projeção SQLite, Markdown/mídia, publicação, atualização
incremental e integração do app.

## Contrato/Schema

- Consultas mínimas de leitura com tipos por perfil, sem inferência por amostra
  como fonte de verdade. O ensaio lê os próprios `_entity.json`; índices
  temporários podem conter caminhos/IDs, mas não cópias normalizadas do conteúdo.
- Projeções de verificação devem preservar todas as entidades selecionadas e
  expor relações e campos significativos; não basta contar arquivos legíveis.
- Fixar antes dos ensaios os limites em `tests/scale/budget.json`: perfis, volumes,
  quantidade de arquivos, RSS máximo e limites temporais do hardware de referência.
  Base: pelo menos 500 MiB de JSON válidos distribuídos em 50 mil entidades, e
  um cenário separado com pelo menos 1 GiB de mídia e muitos arquivos pequenos.
- Orçamento inicial de memória: DuckDB com `memory_limit` de 512 MiB e pico RSS
  de até 1,5 GiB por processo medido de validação/leitura. O limite de DuckDB não
  substitui medição de RSS. Definir limite de tempo e espaço temporário antes
  da execução, registrando máquina e armazenamento utilizados.
- Fixtures de escala reproduzíveis ficam em `.work/`, fora da fonte. Mudanças de
  orçamento exigem justificativa/decisão registrada; não aumentar limites depois
  de uma falha apenas para aprovar o gate.

## Teste

Ensaios obrigatórios:

1. Leitura conjunta da base compartilhada e de cada editorial, sem copiar arquivos
   para uma raiz intermediária. Provar referências entre fontes, origem dos
   documentos/mídias e isolamento do outro editorial. Incluir fixtures de todos os perfis, com estruturas
   aninhadas, composições, referências, idiomas e metadados de mídia. Incluir
   resumos e documentos próprios dos táxons em `taxonomies/biological/`, com
   relações taxonômicas e dos objetos, sem restringir páginas à pasta `editorial/`.
   Verificar a cadeia objeto `life.entry` → `classification.id` → nível `breeds` →
   `taxonId` → ancestral científico; não duplicar objetos de raças na taxonomia.
2. Metadados em escala: JSON de tamanhos variados, muitos arquivos, vocabulários
   e relações densas. Medir tempo, RSS, bytes lidos e temporários.
3. Mídias em escala: arquivos grandes e pequenos; leitura/hash em fluxo, sem
   bytes de mídia agregados em memória ou dentro do JSON.
4. Editar somente uma entidade, tradução ou mídia em fixtures e verificar a
   identificação precisa do que mudou; nenhum ID público muda por isso.
5. Mesmo dado com ordem de chaves diferente e pastas renomeadas preserva
   identidade. Mudança de hierarquia exige relação coerente, não reconstrução de ID.
6. Acervo modificado durante a leitura é detectado e não produz uma evidência de
   validação bem-sucedida. Captura consistente de produção fica com o Rails.

Auditar as entradas efetivamente abertas pelo ensaio: nenhum JSONL, CSV ou
corpus JSON gerado pode alimentar a leitura em lugar dos arquivos autorais.

## Implementação Mínima

Criar consultas e testes mínimos para comprovar a leitura direta. SQL transforma
os valores lidos dentro do DuckDB; não se escreve um preprocessor Python que
reestruture registros para depois alimentá-lo. Não adicionar criação de SQLite,
APIs, jobs, containers, publicação ou armazenamento remoto.

Executar um roteiro de DX com fixtures: criar entidade pelo modelo, relacioná-la,
adicionar tradução/mídia, mover uma pasta e corrigir um erro apontado pelo
validador. Cada passo deve depender apenas de arquivos pertencentes ao conteúdo
editado e referências necessárias, sem atualizar um inventário global manual.

Produzir `docs/knowledge-source-contract.md` com versões/hashes dos schemas,
perfis, IDs/escopos, matriz de referências, exemplos validados, locales,
requisitos de mídia/proveniência, limites e evidências. O documento descreve
o contrato de entrada e a lista de responsabilidades a revisar no servidor;
não redesenha seu plano dentro do workspace de dados.

Incluir nessa lista a política de referências do banco privado do cliente quando
uma entidade de catálogo deixa de ser oferecida em um pacote. Estabilidade de ID
não resolve sozinha exclusão ou indisponibilidade; a decisão de consumo pertence
ao plano do servidor/app, sem criar compatibilidade de formato nesta reforma.

Separar essa política da instanciação de templates de `clinical`: o app materializa
a estrutura e os parâmetros no banco privado, com IDs próprios e edição conforme
o fluxo. O handoff exige testes no consumidor em que uma instância mantenha sua
organização após editar, atualizar ou retirar o molde do catálogo, além de permitir
alterações locais quando o fluxo as oferece. IDs autorais organizam o template;
a instância usa suas próprias relações. Esta fase especifica a fronteira, sem
implementar cópia, remapeamento de IDs ou persistência do app neste repositório.

## Quality Gate — Árbitro Cego

```bash
mise run check
mise run knowledge:check -- --root knowledge --mode authoring
mise run check:publication
mise run check:duckdb
mise run check:scale
mise run check:handoff
```

Todos retornam 0. Escala registra valores medidos e comparação com os limites;
não aceitar ensaio reduzido como equivalente ao cenário definido. `check:handoff`
verifica exemplos, hashes, links e cobertura da matriz por consultas/fixtures.
A prova DuckDB cobre o contrato inteiro, mesmo quando o acervo de teste atual
ainda não utiliza certos recursos previstos.

## Handoff E Encerramento

Atualizar [state.md](state.md) com evidências e limitações editoriais restantes.
Marcar este plano concluído somente quando todos os gates e revisões requeridos
passarem. A próxima tarefa é revisar os planos de `docs/plans/knowledge-server`
no repositório `veterinary-clinic` para este contrato, incluindo consumidor do
app, identidade pública e atualização incremental. Não iniciar essa revisão
nem afirmar compatibilidade operacional do servidor durante esta fase.

## Taxonomias Descritivas E Regulação

A prova de leitura direta inclui knowledge.mesh-concept e substance.chebi-class,
com classificação múltipla, pais adicionais, isA/hasRole e documentos por conceito.
Preservar código, edição, fonte e atribuição/licença no contrato de saída. A
redistribuição precisa carregar a indicação de recorte versionado MeSH, o crédito
à NLM e as condições CC BY 4.0 de ChEBI. Não interpretar posições de árvore como
identidade nem abrangência MeSH como equivalência científica.
Contrato: [taxonomias de substâncias](../../substance-taxonomies.md).

A leitura inclui catalog.regulatory-concept e data.regulatory dos produtos:
sistema/código, edição, fonte, jurisdição, autoridade, escopo, datas, notas e IDs
locais de autorizações. O modo presentationSummary não é um status de embalagem.
Ausências não geram permissões; vínculos nunca são derivados da composição.
Contrato: [regulação de produtos](../../product-regulatory.md), fase 09e.

A projeção MeSH usa knowledge.mesh-concept compartilhado entre substance e
conditions, incluindo arestas entre domínios. Monografias usam meshClassifications
para classificação e externalMatches para correspondência; não deduzir
equivalência, causalidade ou relação a partir da pasta.
