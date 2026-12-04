# Exemplo Editorial Sintético

`knowledge/` tem uma organização com seis documentos sintéticos e quatro recursos
locais pequenos: imagem, áudio, cabeçalho de vídeo e documento. Arquivos binários
são fixtures estruturais; não demonstram reprodução ou qualidade audiovisual.
Rótulos dos seis locales são identificados como sintéticos, sem simular traduções
revisadas de conhecimento clínico. A licença declarada é um marcador de teste.

Validar autoria:

```bash
mise run knowledge:check -- --root authoring/examples/editorial/knowledge --mode authoring
```

Validar seleção por locale:

```bash
mise run knowledge:check -- --root authoring/examples/editorial/knowledge --mode publication --id example-entity --locale pt-BR
```

O [contrato editorial](../../../docs/editorial-contract.md) define autoria real,
revisão, fontes, direitos, variantes e os limites da inspeção de formatos.
Para iniciar uma entidade real, gere IDs novos e informe seus próprios metadados.

Cada exemplo completo usa um par de pastas irmãs: `knowledge/` para objetos
e `knowledge-taxonomies/` para classificações e registro de seções. Valide
com `--root <exemplo>/knowledge`; mantenha o par ao copiar um exemplo.
