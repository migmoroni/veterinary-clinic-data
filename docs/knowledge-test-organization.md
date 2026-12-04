# Organização Do Acervo De Teste

`knowledge-test/` usa os mesmos schemas e as mesmas relações da fonte oficial.
A composição usa `knowledge-taxonomies/` e os objetos deste editorial. O acervo
apresenta um recorte veterinário coerente, com nomes de entidades reais.
Seus fatos, traduções e períodos não recebem conferência científica nesta etapa.

## Life

A classificação biológica fica em
`knowledge-taxonomies/biomedical/life/taxonomies/biological/`. As raízes deste
recorte representam domínios biológicos, com pais e nomes aceitos explícitos.
Os objetos ficam em `life/editorial/` como `life.entry`, com
`classification: {id, profile}` para o táxon científico em qualquer rank ou
para o nível descritivo `breeds` da espécie ou subespécie. Variações editoriais
com pai conhecido declaram `parentEntryId`. `breeds` define a classificação geral de raças, sem rank científico
ou raças individuais na árvore taxonômica. A organização editorial é livre; este acervo usa a hierarquia como
convenção. Dentro de `editorial/`, as pastas usadas apenas para organizar
níveis classificatórios não têm manifesto. Em `taxonomies/biological/`, cada
nível possui `_entity.json`, resumo e seis documentos em `_content/`, com página
própria e referências locais. O contrato está em
[taxonomias descritivas](descriptive-taxonomies.md).

Conformação craniana e condição racial são eixos em `taxonomies/`. A raça Pug
exemplifica a seleção de braquicefalia. “Sem raça definida” não cria uma raça
nem um objeto que represente toda a espécie.

O ramo de cães e gatos e o ramo de nematódeos permitem distinguir hospedeiros,
população de um produto e agentes etiológicos. O táxon da população atendida
não é reutilizado como alvo a tratar, prevenir ou controlar no mesmo produto.

## Regra Comum

Todos os objetos, incluindo localidades e protocolos, vivem em `editorial/`
de seu domínio. As definições vivem na fonte compartilhada em `<domínio>/taxonomies/`.
Mover uma pasta não muda relações ou classificações; os IDs escritos nos
manifestos são a fonte de verdade.

## Catálogo

Cada pasta de produto identifica um produto individual, com nome próprio.
Componentes da formulação referenciam substâncias. Caixas, frascos e quantidades
ficam em `presentations`. Uma formulação com vários princípios ativos continua
sendo um único produto. O acervo não contém conjuntos de produtos.

Produtos de formulação diferente possuem identidade e pasta próprias. As pastas
organizacionais agrupam antiparasitários, vacinas e antibióticos; não representam
produtos. Os fabricantes têm identidades concretas. Mídias pertencem à entidade
que as apresenta, com seus direitos e legendas, sem criar uma organização só
para guardar arquivos multimídia.

## Substâncias, Condições E Clinical

Substâncias usam nomes próprios. Base, sal, hidrato, antígeno e mistura mantêm
suas identidades e relações químicas/biológicas. Mistura de substâncias não é
conjunto de produtos comerciais.

Condições têm nome e contexto clínico reconhecíveis. `relevantTaxa` identifica
hospedeiros; `etiologicAgents` identifica agentes. Produtos usam alvos e
finalidades explícitas. Identificadores regulatórios desconhecidos permanecem
ausentes em vez de simular registros reais.

Protocolos são moldes nomeados por finalidade e população. Vacinas referenciam
produtos do ramo vacinal; moldes antiparasitários referenciam antiparasitários.
Seus períodos e encerramento são explícitos. Esses exemplos exercitam a
materialização no app sem constituir calendários ou prescrições certificados.

## Verificação

`mise run check:corpus` valida o estado atual de ambas as raízes. O inventário
de preservação da reforma permanece como evidência separada da autoria corrente. `mise run check:publication`
inclui toda a base de teste nos seis idiomas, com dependências completas.
Os testes do acervo verificam também a organização taxonômica e os papéis entre
domínios descritos aqui. O acervo oficial mantém sua autoria incompleta válida.
