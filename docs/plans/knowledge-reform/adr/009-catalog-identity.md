# ADR 009 — Produto, Preparação E Unidade Comercial

Status: adotado na fase 06.

## Decisão

catalog.organization representa a organização reutilizável; fabricante, marca
e distribuição são papéis nos vínculos do produto. Autoridade e titular ficam
na autorização contextualizada. Não duplicar capacidades ou listas inversas.

catalog.product identifica um produto comum ou uma preparação medicinal definida.
A formulação é inline e única por produto. Composição, forma ou concentração
diferente exige outro produto/ID; tamanho ou quantidade de embalagem tem ID
local de apresentação. Essa granularidade evita outro nível global de identidade
sem necessidade de compartilhar formulações entre produtos comerciais.

Componentes e apresentações têm IDs locais em espaços distintos. Referências
levam produto e subitem separados, sem posição da lista ou concatenação opaca.
Consumidores de contrato verificam perfil proprietário, existência e fechamento.

Razão da composição descreve a preparação fornecida; conteúdo da embalagem e
contagem de embalagens são outros campos. Dimensões são verificadas sem converter
valores, potência, sal/base, concentração após preparo ou dose por suposição.
GTIN pertence à unidade comercial e sua chave de comparação tem 14 dígitos;
GLN de parte pertence à organização. Ambos são opcionais e não confirmam atribuição.

## Consequências

Uma monografia reúne embalagens sem repetir a fórmula. A mesma organização pode
ser fabricante e distribuidor em vários produtos. Códigos regulatórios exigem
sistema, autoridade, titular, jurisdição e escopo. Não existe campo por país nem
estoque, venda, lote ou prescrição. Afirmações têm fontes; validação estrutural
não é revisão clínica/regulatória. A reforma do acervo ocorre na fase 09, sem
conversor ou leitura de formato substituído.

Contrato e referências: [catalog-contract.md](../../../catalog-contract.md).
