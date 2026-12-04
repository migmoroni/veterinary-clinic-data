# Contratos Do Motor De Validação

## Responsabilidade E Escopo

O motor define validade da fonte: JSON/schema, perfis, IDs, relações globais e
locais, invariantes dos domínios, seleção publicável, idiomas, Markdown, recursos,
direitos e segurança de leitura. Autoria aceita informação ausente conforme os
contratos; publicação aplica seus requisitos à seleção explícita e ao locale.
São os 13 perfis de [knowledge-source-contract.md](../../knowledge-source-contract.md).

Rails valida suas requisições e controla arquivos operacionais, captura imutável,
fila, processos, timeout/cancelamento e releases. O produtor verifica a fidelidade
das projeções e a integridade do SQLite e dos objetos gerados. Esses controles
protegem outras fronteiras; não reimplementam a validade autoral em Ruby/SQL.

O pacote pertence a `veterinary-clinic-data`, sem dependência de Rails, DuckDB,
app, rede ou acervo instalado. O hub o inclui como dependência com versão e hash
fixados. A pasta sincronizada fornece dados, nunca código a executar/importar.

## Topologia Alvo

```text
veterinary-clinic-data/
  pyproject.toml                     distribuição vet-knowledge
  src/vet_knowledge/                 única implementação do motor
    contracts/knowledge/             schemas, registro e padrões canônicos
    contracts/validation/            schemas do protocolo e da entrega
    ...                              CLI, leitura, regras, diagnóstico
  tools/                             gates, corpus, leitura DuckDB e escala
  tests/                             provas de domínio, pacote e entrega
  authoring/                         exemplos e suporte ao editor
  knowledge-taxonomies/              dados compartilhados, incluindo sections.json
  knowledge/                         objetos oficiais
  knowledge-test/                    objetos demonstrativos
  .work/                             wheels, ambientes temporários e evidências
apps/hub-server/                     no monorepo da aplicação
  pipeline/                          dependência instalada e produtor DuckDB
  contracts/                         API, protocolo operacional e DDL público
```

A fase 02 move os schemas de produção para o pacote e atualiza todos os caminhos
de docs, editor, testes e ferramentas. Não mantém uma cópia autoral em
`contracts/knowledge/`. Recursos instalados são resolvidos pelo pacote, sem
deduzir a raiz do repositório a partir de `__file__` ou do diretório corrente.

Setas significam depende de:

```mermaid
flowchart TD
    AUTHOR[CLI de autoria e ferramentas locais] --> CORE[vet-knowledge]
    WORKER[Worker Rails e invocador supervisionado] --> CORE
    CORE --> SCHEMA[Schemas e padrões incluídos no pacote]
    CORE --> SOURCE[Composição de dados somente leitura]
    BUILD[Produtor DuckDB e SQLite] --> SOURCE
    BUILD --> DDL[DDL público do hub]
    CHECK[Verificadores dos artefatos] --> DDL
```

`tools/` usa o pacote, nunca o inverso. As provas DuckDB/escala continuam ferramentas
de desenvolvimento dos dados; o wheel não leva DuckDB, testes, fixtures, corpus,
documentos editoriais, mídias, `.git`, segredos ou dependências de desenvolvimento.

## Interfaces E Diagnósticos

A [especificação](../../validator-package.md) define a API Python tipada e a CLI `python -m vet_knowledge`, com uma
única função de validação subjacente e tipagem distribuída (`py.typed`).
A CLI oferece validação por argumentos
para autoria, requisição JSON por stdin para o processo supervisionado e consulta
da identidade instalada. Seus schemas ficam em `contracts/validation` do pacote.

O pedido identifica protocolo, raiz editorial confiável, modo, IDs selecionados
e locale. A raiz é definida pelo operador/worker; a API HTTP não aceita caminhos
arbitrários. O modo operacional confere a identidade esperada antes de ler dados.
Não permite substituir schemas/regras por caminhos vindos da fonte ou do pedido.

O resultado separa identidade do motor, validade da fonte e diagnósticos. Preserva
`code`, arquivo relativo à composição, JSON Pointer, mensagem e, quando aplicável,
linha, coluna e ID relacionado. O contrato fixa schemas, exit codes e limites para
pedido/stdout/stderr; fonte inválida, chamada inválida e falha interna são distintos.
O limite de mil diagnósticos e seu marcador explícito permanecem sem falso sucesso.

O transporte deve comportar seleção de até 100 mil IDs de até 200 caracteres.
Não usar milhares de argumentos de shell nem herdar limites pequenos do protocolo
atual do produtor. Dimensionar bytes antes de implementar, provar a fronteira e
recusar excesso. Relatórios e inventários técnicos são limitados ou escritos em
fluxo em destino operacional confiável; nunca agregam o corpus em outra entrada
para DuckDB. O motor não escreve nas raízes autorais.

Markdown e mídia autorais têm regras implementadas somente no pacote. A saída
renderizada continua sujeita às proteções do consumidor. APIs de inspeção que
forem necessárias ao produtor devem reaproveitar a análise existente, processar
um proprietário por vez e evitar outra implementação das regras no servidor.

## Versões E Recursos Contratuais

Separar explicitamente:

| Identidade | O que registra |
| --- | --- |
| Versão do pacote e commit | Implementação e comportamento do motor |
| SHA-256 do wheel | Bytes exatos do artefato instalado |
| `validationContractDigest` | Schemas/registro/padrões normativos incluídos no pacote |
| Versão do protocolo | Formato da chamada e resposta do processo |
| Versão de cada perfil | Schema de autoria aceito para a entidade |
| Digest da revisão | Arquivos e conteúdo capturados pelo servidor |

Uma correção das regras gera outra versão do pacote mesmo sem alteração de schema.
Editar objetos, traduções, mídia ou conteúdo permitido no registro de seções não
gera versão do motor. Uma mudança normativa exige pacote atualizado explicitamente.

O fingerprint atual de entrega dos dados inclui provas SQL, orçamento, rótulos e
o registro concreto de seções; ele não serve como identidade isolada do validador.
A especificação define a composição exata do digest normativo. Handoff da fonte e identidade
do pacote têm finalidades distintas e não são comparados como se fossem iguais.

`knowledge-taxonomies/_standards/sections.json` continua dado da revisão capturada.
Seu schema e mínimos obrigatórios pertencem ao pacote. Alteração válida do registro
é lida e validada sem editar uma lista manual no servidor. Perfis sintéticos de
testes não entram no registro de produção nem ficam selecionáveis pela CLI.

## Distribuição Local E Dependências

Gerar um wheel a partir de código revisado e disponibilizá-lo como artefato local,
com metadados, hash, inventário e dependências fixadas. O backend flit_core 4.2.0 está fixado no lock
de build e preparado em ambiente separado, após revisão e autorização explícita. Usar o empacotamento Python padrão, sem empacotador
próprio. Um registry público, serviço HTTP novo ou CI não é requisito desta entrega.

As dependências de execução partem do `requirements.txt` vigente dos dados.
Separar dependências de build, desenvolvimento e runtime. O wheel não embute
terceiros; sua instalação usa um conjunto verificado com hashes, sem resolução
aberta de versões, rede em runtime ou instalação automática por testes/gates.

A preparação autorizada cria ambientes e instala artefatos. Os testes usam esses
ambientes prontos e falham claramente se faltarem. O aceite usa instalação regular,
sem editable, `PYTHONPATH`, symlink ou checkout como origem de importação. A entrega
é preparada fora das três raízes autorais e pode ser consumida de uma pasta local.
O hub fixa sua dependência e inclui seus bytes no build da imagem; não instala ao
iniciar nem consulta uma branch móvel do repositório de dados.

## Restrições E Gates Comuns

- Preservar dados, IDs, relações, formato autoral e leitura direta dos JSON.
- Uma implementação de regras; sem cópia manual Ruby/Python, reexports ou aliases
  para os módulos removidos, flags, leitores paralelos, migrations ou conversores.
- Sem códigos executáveis, plugins ou schemas substituíveis vindos da fonte.
- Preservar streaming, diagnósticos, segurança de caminhos e limites do contrato.
- Sem parser Markdown, framework de validação ou empacotador próprio.
- Sem reduzir cobertura, ignorar casos, relaxar tipos ou budgets para obter PASS.

Cada fase segue especificação → contrato → testes → implementação mínima → gate.
Os comandos e arquivos novos descritos nas fases são entregas planejadas. Zero
testes, casos obrigatórios ignorados ou dependências ausentes não aprovam o gate.
Fixtures operacionais são temporárias; os acervos reais só recebem leitura.

Em implementação, executar os gates específicos e `mise run check` nos dados,
atualizado para incluir `src/` após a extração. Leitura/publicação e handoff seguem
as fases; repetir escala ampla quando novas mudanças ou falhas justificarem.
Concluir cada fase implementada com a
[skill validate-workspace](../../../../veterinary-clinic/.agents/skills/validate-workspace/SKILL.md)
na aplicação, registrando comandos, contagens, versões, commits e limitações.
Dependências adicionais exigem o checkpoint da skill antes de instalar.

Atualizar este [state](state.md) e o ponto de entrada do servidor quando o pacote
for entregue. A criação deste plano é documental; não aprova suas implementações.
