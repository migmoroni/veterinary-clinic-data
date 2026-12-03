# Organização Do Acervo De Teste

`knowledge-test/` usa os mesmos schemas e as mesmas relações da fonte oficial.
O acervo apresenta um recorte veterinário coerente, com nomes de entidades reais.
Seus fatos, traduções e períodos não recebem conferência científica nesta etapa.

## Life

As raízes representam domínios biológicos. Os descendentes ocupam a hierarquia
de sua classificação; cada relação explícita corresponde ao ancestral editorial.
Um gênero ou uma espécie não constitui uma raiz avulsa deste recorte de teste.
Sinônimos ficam junto do nome aceito. Raças pertencem à espécie/subespécie;
variedades pertencem à raça. Grupos veterinários não recebem rank científico.

O ramo de cães e gatos e o ramo de nematódeos permitem distinguir hospedeiros,
população de um produto e agentes etiológicos. O táxon da população atendida
não é reutilizado como alvo a tratar, prevenir ou controlar no mesmo produto.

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
