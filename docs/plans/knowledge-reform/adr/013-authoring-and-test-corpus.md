# ADR 013 — Autoria Incompleta E Editoriais Independentes

Status: adotado; decisões expressas do autor.

`knowledge/` contém os objetos oficiais e `knowledge-test/` os objetos para
experimentar dados completos, relações, idiomas, documentos e mídias. Ambos usam
os mesmos perfis, schemas e validadores. O editorial é escolhido explicitamente
e combinado com `knowledge-taxonomies/`, conforme a [ADR 017](017-shared-taxonomies.md).
As referências não são resolvidas no outro editorial.

Autoria aceita fatos desconhecidos omitidos. Em life, nome científico, rank,
status e fonte da interpretação podem faltar. Natureza de substância também pode
faltar. Não preencher fatos por inferência nem usar valores fictícios no acervo
oficial. Identidade, tipos, relações declaradas, caminhos, fontes referenciadas,
unidades, checksums e contradições continuam verificados. Um vínculo a um táxon
em elaboração não o torna aceito: publicar exige a definição científica completa.

A publicação continua exigindo completude da seleção e de suas dependências por
locale. Campo ausente não é erro na autoria quando desconhecido; campo presente
inválido é erro. Não existem schemas permissivos exclusivos para testes.

Objetos demonstrativos pertencem a `knowledge-test/`. Seus valores sintéticos são estruturalmente
válidos; fontes e revisão se identificam como demonstração. Mesmo nomes reais não
certificam correção científica, clínica ou regulatória nessa base. O acervo de teste
não é uma fonte de publicação oficial nem um formato intermediário para DuckDB.

O produto preserva a cobertura de mercado em `marketAreas`, distinta da
disponibilidade de apresentação e da autorização. Estágios de vida e espectro
terapêutico são fatos tipados opcionais, com fonte. Um alvo pode ter finalidade
ainda desconhecida na autoria; sua publicação exige `purpose` explícito.

Contrato: [autoria comum](../../../common-contract.md).
Reforma: [fase 09](../09-corpus-reform.md).
