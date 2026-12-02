# ADR 006 — Taxon E Relações Veterinárias De Life

Status: adotado na fase 03.

## Decisão

Life possui três perfis: taxon, breed e group. O ID do envelope é o taxonID;
nome científico, rank e status são explícitos, com fonte local da interpretação.
Táxon aceito usa parentNameUsageID; sinônimo usa acceptedNameUsageID e ocupa
pasta junto do destino aceito. A proximidade editorial não cria descendência.

Raças e variedades têm vínculo ao táxon e, quando aplicável, parentBreedId.
Grupos veterinários usam parentGroupId. Não recebem ranks ou nomes científicos
inventados. O manifesto ancestral mais próximo deve corresponder à relação
canônica. Diretórios sem manifesto continuam organizacionais.

Características opcionais mantêm origem, porte e medidas tipadas no nó.
Medidas têm unidade e fonte; contexto informa apenas o que é conhecido.
Nenhum valor é herdado ou convertido automaticamente. Identificação externa e
correspondência entre conceitos têm papéis distintos e fonte explícita.

## Consequências

Pastas continuam úteis para autoria; relações continuam resolvíveis sem nomes
de caminho. Reclassificar ou traduzir preserva ID e consumidores. A validação
retém metadados compactos, sem agregar textos/mídias nem reescrever a fonte.
Dados ativos são reformados na fase 09, sem migrations ou leitores alternativos.

Contrato e limites: [life-contract.md](../../../life-contract.md).
