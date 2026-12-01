# ADR 002 — Life Com Hierarquia Física E Relações Explícitas

Status: adotado para o plano; implementação pendente.

## Contexto

A organização taxonômica de pastas é parte da experiência de manutenção do
acervo. Táxons ancestrais e animais podem ter seus próprios textos e mídias.
O consumo precisa entender relações sem inferir significado de nomes de pasta.

## Decisão

Preservar a organização hierárquica. Cada nó tem manifesto próprio, ID estável,
perfil e vínculo explícito. O validador confere a coerência com a organização
física. O perfil científico usa Darwin Core; raças e grupos recebem semântica
veterinária explícita, sem ranks científicos inventados.

Não manter uma segunda árvore autoral global com os mesmos nomes e relações.
Rank não é profundidade de diretório. Mudar caminho não muda identidade.
Sinônimo aceito, pai taxonômico e grupo veterinário são relações diferentes.

## Consequências

A hierarquia continua útil para encontrar e criar conteúdo. Mover um nó requer
coerência com seu vínculo; inconsistências geram erro claro. Índices de navegação
e relações inversas são derivados pelo consumidor, não mantidos pelo autor.

Execução e provas: [fase 03](../03-life.md).
