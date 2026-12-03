# Acervo De Teste De Conhecimento

Esta fonte reúne exemplos completos para experimentar autoria, validação,
publicação por idioma e integração futura com DuckDB/SQLite. Mesmo quando usa
nomes reais, seus dados não são certificados como corretos. Fontes, classificações,
doses, autorizações e revisões sintéticas servem para exercitar o formato.

Os mesmos schemas de `knowledge/` validam esta raiz. As referências se resolvem
somente aqui; não há complementação pela fonte oficial. Cada manifesto possui
identidade estável, relações tipadas e nomes nos seis locales. Os exemplos cobrem
os dez perfis registrados, incluindo táxon, sinônimo, raça, variedade, grupo,
substância química/biológica, mistura, produto, organização, condição e protocolo.

A pasta `catalog/manufacturers/editorial/multimedia/` demonstra documentos por
locale e recursos PNG, WAV, MP4 e PDF. Os demais textos demonstram seções,
proveniência e relações. A revisão declarada verifica o exemplo estrutural;
não equivale a revisão clínica ou científica.

A partir da raiz do repositório:

```bash
mise run knowledge:check -- --root knowledge-test --mode authoring
mise run check:publication
```

O gate de publicação registra a seleção completa desta fonte nos seis idiomas.
Novos exemplos entram na checagem sem manter uma lista manual de IDs.
O acervo oficial registra separadamente sua seleção publicável e suas lacunas.
O build futuro escolhe uma raiz explicitamente; conteúdo de teste não é oferecido
como conteúdo oficial por seleção automática ou fallback.

Consulte [autoria](../knowledge-authoring.md) e a [ADR 013](../docs/plans/knowledge-reform/adr/013-authoring-and-test-corpus.md).
