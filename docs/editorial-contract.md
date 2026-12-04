# Contrato Editorial

`editorial` é opcional no envelope. `_content/` e `_media/` pertencem somente à
entidade da pasta imediata. `knowledge-taxonomies/_standards/sections.json` registra seções e regras
por perfil; o modelo fica em [authoring/sections.json](../authoring/sections.json).
Os acervos oficial e de teste seguem as mesmas regras; exemplos são sintéticos.

O campo `editorial` também pertence às entidades em `taxonomies/`. Ele declara
conteúdo da entidade, independentemente de sua pasta. A taxonomia biológica
descritiva usa esse contrato para páginas, resumos e mídia de cada táxon;
consulte [taxonomias descritivas](descriptive-taxonomies.md).

## Documentos E Seções

`editorial.documents` associa locale a `{id, path, status, sectionSources?}`.
`path` é `_content/<locale>.md`; IDs são únicos entre documentos da entidade e
persistem durante revisões. `status` é `draft` ou `reviewed`. Ausência de locale
é tradução incompleta. Um documento declarado sempre deve existir.

A sintaxe é um heading H2 contendo somente um link CommonMark:

```markdown
## [Descrição](#description)

Texto da seção, com [evidência](source:manual).

### Detalhe livre

Subtítulos não definem seções novas.

## [Referências](#references)

[Manual utilizado](source:manual)
```

O parser lê `description`, independentemente do título e da posição. O registro
fornece títulos por locale; o texto no heading pode ser adaptado editorialmente.
Comparamos a âncora HTML seguida de heading (dois elementos, HTML desabilitado),
o sufixo `{#description}` (extensão fora de CommonMark) e o link no heading.
Adotamos o link, que funciona sem extensão nem comentário oculto. H1 é o título
opcional; H3–H6 são subtítulos. Corpo antes da primeira seção, H2 sem chave,
seção repetida/desconhecida ou não permitida pelo perfil são erros.

O registro é fechado e verifica perfis registrados, chaves únicas e referências.
Cada perfil tem seções permitidas e obrigatórias quando apresenta documento.
`condition.monograph` exige documento publicado com `description` e `references`;
`life.taxon` e `life.breed-classification` exigem documento publicado com
`description`. A configuração não pode
remover esses mínimos. A autoria admite documentos ainda não escritos.
Se uma entidade declara documentos, a publicação exige o documento
no locale solicitado. Documentos publicados precisam estar `reviewed`, conter
texto nas seções obrigatórias e títulos registrados no locale. Subtítulos,
separadores e blocos de código vazios não preenchem uma seção obrigatória. Seções opcionais
podem faltar. Revisão declarada não certifica a exatidão científica do texto.

`sectionSources` associa uma chave de seção a IDs de `sources` da entidade.
Citações `source:<id>` também vinculam a fonte à seção onde aparecem; a mesma
fonte é descrita uma vez no manifesto. No documento publicado, fontes utilizadas
precisam constar em `references`. A descrição de condição exige uma fonte
associada à sua seção, além de `data.definitionSourceId`. Fonte geral não é
atribuída automaticamente a cada fato. Campos estruturados mantêm seus próprios
`sourceId` conforme o perfil. Fonte local ausente é erro já na autoria.

## Links E HTML

A análise usa `markdown-it-py` no modo CommonMark. Links inline, por referência,
autolinks e imagens são analisados; exemplos em código não criam referências.
HTML é texto literal, sem execução ou embeds. O consumidor deve manter essa
política quando implementar a renderização.

Destinos permitidos: HTTP/HTTPS válido; `source:<id>`; `entity:<id>`;
`#<chave-de-seção>` presente; ou caminho relativo para mídia local declarada.
`entity:` exige entidade existente e pertencente à seleção de publicação.
Não se seguem URLs. Imagens externas, URLs relativas à rede (`//`), esquemas
executáveis, `data:`, `file:` e caminhos absolutos são recusados. Fragmentos e
queries em links de mídia não fazem parte do contrato. Escapes percentuais são
decodificados para conferir o caminho; um caminho não pode sair da entidade.

## Recursos E Variantes

`editorial.resources` contém `{id, kind, use, variants, ...}`. IDs são únicos
entre recursos da entidade, separados do espaço dos documentos; a identidade
qualificada é entidade + recurso. Renomear um arquivo preserva o ID do recurso.
`kind`: `image`, `audio`, `video`, `document`. `use`: `informative` ou `decorative`;
uso decorativo só se aplica a imagem.

Cada variante declara `path`, `mimeType` e, opcionalmente, `locale`. Uma variante
sem locale é compartilhada. Um recurso tem uma variante compartilhada OU um
conjunto de variantes por locale, sem duplicatas. Não há fallback de um locale
para outro. Caminho pertence a `_media/`, é normalizado e não tem extensão
executável. Referências Markdown usam caminhos relativos, por exemplo
`![Vista](../_media/vista.png)`. O caminho identifica o recurso na autoria; o ID
preserva sua identidade. Imagem inline só aceita recurso `image`.

Metadados opcionais de autoria: `creators`, `license: {name, url?}`, `sourceIds`,
`localizedContent: {alt?, caption?}`. Publicação de recurso utilizado exige
criadores e licença. Imagem informativa exige alt no locale, no recurso e no uso
Markdown; imagem decorativa exige alt vazio no Markdown e não declara alt no
recurso. Áudio, vídeo e documento exigem caption no locale. O consumidor futuro
usará esses metadados para apresentação; não há player ou transcodificação aqui.
Recursos sem uso no documento não entram no conjunto publicável e não exigem
tradução para aquele locale. Todos os arquivos declarados são verificados na
autoria, inclusive variantes em outros idiomas. Um link para uma variante do
idioma errado falha ao publicar o documento.

Formatos iniciais: PNG (`image/png`), JPEG (`image/jpeg`), WebP (`image/webp`),
WAVE (`audio/wav`), MP3 (`audio/mpeg`), MP4 (`video/mp4`) e PDF
(`application/pdf`). Extensão, MIME, natureza e assinatura precisam concordar.
A verificação reconhece cabeçalhos estruturais; não é um decodificador completo,
scanner de conteúdo ativo ou prova de reprodução. Arquivos consumidos pelo app
continuam sujeitos às proteções do renderer. Ampliar formatos exige contrato e
casos de teste próprios. SVG/HTML não são formatos de mídia deste contrato.

## Integridade, Inventário E Limites

Toda leitura rejeita symlinks, arquivos especiais e mudanças durante a leitura.
Arquivos fora dos manifestos, inclusive mídias e textos órfãos, são erros. Não
há inventário autoral de bytes. Mídia é lida em blocos de 1 MiB para SHA-256;
somente até 64 KiB de cabeçalho são retidos. Limite por recurso: 8 GiB; por
Markdown: 4 MiB. Os limites de entradas, entidades e diagnósticos são os comuns.
Não se carregam todos os textos ou bytes de mídia na memória.

O comando `knowledge:check` aceita `--media-inventory <arquivo>` fora da raiz da
fonte. A saída JSONL técnica registra entidade, recurso, variante/locale, caminho,
MIME, bytes e SHA-256. Não é corpus intermediário nem entrada do DuckDB. Uma
validação inválida não publica esse inventário. Nenhuma saída escreve na fonte.
Diagnósticos de Markdown incluem arquivo, seção, linha e identidade relacionada.

Gate: `mise run schemas:check`, `mise run check:editorial`, `mise run check`.
