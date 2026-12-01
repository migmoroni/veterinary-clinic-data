# Fase 08 — Protocolos Clínicos Reutilizáveis

Dependências: fases 03–07.

## Especificação

Definir protocolo como conhecimento reutilizável com passos ordenados,
aplicabilidade, parâmetros temporais e fontes. Dados de aplicação realizada em
um paciente e execução automática de conduta não pertencem a esta fonte.

Confirmar o significado dos campos temporais presentes nos registros antes de
definir sua representação. Em particular, valor/unidade associados a uma dose
não autorizam inferir intervalo, duração de proteção, validade ou reforço. Se a
evidência do acervo não resolve a semântica, registrar a pergunta e aplicar o
Stop & Ask; não completar por interpretação clínica própria.

## Contrato/Schema

- Identidade e nome do protocolo, tipo, população aplicável, referências tipadas
  para produtos, substâncias ou condições conforme seu papel.
- Passos com identidade estável no protocolo e ordem; referências a passos
  usam o escopo declarado. Mudar posição não troca identidade.
- Campos distintos para idade, intervalo, duração e repetição quando aplicáveis;
  calendário não se confunde com unidade física de tempo. Quantidades clínicas
  precisam de contexto e unidade, sem fórmulas livres executáveis.
- Fontes e requisitos de revisão/publicação. Não tornar um exemplo sintético
  apto a uso clínico só porque passa na validação estrutural.
- Pasta com nome legível, manifesto identificável e documentos/mídia opcionais
  seguindo o contrato editorial comum.

## Teste

Fixtures sintéticas para passos reordenados, intervalo explícito, condição de
início, reforço e informação parcial em autoria. Recusar passos duplicados,
referência fora do escopo, parâmetros contraditórios, unidade ausente,
calendário tratado como dias fixos, alvo de tipo incorreto e publicação sem
requisitos editoriais definidos.

## Implementação Mínima

Criar schema, verificações específicas, modelos e exemplos sem dados clínicos
inventados. Documentar a semântica confirmada e as referências ao catálogo.
Não criar engine de agendamento ou prescrição, nem alterar prontuários do app.

## Quality Gate — Árbitro Cego

```bash
mise run schemas:check
mise run check:protocols
mise run check
```

Todos retornam 0. Há registro da decisão semântica para os campos temporais;
schema permissivo ou campo genérico de observação não substitui essa decisão.
Testes comprovam identidade dos passos e distinção entre tipos de tempo.

## Handoff

Registrar evidências em [state.md](state.md). Próxima fase:
[09 — Reforma do acervo](09-corpus-reform.md).
