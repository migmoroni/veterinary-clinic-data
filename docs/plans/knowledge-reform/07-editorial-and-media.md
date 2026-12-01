# Fase 07 — Markdown, Idiomas, Mídia E Proveniência

Dependências: fases 01–06. Esta fase fecha o componente editorial compartilhado
pelos perfis; não implementa renderização ou distribuição do app.

## Especificação

Manter um documento Markdown por locale junto à entidade. O autor trabalha com
seções reconhecíveis, caminhos legíveis e arquivos locais. O sistema precisa
identificar uma seção, documento ou mídia sem depender da posição no arquivo,
da tradução do título ou de hashes mantidos manualmente.

Autoria incompleta é explícita; publicação exige uma seleção fechada para o
idioma escolhido. Definir mínimo editorial por perfil, preservando os seis
locales existentes e diferenciando conteúdo compartilhado de tradução.

## Contrato/Schema

- Registrar seções por chave estável, com títulos localizados e regras por perfil.
  Fixar uma única sintaxe CommonMark para associar a seção ao documento; comparar
  a legibilidade em exemplos antes de fechar o contrato. Não usar ordinal.
- Definir propriedade de `_content/` e `_media/`, referências relativas, formatos
  permitidos, metadados e relação entre recurso compartilhado e variante por
  idioma. IDs de recursos sobrevivem a renomeação de arquivo quando a identidade
  editorial continua a mesma.
- Tipar imagem, áudio, vídeo e documento; autoria/licença, legenda e texto
  alternativo são condicionais à natureza e ao uso do recurso. Caminho e MIME
  declarado precisam ser coerentes, sem aceitar arquivo arbitrário executável.
- Definir bibliografia e referências de fatos/seções sem duplicar a mesma fonte
  em cada parágrafo. Uma fonte geral não comprova automaticamente cada alegação.
- Fixar política de HTML e esquemas de URL; links externos de citação são
  referências, não comandos de download. Mídia de pacote é local.
- Validar seletor de publicação por ID/locale e dependências; reportar falta de
  tradução por campo/seção. Não eliminar entidades silenciosamente.

## Teste

Provar seção reordenada ou com título traduzido mantendo identidade; documento
sem seção opcional; ausência de tradução obrigatória; seção desconhecida ou
duplicada; referência bibliográfica quebrada; mídia compartilhada entre locales
da entidade; recursos específicos por idioma e quatro tipos de mídia sintética.

Recusar escapes `..` fora da propriedade permitida, caminhos absolutos, symlink,
link para recurso inexistente, colisão de ID de mídia, esquema de URL proibido
e formato/conteúdo incompatível. Analisar Markdown pelo parser, incluindo links
de referência e texto em bloco de código; não localizar vínculos apenas por regex.

## Implementação Mínima

Criar schemas editoriais, registro de seções, regras e modelos com textos
sintéticos. Usar parser CommonMark declarado, sem criar motor Markdown próprio.
Verificação de mídia calcula tamanho/hash em fluxo e grava resultados fora da
fonte; não exige editor recalcular inventário. Não transcodificar ou empacotar
mídia nesta fase.

## Quality Gate — Árbitro Cego

```bash
mise run schemas:check
mise run check:editorial
mise run check
```

Todos retornam 0. Testes exercitam os seis locales, diferentes recursos e
diagnósticos com arquivo/seção/linha. Seleção publicável preserva fechamento de
referências; seleção incompleta falha sem fallback.

## Handoff

Atualizar [state.md](state.md) e o documento de padrões com a sintaxe escolhida.
Próxima fase: [08 — Protocolos](08-treatment-protocols.md).
