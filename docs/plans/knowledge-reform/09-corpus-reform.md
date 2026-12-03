# Fase 09 — Reforma Do Acervo Ativo

Dependências: todas as fases 01–08 aprovadas. Esta é a primeira fase que altera
`knowledge/`. Não iniciar com contrato parcial nem estender um leitor anterior.

## Especificação

Reformar `knowledge/` e criar `knowledge-test/`, fonte independente de exemplos
completos usando os mesmos schemas. Retirar registros e textos demonstrativos da
fonte oficial. O acervo de teste usa entidades com nomes e contextos concretos,
organizadas como um catálogo veterinário, com fatos ilustrativos válidos no contrato.
A [política de organização](../../knowledge-test-organization.md) fixa seus critérios.
Permitir fatos científicos ausentes na autoria, mantendo os requisitos de
publicação. Decisão: [ADR 013](adr/013-authoring-and-test-corpus.md).

Reformar os arquivos ativos diretamente para os perfis definidos, preservando
informações e identidades da fonte oficial. Exemplos de teste são editáveis e
podem ser substituídos por outros; cada entidade representada tem sua própria
identidade, com as referências internas atualizadas. Fazer leitura prévia e registrar o inventário factual:
entidades, relações, termos, textos por idioma e recursos existentes, com hashes
dos arquivos para revisão. Isso é evidência da tarefa, não input do pipeline.

Preparar uma lista explícita de correspondências semânticas que precisam de
revisão: definições taxonômicas, objetos de animais/raças e classificações; conceitos e agrupadores; origem variável; composição
e apresentação; nomenclatura de substâncias; campos temporais; seções editoriais.
O plano não autoriza apagar informação da fonte oficial, unir entidades diferentes
ou inventar fatos para eliminar uma pendência editorial oficial.

O domínio de substâncias usa `substance`, no singular, em
`knowledge/biomedical/substance/`, incluindo `editorial/` e `taxonomies/`.
O perfil das entidades é
`substance.definition`; princípio ativo e excipiente são papéis na composição
do produto.

Em `clinical`, usar `knowledge/clinical/protocol/editorial/`, no singular, preservando IDs,
sequência, períodos,
textos e mídias. O perfil permanece `clinical.protocol`. Todo `clinical` fornece
moldes; a estrutura aplicada passa a pertencer ao banco privado do app, conforme
a [ADR 012](adr/012-clinical-templates.md).

## Contrato/Schema

Congelar o conjunto de perfis aprovados, seus schemas e matriz de referências.
Definir o relatório de preservação: identidade anterior na evidência, identidade
da mesma entidade no acervo, significado dos vínculos, idiomas e localização
final de cada informação. Correspondências da reforma são evidência de revisão,
não tabela de aliases, leitor ou mecanismo de compatibilidade em produção.

Fixar seleções de publicação representativas e registrar prontidão por locale.
Campos cientificamente desconhecidos continuam ausentes conforme o contrato;
entidades em elaboração ficam identificadas. Não tornar todo o acervo publicado
automaticamente, nem declarar concluída uma entidade com ambiguidade estrutural.

## Teste

Além de executar os testes dos perfis, validar a fonte inteira. Comparar:

- IDs estáveis e significado de cada relação alterada, não só quantidade total;
- conteúdo localizado e seções, incluindo texto, links e referências;
- identidade e bytes das mídias presentes, além dos testes sintéticos existentes;
- composição, unidades, jurisdição e campos clínicos com decisão documentada;
- definições biológicas em taxonomies e objetos de animais/raças em editorial,
  com relações explícitas independentes da organização física;
- domínio `substance` como único caminho de autoria, com IDs preservados e
  referências locais válidas para textos, mídias e vocabulários;
- protocolos sob `clinical/protocol/editorial/`, com IDs autorais, sequência, intervalos e
  retorno interno preservados; referências do molde não definem a identidade
  nem a organização da instância privada do app.

Asserções de preservação usam o relatório de revisão. Não escrever um conversor
ou um leitor de formato substituído para testar compatibilidade. Contagem igual
e JSON válido sozinhos não provam preservação de significado.

## Implementação Mínima

Editar a fonte por domínio, seguindo as dependências: referências compartilhadas,
life, substâncias, condições, organizações/produtos, documentos/mídia e protocolos.
Atualizar todos os consumidores de cada referência dentro do acervo. Na
renomeação para `substance` e `clinical/protocol/editorial/`, ajustar caminhos nos validadores,
documentos, configurações, modelos e testes deste repositório, preservando a
identidade das entidades, dos conceitos e das etapas autorais. Não manter alias
ou diretório paralelo de autoria. Não ativar leitura pelo servidor durante uma
edição parcial.

Manter uma definição canônica para cada classificação em taxonomies, com os
objetos em editorial. Inventários e relatórios ficam fora das raízes autorais.
Reescrever `knowledge/README.md`, `knowledge-authoring.md` e modelos de `authoring/`
para um único formato vigente. Corrigir suas referências locais e eliminar
instruções operacionais de autoria que exijam um contrato substituído.

Não criar scripts de conversão, migrations, importadores, fallback ou diretórios
de compatibilidade. Não apagar `backups/` e `nao-usar/`, nem usá-los como fonte.
Não acrescentar histórico do formato substituído aos guias de autoria.

## Quality Gate — Árbitro Cego

```bash
mise run check
mise run knowledge:check -- --root knowledge --mode authoring
mise run check:corpus
mise run check:publication
```

Todos retornam 0. `check:corpus` valida os contratos, referências e recursos do
estado atual das duas raízes. A preservação da reforma tem evidência separada do
gate corrente; a revisão registra a integridade dos fatos e recursos mantidos. Os testes
de organização verificam raízes taxonômicas, papéis de hospedeiro/alvo e produtos
compatíveis com o domínio dos protocolos.
`check:publication` testa seleções explícitas, não vazias, por locale e seus
casos negativos; publica-se apenas conteúdo que atende ao contrato. O relatório
lista separadamente cobertura de todo o acervo e lacunas editoriais por idioma,
sem exclusão silenciosa ou relaxamento de campos obrigatórios.

A documentação de autoria e os modelos passam pelos mesmos schemas. Revisar
como auditor os casos clínicos/semânticos identificados; dado não confirmado
permanece pendência, sem marcar esta fase aprovada por mera passagem do parser.

## Handoff

Atualizar [state.md](state.md) com evidências, seleções e lacunas editoriais.
Próxima fase: [10 — Escala e entrega](10-scale-and-handoff.md).
