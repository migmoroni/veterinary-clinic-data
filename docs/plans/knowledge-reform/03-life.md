# Fase 03 — Life Com Darwin Core

Dependência: [02](02-vocabularies-and-places.md). Ler a seção Life do documento
de padrões e o [ADR 002](adr/002-life-hierarchy.md).

## Especificação

Definir nós taxonômicos e conhecimento veterinário mantendo a hierarquia de
pastas que facilita a autoria. Táxons ancestrais podem ter conhecimento próprio;
não são apenas diretórios decorativos. Raças e grupos de animais precisam de
representação honesta, sem se tornarem ranks científicos artificiais.

Antes do schema, fechar os casos: táxon científico, sinônimo, raça, subgrupo de
raça e grupo sem raça definida. Identificar se cada associação significa
parentesco taxonômico, aceitação de nome ou pertencimento a um grupo veterinário.

## Contrato/Schema

- Perfil taxonômico com os termos Darwin Core escolhidos, incluindo nome,
  rank e pai explícitos. Mapear o `id` interno a `taxonID` sem duplicar autoria.
- Perfis/discriminadores veterinários para raça e grupo, com referência ao
  táxon e ao eventual grupo pai; não exigir nome científico inventado.
- Um manifesto por nó, com conteúdo opcional no próprio nó. Não manter uma
  entidade de conteúdo e outra árvore autoral para repetir sua taxonomia.
- Fixar coerência entre pai declarado e pasta ancestral correspondente, incluindo
  raízes e diretórios organizacionais. Não exigir todos os ranks intermediários
  quando a classificação documentada não os usa.
- Separar nome científico, nome aceito, nomes populares por locale e aliases.
  Definir fonte da classificação e semântica das correspondências externas.
- Características veterinárias tipadas: origem, porte e medidas por contexto,
  unidade, sexo e estágio. Permitir informação parcial sustentada por fonte.
  Ausência não significa valor zero, desconhecido universal ou herança automática.

## Teste

Fixtures: ancestral com monografia; espécie sem todos os ranks intermediários;
raça; grupo misto; sinônimo com nome aceito; origem variável; medida parcial com
unidade. Casos negativos: pai inexistente/de tipo errado; ciclo; pasta divergente;
rank deduzido da profundidade; nome popular como nome científico; identidade
duplicada; intervalo inválido; medida sem unidade.

Testar mover um nó com sua relação atualizada preservando IDs, e alterar seu
nome preservando referências vindas de produto/protocolo sintéticos. A relação
de sinônimo não pode ser tratada como pai taxonômico.

## Implementação Mínima

Criar schemas, fixtures, regras de integridade e modelos de autoria dos perfis.
Acrescentar verificação de hierarquia que informe pai esperado, pai declarado
e caminhos envolvidos. Não implementar reorganizador automático de pastas,
importação GBIF ou conversão de dados anteriores.

## Quality Gate — Árbitro Cego

```bash
mise run schemas:check
mise run check:life
mise run check
```

Comandos retornam 0 e demonstram identidade estável, relações distintas e
coerência física/lógica. O relatório de fixtures discrimina táxons, raças e grupos;
não aprova tudo por aceitar um campo livre de tipo ou classificação.

## Handoff

Atualizar [state.md](state.md) e os mapeamentos Darwin Core. Próxima fase:
[04 — Substâncias](04-substances.md).
