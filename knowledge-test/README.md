# Acervo De Teste De Conhecimento

Esta fonte permite experimentar autoria, relações, idiomas, documentos, mídias e
integração futura com DuckDB/SQLite. As entidades têm nomes e contextos concretos;
os fatos são ilustrativos, sem conferência científica ou regulatória nesta etapa.
Os mesmos schemas de `knowledge/` validam esta raiz. Cada referência resolve aqui.

## Organização

`biomedical/life/editorial/eukaryota/animalia/` reúne a hierarquia zoológica.
O ramo de cordados contém cães, gatos, raças, variedades e grupos veterinários.
O ramo de nematódeos contém `Toxocara canis`, separado das espécies hospedeiras.
Um sinônimo acompanha o nome aceito; gêneros não ficam avulsos na raiz.

`catalog/products/editorial/medications/` contém quatro produtos individuais:

- `antiparasitics/drontal-plus/`: comprimidos com três substâncias ativas.
- `antiparasitics/drontal-puppy/`: suspensão oral com identidade própria.
- `vaccines/defensor/`: vacina relacionada à raiva.
- `antibiotics/synulox-50-mg/`: uma formulação antimicrobiana.

Os componentes apontam para substâncias; caixas e frascos são apresentações do
produto. `biomedical/substance/` demonstra bases, sais, hidratos, antígeno e uma
mistura química. `biomedical/conditions/` reúne toxocaríase, raiva e piodermite,
com hospedeiros e agentes etiológicos em relações distintas.

`catalog/manufacturers/` contém organizações com nomes próprios. Em
`catalog/manufacturers/editorial/zoetis/`, arquivos PNG, WAV, MP4 e PDF servem
como controles de mídia, com autoria, direitos, legendas e referências no texto.
Não representam fotografias, publicidade ou documentos oficiais do fabricante.

`clinical/protocol/` contém moldes de vermifugação canina e vacinação antirrábica,
com produtos correspondentes, etapas, períodos e encerramento explícitos. Os
períodos testam a estrutura; não constituem calendários clínicos certificados.

## Verificação

```bash
mise run knowledge:check -- --root knowledge-test --mode authoring
mise run check:publication
```

O gate de publicação inclui a raiz inteira nos seis idiomas. Novos exemplos
entram sem manter uma lista manual de IDs. O acervo oficial registra separadamente
sua seleção publicável e suas lacunas; o build escolhe uma raiz explicitamente.

Consulte a [política de organização](../docs/knowledge-test-organization.md),
[autoria](../knowledge-authoring.md) e a [ADR 013](../docs/plans/knowledge-reform/adr/013-authoring-and-test-corpus.md).
