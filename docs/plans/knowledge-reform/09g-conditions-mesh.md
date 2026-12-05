# Fase 09g — Condições E Taxonomia MeSH

Status: concluída. [Gates e evidências](validation-09g.md) aprovados.

## Invariantes E Fronteiras

- Fonte compartilhada: `knowledge-taxonomies/biomedical/conditions/taxonomies/mesh`.
  Objetos permanecem no editorial selecionado; cada conceito tem uma pasta e página.
- `knowledge.mesh-concept` é o perfil único MeSH nos domínios conditions e substance.
  Um código MeSH ocupa uma entidade global, mesmo quando pertence aos dois domínios.
  Edição única 2026; fonte NLM e termos de redistribuição explícitos.
- Relações `broaderIds` preservam múltiplos pais; pasta e treeNumber não são IDs.
  Não se deduz is_a ou equivalência clínica de uma relação de indexação.
- `meshClassifications` contém vínculos classifiedAs com fonte. Correspondências
  exact/close/broader/narrower/related continuam em externalMatches, com edição.
- Autoria admite ausência de classificação e documentos pendentes. Publicação
  exige documento revisado no locale, descrição com fonte e dependências escolhidas.
- Não há tipos exclusivos, aliases de APIs removidas, conversores, migrations,
  downloads no validador, corpus intermediário ou nova biblioteca.
- O trabalho termina no contrato dos dados. O produtor usa esse contrato
  para gerar pacotes; o hub recebe seus resultados por uma fronteira própria.

## Sequência E Gates

1. Especificar [contrato MeSH de condições](../../conditions-taxonomy.md) e ADR 018.
2. Validar schemas com `mise run schemas:check`.
3. Criar provas negativas/positivas e registrar falhas antes da implementação.
4. Implementar relações, fonte oficial, autoria, exemplos e consumidores atuais.
5. Rodar `.venv/bin/python -m tools.testing --pattern test_condition_taxonomy.py`,
   `.venv/bin/python -m tools.gates`, autoria/publicação dos dois editoriais e
   auditoria independente contra o arquivo NLM fixado por SHA-256.
6. Aplicar validate-workspace; atualizar state e relatório somente após os gates.

## Recorte E Auditoria

MeSH 2026: C22, C23, C25 e C26 completos; os dois primeiros níveis de C;
conceitos selecionados de comportamento e estados fisiológicos; fechamento por
pais em C/F/G. O conceito também presente em substance é reutilizado, preservando
seus pais D. Nenhuma seleção declara aplicabilidade veterinária automaticamente.
O contrato detalha os descritores-semente e a evidência deve medir conceitos,
relações, múltiplos pais, páginas e ausência de duplicação entre domínios.
