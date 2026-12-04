# Fase 01 — Contrato Comum E Validação

Dependências: nenhuma. Leia [contracts.md](contracts.md) e a parte transversal de
[knowledge-standards.md](../../knowledge-standards.md).

## Especificação

Definir o mínimo necessário para criar uma entidade identificável, validável e
legível diretamente pelo DuckDB. O acervo ativo permanece intacto nesta fase.
Inventariar os tipos de entidade, campos e relações encontrados em `knowledge/`
somente para identificar requisitos e casos reais; não escrever um importador.

Fechar a sintaxe do envelope, a distinção entre versão de perfil e revisão de
conteúdo, os escopos de IDs e o formato de identificação externa/proveniência.
Preservar os IDs existentes compatíveis com a identidade representada; não
exigir trocar todos os IDs por UUID para obter uniformidade visual.

Declarar dependências, versões, licenças e limites de arquivos antes da lógica
de validação. Usar a base de ferramentas declarada nos contratos; qualquer
biblioteca adicional exige aplicar o Stop & Ask.

## Contrato/Schema

- Criar `src/vet_knowledge/contracts/knowledge/common/` com envelope, identificadores, fontes,
  campos localizados, quantidades, intervalos e referências tipadas reutilizáveis.
- Criar o registro de perfis/versões, os formatos de diagnósticos e o registro
  `standards.lock.json`. Metaschemas e referências se resolvem localmente.
- Definir ausência, `null`, vazio e desconhecido sem torná-los sinônimos.
  Metadados opcionais não são campos obrigatórios preenchidos com placeholders.
- Definir os modos `authoring` e `publication`: o segundo recebe seleção explícita
  e locale; rejeita seleção vazia e dependências incompletas.
- Fechar regras de descoberta: somente `knowledge/`, nomes reservados,
  propriedade dos arquivos, caminhos locais, exclusões técnicas e symlinks.
- Definir matriz de referências sem criar uma DSL: campo, destino,
  cardinalidade, escopo, regra de ausência e publicação.

Validar os schemas pelo metaschema antes de implementar verificações de domínio.

## Teste

Usar fixtures sintéticas mínimas: entidade válida; ID duplicado; campo
desconhecido; perfil/versão desconhecidos; identificador externo sem sistema;
chave JSON duplicada; valor não finito; locale não permitido; caminhos escapando
da raiz; symlink; seleção de publicação vazia; tentativa de resolver schema
remoto. Os testes devem conferir erro, arquivo e posição/campo.

Provar que mudar ordem de chaves JSON ou nome de pasta não muda identidade e
que uma alteração de contrato não é confundida com revisão de conteúdo.

## Implementação Mínima

Preparar mise e dependências locais fixadas, sem importar o pipeline Rails.
Criar um comando pequeno de validação com descoberta controlada, JSON Schema e
diagnósticos. Habilitar Ruff, mypy estrito e testes `unittest`; implementar
primeiro `schemas:check`, depois as verificações de conjunto.

Criar modelos mínimos de autoria e configuração de editor para completar campos
do perfil. Esses modelos não escrevem inventários, hashes ou registros de build.
Não alterar `knowledge/` nem substituir seus dados por exemplos.

## Quality Gate — Árbitro Cego

Comandos a implementar nesta fase, executados na raiz do workspace de dados:

```bash
mise run schemas:check
mise run check:common
mise run check
```

Todos retornam 0; todos os casos negativos falham com diagnósticos específicos
no teste correspondente. O runner recusa suíte vazia. O ambiente preparado
funciona offline. Um inventário antes/depois confirma que `knowledge/` não mudou.

## Handoff

Registrar versões, gates e evidências em [state.md](state.md). Próxima fase:
[02 — Vocabulários e localidades](02-vocabularies-and-places.md).
