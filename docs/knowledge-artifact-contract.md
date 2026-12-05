# Contrato De Artefatos De Conhecimento

Estado: especificação do planejamento; schemas e operação têm aceite em
[P01–P07](plans/knowledge-producer/README.md) e
[H02–H07](../../veterinary-clinic/docs/plans/knowledge-server/README.md).
Esta documentação não afirma que o produtor ou o recebimento já estão implementados.

## Fronteira E Proprietário

O produtor mantém schemas de saída e DDL em `src/vet_knowledge/contracts/`.
Hub e app recebem somente o kit declarativo fixado e seus casos de conformidade.
O kit materializado não é editado no consumidor; sua origem é única e versionada.
O contrato autoral permanece separado do formato de entrega.

## Unidade De Entrega

Um conjunto concluído contém exatamente os locales solicitados, cada um com
seu SQLite, manifesto dos objetos necessários, bytes de mídia disponíveis,
proveniência, licenças e, quando declarados, deltas base → destino. O banco
operacional do Rails e os arquivos de autoria não fazem parte do pacote.
O manifesto de entrega é distinto do manifesto público assinado pelo hub.

P01 fecha os schemas, nomes e enquadramentos canônicos destes campos:

| Informação | Regra |
| --- | --- |
| Formato da entrega | Versão explícita, diferente da versão SQLite |
| Identidade da entrega | Derivada dos bytes canônicos do manifesto, sem autorreferência |
| Catálogos | Locale, schema, caminho relativo, bytes, SHA-256 e digest lógico |
| Objetos | Hash, bytes, tipo e caminho verificáveis; inventário completo |
| Proveniência | Motor/commit/contratos, revisão da fonte e editorial escolhido |
| Direitos | Origem, licença, fontes, atribuições e direitos específicos preservados |
| Deltas | Codec/versão, base e destino exatos, locale/schema e prova final |
| Diagnóstico | Relatório separado de erros operacionais e validade autoral |

O ID público da entidade permanece o declarado no `_entity.json`. IDs de entrega,
arquivo, mídia e revisão não substituem essa identidade. O digest lógico de um
locale não inclui horário, caminhos, identidade da release ou revisão global.
Hash físico é calculado sobre bytes fechados; mudar proveniência não implica
mudança do conteúdo lógico de todos os idiomas.

## Fechamento E Recebimento

O produtor escreve em staging exclusivo, verifica SQLite/objetos/manifesto,
sincroniza e renomeia para `outbox/ready/<id>` no mesmo filesystem. O conteúdo
concluído é imutável. Não se identifica completude pela presença isolada de um
arquivo `.sqlite3`, por timestamp ou pelo último diretório encontrado.

O hub recebe o ID de uma entrega na inbox configurada, sem caminho/URL/comando
arbitrário no pedido. Confere o manifesto, inventário, limites, compatibilidade,
hashes, disponibilidade de objetos e integridade do SQLite. Copia os arquivos
necessários para seu staging e fecha armazenamento próprio antes de registrar
sucesso. O produtor não altera o banco operacional do hub.

Idempotência vincula chave e pedido canônico. Uma nova tentativa não duplica
release nem aceita bytes diferentes sob a mesma identidade. Falha, falta de
espaço, concorrência ou interrupção deixam a entrega indisponível para publicação.
A ordem filesystem/transação e a recuperação são testadas explicitamente.

Recebimento é administrativo e não publica. Publicação exige conjunto registrado,
completo e compatível; o hub mantém canais, sequência, assinatura, retenção e
downloads. Hashes não autenticam o autor: confiança vem da entrega administrativa
autorizada e da assinatura do manifesto público para os clientes.

## Verificação Dos Consumidores

Hub e app verificam o artefato sem repetir a validação autoral. Usam schema de
manifesto, hashes e driver SQLite nativo para versão/DDL/metadados, integridade,
FKs e digest conforme o contrato. SQL/editorial recebido não é executado como
código. Limites, caminhos, symlinks e arquivos especiais são verificados em cada
fronteira de entrada. Catálogos são abertos somente leitura após instalação.

A origem `knowledge-test` permanece explícita. Não a promover silenciosamente
como conteúdo oficial. Nenhum pacote recebe certificação de fatos clínicos pela
validação técnica. O app conserva referências privadas quando uma entidade sai
do pacote, e instancia templates de clinical em estrutura própria.

## Atualizações E Empacotamento

P06 escolhe um codec e fecha sua interoperabilidade. O hub oferece apenas deltas
produzidos e recebidos; nunca os calcula durante download. A base física/lógica
exigida pelo codec é verificada. Primeira obtenção, ausência de delta aplicável,
mudança de schema e delta maior usam snapshot compatível conforme a política.
Mídias verificadas por hash podem ser reutilizadas entre versões e idiomas.

O acervo e os pacotes ficam fora das imagens. O produtor recebe fonte somente
leitura e saída gravável; o hub recebe inbox somente leitura e estado próprio.
O ensaio local usa as duas imagens, fontes/estado temporários e HTTP em loopback.
As fases registram limites de recursos, arquitetura e identidade das imagens.

## Contratos Relacionados

- [Fonte](knowledge-source-contract.md): autoria e leitura dos originais.
- [SQLite](knowledge-sqlite-contract.md): relações, números e identidade lógica.
- [Produtor](plans/knowledge-producer/contracts.md): módulos, limites e gates.
- [Hub](../../veterinary-clinic/docs/plans/knowledge-server/contracts.md): recebimento e distribuição.
