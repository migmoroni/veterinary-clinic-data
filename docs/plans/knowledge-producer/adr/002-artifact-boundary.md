# ADR 002 — Artefatos Prontos Como Fronteira

Status: adotada para implementação neste plano e em knowledge-server.

## Decisão

O produtor emite um conjunto imutável de catálogos por idioma, objetos de mídia,
manifesto, proveniência e deltas quando presentes. O
[contrato de artefatos](../../../knowledge-artifact-contract.md) define sua
integridade e compatibilidade. Fonte e código Python não integram essa entrega.

O hub recebe por operação autenticada e identifica a entrega pelo manifesto.
Verifica arquivos e SQLite, copia para armazenamento próprio, registra sucesso
e só depois permite publicação explícita. O manifesto público assinado, canais,
retenção e downloads pertencem ao hub; a credencial de publicação não vai ao produtor.

## Motivo E Consequências

Produtor e distribuidor podem executar em máquinas distintas com a mesma
fronteira. Entregar bytes fechados permite reproduzir o build e testar o hub
sem acervo, motor ou rede entre serviços de geração.

O recebimento precisa de idempotência, integridade e recuperação próprias.
Hash verifica bytes; a confiança em quem entrega vem do canal administrativo.
Não se deduz correção clínica somente de um checksum ou de validação estrutural.
