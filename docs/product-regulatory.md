# Regulação De Produtos

O perfil `catalog.regulatory-concept`, versão 1, descreve conceitos regulatórios
em `catalog/products/taxonomies/regulatory/`. Os produtos medicinais registram
sua aplicação em `data.regulatory`. Substâncias descrevem identidade, relações,
conteúdo científico e classificações MeSH/ChEBI; não possuem estado regulatório
comercial. Propriedades toxicológicas continuam no conteúdo científico.

## Organização E Dependências

```text
catalog/products/
  taxonomies/regulatory/
    us-fda/prescription/
      _entity.json
      _content/en-US.md
    eu-ema/prescription/
      _entity.json
      _content/en-US.md
    br-mapa/veterinary-prescription-notification/
      _entity.json
      _content/pt-BR.md
  editorial/medications/...
```

Cada conceito ocupa uma pasta própria, com fontes, resumo opcional e páginas.
A organização dentro de regulatory é livre; nomes e caminhos não são vínculos.
`broaderIds` declara conceitos mais amplos do mesmo sistema, sem ciclos. As
referências adotadas podem ser listas planas; não se inventa hierarquia científica
para requisitos que não possuem essa relação.

Produto → conceito regulatório → organização responsável pelo sistema e lugares
cobertos. O conceito não contém listas inversas de produtos ou substâncias.
Autorizações e apresentações são subitens do produto, com IDs locais estáveis.
Todos os arquivos são lidos diretamente. Validação não consulta serviços externos
nem produz um acervo intermediário para o DuckDB.

## Referências Adotadas

| Sistema local | Conteúdo | Referência/edição consultada |
| --- | --- | --- |
| us-fda | OTC, Rx, VFD | FDA, consulta 2026-12-03 |
| us-dea | Schedules I–V | DEA, consulta 2026-12-03 |
| eu-ema | Três termos veterinários de fornecimento | RMS 100000072051; Vet EU IG 1.13, 2026-11-27 |
| br-anvisa-prescription | Notificações A/B e Receita de Controle Especial | Portal SNCR e RDC 1000/2025, consulta 2026-12-03 |
| br-anvisa-retention | Retenção no âmbito da RDC 471/2021 | Texto com alterações da RDC 973/2025, consulta 2026-12-03 |
| br-mapa | Notificações de receita e aquisição veterinária | Orientação MAPA: IN 35/2017 e IN 55/2018, consulta 2026-12-03 |
| eu-mrl | Categorias das tabelas 1 e 2 | Estrutura do Regulamento 37/2010, publicado em 2010-01-20 |

São **19 conceitos e sete organizações** de referência. Os sistemas brasileiros
cobrem BR; os americanos, US. A cobertura europeia deste recorte é PT, ES e FR.
`jurisdictionIds` registra a cobertura suportada pelo acervo, não pretende enumerar
todo o território em que a norma existe. Ampliá-la exige conferir a referência e
adicionar lugares existentes, de forma consistente em todos os conceitos do sistema.

Fontes primárias:

- [FDA — categorias de fornecimento](https://www.fda.gov/animal-veterinary/resources-you/fda-regulation-animal-drugs).
- [DEA — Controlled Substance Schedules](https://www.deadiversion.usdoj.gov/schedules/schedules.html).
- [EMA — guia veterinário, capítulo 2](https://www.ema.europa.eu/en/documents/regulatory-procedural-guideline/eu-implementation-guide-ig-veterinary-medicines-product-data-union-product-database-chapter-2-format-electronic-submission-veterinary-medicinal-product-information_en.pdf).
- [Anvisa — modelos de receituários](https://www.gov.br/anvisa/pt-br/assuntos/medicamentos/controlados/sncr/modelos-de-receituarios).
- [Anvisa — RDC 471/2021](https://anvisalegis.datalegis.net/action/ActionDatalegis.php?acao=detalharAto&cod_menu=9882&cod_modulo=310&nomeTitulo=codigos&numeroAto=00000471&orgao=RDC%2FDC%2FANVISA%2FMS&seqAto=000&tipo=RDC&valorAno=2021).
- [MAPA — notificações veterinárias](https://www.gov.br/agricultura/pt-br/assuntos/insumos-agropecuarios/insumos-pecuarios/produtos-veterinarios/cadastro-de-medicos-veterinarios/orientacoes-sobre-cadastro-medico-veterinario-emissao-notificacoes).
- [Comissão Europeia — Regulamento 37/2010](https://eur-lex.europa.eu/eli/reg/2010/37(1)/oj/eng).
- [DGAV — medicamentos veterinários](https://www.dgav.pt/medicamentos/conteudo/medicamentos-veterinarios/).

O recorte contém conceitos e definições, não listas completas de substâncias
controladas, limites numéricos de resíduos, períodos de carência, modelos de
receituário ou decisões sobre cada marca. A data de consulta não equivale ao
início de vigência. Edições e fontes ficam em
[standards.lock.json](../contracts/knowledge/standards.lock.json).

## Conceitos

`data` exige:

| Campo | Contrato |
| --- | --- |
| system | URI estável do sistema; os namespaces urn:vet:regulatory: são próprios deste catálogo |
| code | Código ou chave do conceito; não é o ID global da entidade |
| codeOrigin | official quando fornecido pela referência; local para chave editorial fundamentada em norma |
| version | Edição ou recorte documental explícito |
| kind | supplyStatus, controlSchedule, prescriptionRequirement ou useRestriction |
| assignmentMode | direct ou presentationSummary |
| authorityId | catalog.organization responsável pela referência |
| jurisdictionIds | Lista explícita de geo.place cobertos no acervo |
| sourceId | Fonte local que define o conceito |

O par system/code é único no acervo. Um sistema usa uma única edição, tipo,
autoridade e cobertura. `broaderIds` é opcional. Código e edição não aceitam
quebras de linha. Códigos não são repetidos em identifiers.

Os códigos RMS 200000017698, 200000017695 e 200000017699 são fornecidos pela EMA.
As abreviações FDA e os numerais DEA preservam os termos da fonte. Chaves como
notification-a e table-2 são locais; não são anunciadas como códigos oficiais de
uma terminologia publicada. Nenhum namespace próprio afirma conformidade FHIR.

`presentationSummary` representa uma informação agregada do produto quando a
fonte informa exceções por embalagem. Só pode aparecer em supplyStatus e ser
atribuído ao produto. O termo RMS 200000017699 usa esse modo. Ele não é uma
condição de uma apresentação nem identifica automaticamente quais são as exceções.
Detalhes conhecidos são declarados nos vínculos de cada apresentação.

## Atribuições Dos Produtos

`data.regulatory` é opcional e pertence a produtos kind medicinal. Cada entrada
exige conceptId, jurisdictionId, authorityId, asOf, sourceId e scope:

```json
{
  "conceptId": "reg-eu-ema-prescription",
  "jurisdictionId": "pt",
  "authorityId": "authority-dgav",
  "asOf": "2026-12-03",
  "sourceId": "product-information",
  "scope": {
    "level": "presentations",
    "presentationIds": ["box-10-tablets"]
  }
}
```

scope é explicitamente `product` ou `presentations`. No segundo caso, a lista
não vazia resolve no próprio produto. Declarar product afirma um escopo para o
produto inteiro; não significa que uma apresentação desconhecida foi analisada.
A jurisdição deve pertencer à cobertura do conceito. O idioma da interface ou
do documento nunca determina a jurisdição.

authorityId identifica a autoridade competente no contexto da atribuição. Ela
pode diferir da organização que mantém a terminologia: DGAV pode contextualizar
um termo RMS mantido pela EMA. sourceId resolve nas fontes do produto, não nas
fontes do conceito. A definição do termo não prova sua aplicação a uma marca.

asOf registra a data de verificação da afirmação. validFrom e validUntil,
opcionais, registram os limites conhecidos de vigência, inclusivos. Ausência
não inventa uma data de início/fim. Uma data desconhecida também não prova que
a condição ainda está em vigor hoje. A autoria atualiza as evidências atuais;
asOf não serve para manter afirmações contraditórias como histórico paralelo.

notes permite contexto textual localizado. Sua presença exige tradução no idioma
publicado. Notas não são predicados executáveis nem anulam conflitos estruturais.
Qualificações por espécie, tecido, alimento, uso ou limites de uma norma devem
ser preservadas na fonte e explicação; o validador não decide sua aplicação.

authorizationId pode apontar ao id de uma autorização do mesmo produto. Se
presente, exige mesma autoridade/jurisdição e escopo contido no da autorização.
Uma autorização limitada a apresentações não sustenta um vínculo declarado para
todo o produto. O vínculo é opcional: uma informação documental conhecida não
obriga a inventar número de registro, titular ou autorização.

## Integridade E Ausências

- Códigos, fontes, lugares, autoridades, pais e subitens precisam resolver.
- Datas devem ser válidas e validFrom não pode exceder validUntil.
- Atribuições do mesmo conceito não se sobrepõem em jurisdição, apresentações e
  vigência. Fontes diferentes não duplicam a afirmação; suas evidências podem ser
  reunidas no registro autoral e na fonte correspondente.
- supplyStatus e controlSchedule são exclusivos dentro do mesmo sistema/contexto.
  Produtos podem ter condições diferentes em apresentações ou períodos distintos.
- prescriptionRequirement e useRestriction admitem requisitos concomitantes.
  Eixos diferentes também coexistem, sem equivalência automática entre sistemas.
- Um resumo por apresentação pode coexistir com detalhes de apresentações, mas
  não com uma condição única contraditória atribuída ao produto inteiro.

Não declarar regulatory significa informação não cadastrada. Não equivale a
venda livre, não controlado, autorização ou ausência de risco. Ingredientes,
MeSH, ChEBI, categoria comercial e disponibilidade não produzem vínculos
regulatórios implícitos. Dois produtos com ingredientes iguais mantêm afirmações
independentes.

## Autoria E Publicação

Autoria permite páginas, nomes, traduções e atribuições pendentes. Um conceito
publicado exige nome no idioma, documento reviewed, description e references
preenchidas, além de fontes e dependências selecionadas. O registro editorial
não pode remover esse mínimo.

No acervo oficial, os conceitos possuem páginas draft no idioma da referência.
Os produtos não recebem afirmações jurídicas presumidas. O teste possui páginas
nos seis locales, com textos de referência identificados como exemplos, e quatro
produtos com cenários demonstrativos. As atribuições test-regulatory não afirmam
a situação real da marca; revisão estrutural não certifica conteúdo jurídico.

O consumidor deve preservar sistema, código, edição, modo de atribuição, fonte,
jurisdição, autoridade, escopo, datas e notas. Um resumo não é propagado como
status de apresentação; ausência de dados não produz permissão de uso ou venda.
As fontes e atribuições acompanham os pacotes. Esta fase não implementa um motor
de prescrição, autorização automática ou avaliação legal no app.

Gate específico: `mise run check:product-regulatory`. Contrato principal:
[catálogo](catalog-contract.md). Guia prático:
[autoria regulatória](../authoring/models/product-regulatory.md).
