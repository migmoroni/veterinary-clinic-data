# Pacote Do Validador De Knowledge

O motor de validação é `vet-knowledge`, importado como `vet_knowledge`. Código
e schemas pertencem a este repositório. A autoria executa essa implementação
sobre um editorial combinado com `knowledge-taxonomies/`. Este documento
descreve o validador 0.1.0 entregue. Sua expansão para captura/DuckDB/SQLite
segue o [plano do produtor](plans/knowledge-producer/README.md); o hub recebe
artefatos prontos, conforme o [contrato de entrega](knowledge-artifact-contract.md).

O código instalável, a API e a CLI estão em `src/vet_knowledge/`. Os testes usam
um wheel regular, sem importar o checkout. A entrega versionada do pacote tem
aceite separado na fase 03 do [plano](plans/knowledge-validator/README.md).

## Código E Recursos

O wheel contém `vet_knowledge/**/*.py`, `py.typed`, `_build.json`, os recursos
`contracts/knowledge/**/*.json`, `contracts/validation/**/*.json` e os metadados
PEP 427, incluindo a licença MIT de [LICENSE.md](../LICENSE.md). A versão inicial
é **0.1.0**, o protocolo é **1** e o runtime certificado é CPython **3.14.10** /
Linux x86_64. `Requires-Python` é `>=3.14,<3.15`; não há prova de outras plataformas.
O wheel do nosso código é puro Python; as dependências podem conter código nativo.

O pacote não contém acervos, exemplos, testes, imagens, Markdown editorial,
DuckDB, SQL de projeção, ferramentas de desenvolvimento, `.git` ou segredos.
Os metadados não usam o README inteiro do repositório como descrição do pacote.
Não há importação de código, schema, plugin ou módulo da composição recebida.

Usar `importlib.resources.files("vet_knowledge")` para obter os recursos
instalados; `as_file`/`ExitStack` mantém sua vida útil quando um consumidor precisa
de caminhos. As referências de schemas resolvem somente no registro desses
recursos. Não localizar o checkout subindo `__file__`, usando cwd ou `PYTHONPATH`.
O recurso ausente ou inválido é falha interna, antes de ler a composição.

`knowledge-taxonomies/_standards/sections.json` é dado da composição. O schema e
os mínimos por perfil estão no pacote; alterar validamente esse registro não
exige rebuild. `authoring/field-labels.json`, SQL, budgets e corpus também não
integram a identidade normativa do motor.

## API Python

A API pública está em `vet_knowledge.api`; identidade e descrição estão em
`vet_knowledge.identity`. As declarações abaixo resumem essas interfaces. Os dataclasses
são imutáveis; não há estado global de uma validação anterior. As estruturas de
retorno possuem `to_dict()` com os nomes dos schemas JSON, sem `Any`.

```python
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

type Locale = Literal["pt-BR", "pt-PT", "gn-PY", "en-US", "es-ES", "fr-FR"]

@dataclass(frozen=True)
class AuthoringRequest:
    root: Path

@dataclass(frozen=True)
class PublicationRequest:
    root: Path
    ids: tuple[str, ...]
    locale: Locale

type ValidationRequest = AuthoringRequest | PublicationRequest
type MediaSink = Callable[[MediaFact], None]

def installed_identity() -> Identity: ...
def describe() -> Description: ...
def validate(
    request: ValidationRequest,
    *,
    expected_identity: Identity | None = None,
    media_sink: MediaSink | None = None,
) -> ValidationResult: ...
```

`Identity` possui exatamente os campos do
[schema](../src/vet_knowledge/contracts/validation/identity.schema.json), em
snake_case no Python. `Description` contém identidade e a tupla de bindings
`ProfileVersion(profile: str, schema_version: int)` do registro instalado.
`ValidationResult` contém identidade e `Report`; seu status é calculado pelos
diagnósticos, sem permitir que o chamador informe um sucesso incoerente.
`Report` contém `mode`, `entities`, `selected`, `diagnostics` e `truncated`.
`Diagnostic` preserva `code`, `file`, `pointer`, `message`, `line`, `column` e
`related_id`; campos opcionais ausentes não são serializados como null.
`MediaFact` é o dataclass tipado do
[schema de inventário](../src/vet_knowledge/contracts/validation/media-fact.schema.json),
incluindo `locale` opcional da variante, serializado como null quando não localizado.

Uma única função aplica leitura, schemas, índices, relações, documentos, mídia e
requisitos de publicação. API e CLI chamam essa função. `InvocationError` carrega
um diagnóstico de pedido inválido; `IdentityMismatch` carrega a identidade
instalada e um diagnóstico `identity.mismatch`. Não converter essas exceções em
fonte inválida. Exceções internas permanecem distintas; a CLI as sanitiza.
Falha de um sink confiável é falha operacional, nunca sucesso parcial.

Não oferecer parâmetros públicos para substituir regras, schemas ou catálogo.
Testes unitários podem construir catálogos sintéticos através de interfaces
internas explícitas; isso não fica selecionável por CLI ou requisição operacional.
As ferramentas de prova podem usar os módulos tipados internos de inspeção;
seu fluxo continua lendo os JSON originais diretamente no DuckDB.

## CLI E Chamada Supervisionada

O entrypoint é `python -m vet_knowledge`, com três comandos:

```text
validate --root PATH [--mode authoring|publication]
         [--id ID ... | --ids-file PATH] [--locale LOCALE]
         [--media-inventory PATH]
request [--output-root PATH]
describe
```

`validate` aceita caminhos relativos do operador, normalizados com `absolute()`,
sem resolver symlinks para aceitá-los. Seu default é `knowledge/` em autoria.
`--ids-file` recebe um array JSON limitado de IDs, sem juntar seleções grandes
em argv. Sua sintaxe e limites são os mesmos de `ids` no pedido operacional.
Não aceita simultaneamente `--id` e `--ids-file`. IDs e locale só são permitidos
em publicação, ambos obrigatórios nesse modo. Não adicionar opções de catálogo,
schema, plugin ou execução de código externo.

`request` lê exatamente um objeto JSON UTF-8 de stdin até EOF, sem linhas de log
misturadas. Rejeita bytes extras, chaves duplicadas, números não finitos, BOM,
Unicode inválido e profundidade superior a 16. Valida o
[request.schema.json](../src/vet_knowledge/contracts/validation/request.schema.json)
antes de abrir os dados. `action: describe` não recebe caminhos ou opções de
validação; `action: validate` exige `expectedIdentity` completa. O worker obtém
essa identidade da entrega previamente aprovada. Não aceitar a descrição de uma
instalação desconhecida como autorização para usá-la.

```json
{
  "protocolVersion": 1,
  "action": "validate",
  "root": "/srv/source/knowledge-test",
  "mode": "publication",
  "ids": ["canis-lupus-familiaris"],
  "locale": "pt-BR",
  "expectedIdentity": {
    "distribution": "vet-knowledge",
    "packageVersion": "0.1.0",
    "protocolVersion": 1,
    "validationContractDigest": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "sourceTreeDigest": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
    "sourceState": "clean",
    "sourceCommit": "cccccccccccccccccccccccccccccccccccccccc"
  }
}
```

Esses hashes são exemplos de formato, não identificam uma entrega existente.
O protocolo confere a identidade completa antes de qualquer leitura da fonte.
A raiz absoluta termina em `knowledge` ou `knowledge-test`; a composição inclui
somente essa raiz e a irmã `knowledge-taxonomies`. A outra editorial não é lida.
O operador define a raiz confiável; a composição não fornece código ou paths de instalação.
Raiz ausente, symlink ou referência inválida da composição produz fonte inválida.

## Resultado E Limites

Stdout contém um único JSON conforme
[response.schema.json](../src/vet_knowledge/contracts/validation/response.schema.json)
e um LF. `described` inclui identidade e perfis; `valid`/`invalid` incluem
identidade e report. Falhas de invocação, identidade ou processo contêm um único
`error` e identidade, que pode ser null se o pacote não puder inicializar.
`identity_mismatch` sempre informa a identidade instalada.

| Exit code | Status | Significado |
| --- | --- | --- |
| 0 | `valid`, `described` | Validação completa aprovada ou descrição obtida |
| 1 | `invalid` | Fonte viola suas regras ou excede limites da fonte |
| 2 | `invocation_error` | JSON/opções/transporte/destino inválidos |
| 3 | `internal_error` | Recurso instalado, execução ou escrita operacional falhou |
| 4 | `identity_mismatch` | Motor instalado difere da identidade esperada |

Processo interrompido, saída ausente, saída inválida ou status/code divergentes
nunca comprovam validade. O supervisor registra timeout, cancelamento, RSS e
excesso de saída como falhas de processo, sem inventar um resultado do motor.
Não imprimir stack traces, segredos, caminhos absolutos ou conteúdo da fonte nos
erros internos. O stderr é técnico e limitado; stdout não recebe progresso.

Os limites verificáveis estão em
[protocol.json](../src/vet_knowledge/contracts/validation/protocol.json), validado
por seu [schema](../src/vet_knowledge/contracts/validation/protocol.schema.json):

| Item | Limite |
| --- | --- |
| stdin / stdout / stderr | 32 MiB / 64 MiB / 64 KiB |
| Seleção | 100.000 IDs distintos de até 200 caracteres ASCII |
| Profundidade do pedido | 16 níveis |
| Diagnósticos | 1.000 + marcador explícito de excesso |
| Arquivo / JSON Pointer / mensagem de diagnóstico | 4.096 / 4.096 / 1.000 caracteres |
| Inventário técnico | 512 MiB, 500.000 linhas, 128 KiB por linha |
| Supervisão da validação | 1.800 s, 1.536 MiB RSS, 5 s de graça para término |

O timeout e o RSS são responsabilidade do supervisor, tanto no gate de escala
quanto na execução do produtor; não confundir com os 512 MiB de memória do DuckDB.
O produtor completo fecha seu próprio budget em P01/P05, medindo todos os processos.
São coerentes com os budgets de [escala](../tests/scale/budget.json). O pacote
aplica os limites de leitura, serialização e inventário; o supervisor também limita
o transporte enquanto o processo roda e encerra seu grupo ao cancelar/estourar.

O pedido compacto com 100.000 IDs ASCII de 200 caracteres ocupa aproximadamente
20,3 MB e cabe em stdin; escapes ou whitespace excessivos ainda podem excedê-lo.
O leitor lê no máximo o limite + 1 byte antes de recusar excesso. A saída compacta
usa `ensure_ascii=True`, `allow_nan=False`: os limites dos campos permitem até
seis bytes por caractere escapado sem exceder os 64 MiB para 1.001 diagnósticos.
Os limites do protocolo de validação são próprios e explícitos.

`file` é relativo ao pai das duas raízes, incluindo `knowledge/`,
`knowledge-test/` ou `knowledge-taxonomies/`; `.` representa erro global ou do
processo. `pointer` segue RFC 6901; linha/coluna são base 1, e coluna exige linha.
Não usar paths do checkout de código nos diagnósticos da composição.

O motor conserva até 1.000 diagnósticos, depois acrescenta
`limit.diagnostics`, define `truncated: true` e retorna `invalid`. Se uma localização
ou mensagem não couber nos limites, não cortá-la silenciosamente: substituir por
`limit.diagnostic`, marcar truncamento e acrescentar o mesmo marcador de excesso.
O marcador é único e final. `valid` exige lista vazia e `truncated: false`.

## Inventários Técnicos

`--media-inventory` é um destino explícito do operador. Na chamada por stdin,
`mediaInventory` é apenas um filename `.jsonl`; o supervisor fornece o diretório
confiável em `request --output-root PATH`. Recusar filename sem diretório
configurado, destino que seja diretório/symlink ou qualquer destino dentro
de uma das três raízes autorais. O diretório operacional é externo à composição.

Escrever cada fato conforme seu schema, uma linha por ocorrência de variante,
preservando as informações de proprietário e recurso. É permitido repetir um
arquivo usado por recursos diferentes. Não transportar o inventário em stdout.
Usar arquivo temporário exclusivo, limites em fluxo, flush/fsync e publicação
atômica, permitindo atualizar um arquivo operacional regular. Fonte inválida ou falha remove
somente o temporário criado por essa invocação. A função Python emite cada fato
ao sink confiável; o chamador é responsável pela transação de seu destino.

Inventário é evidência técnica de mídia e hashes. Ele não contém um corpus
normalizado para servir de entrada ao DuckDB e não escreve nas raízes autorais.

## Identidade E Proveniência

`installed_identity()` lê metadados instalados e `_build.json`, verifica o digest
dos recursos e o inventário de código gerado no build. Não depende de Git no
destino. `_build.json` contém somente metadados de código/build, sem os dados.

| Campo | Identifica |
| --- | --- |
| `packageVersion` | Release da implementação; alteração de regra exige nova versão |
| `protocolVersion` | Formato da chamada, resultado e limites do processo |
| `validationContractDigest` | Recursos normativos incluídos no pacote |
| `sourceTreeDigest` | Entradas exatas de código, contratos e configuração do wheel |
| `sourceCommit`, `sourceState` | Commit íntegro ou ensaio explicitamente modificado |
| `wheel.sha256`, no descritor externo | Bytes do wheel distribuído |
| `schemaVersion`, em cada entidade/perfil | Versão do schema de autoria |
| Digest da revisão, no produtor | Conteúdo capturado da composição |

O digest normativo inclui todos os `.json` sob `contracts/knowledge/` e
`contracts/validation/`, incluindo registros e `standards.lock.json`. Os caminhos
são relativos a `vet_knowledge`, POSIX, ordenados por bytes UTF-8. Começar com
`b"vet-knowledge.contracts.v1\n"`; para cada arquivo acrescentar
`path.encode("utf-8") + b"\0" + sha256(bytes).hexdigest().encode("ascii") + b"\n"`;
o SHA-256 dessa sequência é `validationContractDigest`. Não normalizar JSON.
Todos os refs são locais e devem resolver antes de aceitar uma identidade.

`sourceTreeDigest` usa o mesmo enquadramento com prefixo
`b"vet-knowledge.source.v1\n"`, sobre `pyproject.toml`, `LICENSE.md`,
`requirements.txt`, `requirements-build.txt` e todos os `.py`, `.json` e `py.typed`
de `src/vet_knowledge/`, com caminhos relativos à raiz do projeto. Exclui
`_build.json`, caches e bytecode gerados. O inventário registra bytes/hash de cada
entrada; o build empacota o snapshot dessas entradas, sem alterar o checkout.

Entrega oficial exige `sourceState: clean`, commit completo e snapshot do código
correspondente. O build do diretório de trabalho com alterações produz `sourceState: modified`
e `sourceCommit: null`. Com `--commit SHA`, o build lê somente as entradas desse
commit por Git archive e registra a proveniência limpa do snapshot empacotado.
O diretório de trabalho permanece intacto.
O SHA do wheel fica fora dele, evitando autorreferência. A conferência do arquivo
distribuído pertence ao instalador; o digest interno não substitui esse controle.

O [descritor](../src/vet_knowledge/contracts/validation/delivery.schema.json)
registra identidade, ambiente, epoch, wheel, inventário dos seus membros,
dependências com versões/hashes, lock de runtime e corpus de conformidade separado.
Paths são relativos à pasta da entrega, sem escapes/symlinks. O gate compara
nomes únicos, wheel tags, conteúdo, identidade e hashes reais, além do schema.
Schemas não provam relações entre valores como igualdade de hashes/inventários;
essas provas pertencem à implementação e aos testes das fases 02/03.

Editar JSON, traduções, documentos, mídia ou registro de seções não modifica a
versão ou o digest do motor. Alterar uma regra Python exige outra versão e muda
`sourceTreeDigest`, mesmo com digest normativo idêntico. Alterar contratos também
muda o digest normativo. Nunca comparar o fingerprint de leitura/handoff ao digest
do validador: aquele inclui SQL, budgets, labels e o registro concreto de seções.

## Build E Preparação

Backend escolhido: **flit_core 4.2.0**, mantido em
[pypa/flit](https://github.com/pypa/flit), licença BSD-3-Clause. Sua
[distribuição oficial](https://pypi.org/project/flit-core/4.2.0/) e
[metadados](https://pypi.org/pypi/flit-core/4.2.0/json) declaram Python >=3.8,
nenhuma dependência externa obrigatória e nenhuma retirada ou vulnerabilidade
listada pelo PyPI na consulta de 2026-12-04. Isso não é uma auditoria do código
nem verificação criptográfica de attestations. O projeto publica proveniência.

O backend [usa a API PEP 517](https://flit.pypa.io/en/stable/pyproject_toml.html).
Nosso build usa o `pip wheel` já disponível, sem introduzir outro frontend.
A [documentação de pip](https://pip.pypa.io/en/stable/cli/pip_wheel/) permite
desativar isolamento e downloads quando o backend já está preparado. A
[reprodutibilidade do Flit](https://flit.pypa.io/en/stable/reproducible.html)
usa `SOURCE_DATE_EPOCH`; a fase 03 prova a igualdade dos dois builds.

O wheel `flit_core-4.2.0-py3-none-any.whl` tem SHA-256
`2bee22dc8ba89c2e35b4e1ad575e596aac945c85672dd8f3cad21b629036e044`, fixado em
[requirements-build.txt](../requirements-build.txt). Esse lock é separado do
runtime e do ambiente `.venv` dos gates. O backend não entra no wheel de runtime.
Sua licença inclui o parser tomli vendorizado sob MIT, desnecessário ao Python
3.14, mas presente na distribuição do backend.

A preparação proposta exige autorização explícita antes de instalar:

```sh
mise exec -- python -m venv .work/validator-build
.work/validator-build/bin/python -m pip --isolated install --index-url https://pypi.org/simple --only-binary=:all: --require-hashes --no-deps -r requirements-build.txt
```

O `pyproject.toml` declara `[build-system]` com `requires = ["flit_core==4.2.0"]` e
`build-backend = "flit_core.buildapi"`, metadados estáticos, pacote `src/`, versão
única no `pyproject.toml`, descrição restrita e licença. As dependências diretas
são jsonschema 4.26.0, referencing 0.37.0 e markdown-it-py 4.3.0. Seus requisitos
transitivos permanecem fixados com hashes em [requirements.txt](../requirements.txt).

Com o backend previamente instalado, o build do snapshot executa:

```sh
SOURCE_DATE_EPOCH=1796342400 .work/validator-build/bin/python -m pip --isolated wheel --no-index --no-deps --no-build-isolation --check-build-dependencies --wheel-dir .work/dist SNAPSHOT
```

O epoch de uma entrega limpa é o timestamp do commit; `1796342400` é um exemplo
fixo para ensaios. `mise run package:build` prepara snapshot/metadata,
chama o backend padrão e verifica artefatos. Não reimplementa wheel/sdist.
Preparação ou instalação do pacote e de suas dependências são comandos separados
e autorizados; os gates não instalam. Aceite usa wheel regular num ambiente limpo
sem editable, `PYTHONPATH`, checkout importável ou rede. Uma dependência ausente
bloqueia a prova correspondente, não a transforma em aprovação.

## Entrega Local E Conformidade

O [gate da fase 03](plans/knowledge-validator/03-release-and-handoff.md) usa
`tools.distribution`. `package:delivery` prepara um diretório novo; `--destination`
permite escolher seu caminho. Não instala pacotes. A entrega padrão é
`.work/package/delivery/`, com `delivery.json`, `runtime.txt`, `wheels/` e
`conformance.zip`. A pasta contém um wheel próprio e oito wheels de terceiros.
Artefatos de código e conformidade têm limite de 64 MiB cada; esse limite não
se aplica aos acervos lidos pelo motor.

A entrega aprovada tem código do commit
`50d6d088ac6c1011408ad86845b8beaca90f1c64`, wheel de 106.548 bytes e SHA-256
`748b0a664a46703b5df1a510368f16185cc46841766bd34e14b010ebcd08201a`.
O descritor fixa identidade, dependências, hashes, inventário e ambiente.
O [aceite da entrega](plans/knowledge-validator/validation-03.md) registra os gates
do motor; o [aceite da licença](plans/knowledge-validator/validation-license.md)
registra os artefatos atuais, reprodução e instalações verificadas.
O produtor completo tem seus próprios gates. Sua imagem registra a identidade
aprovada e o hash do artefato instalado, preparado antes da execução.
A fonte sincronizada não fornece código para instalação ou execução.

Com ferramentas já preparadas, os builds do snapshot explícito são offline:

```bash
mise run package:build -- --commit 50d6d088ac6c1011408ad86845b8beaca90f1c64
mise run package:reproduce -- --commit 50d6d088ac6c1011408ad86845b8beaca90f1c64
mise run package:delivery
mise run check:distribution
```

Construir não instala o wheel: preparar explicitamente as instalações
correspondentes antes dos gates. `package:reproduce` cria dois builds em
`repro-a/` e `repro-b/`, verifica igualdade e registra a evidência; preserva o
wheel canônico e o checkout. Alterar uma regra invalida o artefato preparado.
O verificador compara o código ao commit indicado e os dois arquivos de wheel
reais ao SHA da entrega, incluindo tags/metadata e dependências fixadas.

Os wheels de terceiros vêm do lock revisado. Sua obtenção é um preparo explícito,
após o checkpoint aplicável, usando `pip download --require-hashes --no-deps
--only-binary=:all:`; o build e os gates usam os arquivos locais sem rede.
Na instalação de uma entrega, a partir de sua pasta e com o Python de destino:

```bash
python -m pip --isolated install --no-index --find-links wheels --only-binary=:all: --require-hashes --no-deps -r runtime.txt
```

Os gates reutilizam `.work/validator-acceptance/`, já preparado com esses mesmos
wheels. Conferem versões, origem regular e todos os arquivos de runtime contra
os nove wheels; o RECORD reescrito pelo pip e o bytecode gerado não substituem
os arquivos originais. A reutilização não requer instalação adicional.

O [corpus separado](../tests/contracts/validator-conformance.schema.json) cobre
13 perfis, seis locales e erros de JSON, versão, referência e código indevido na
fonte. O runner copiado para fora do checkout compara reports completos, exit
codes e identidade nas interfaces API, CLI por argumentos e CLI por stdin.
O corpus não entra no wheel nem serve de entrada ao produtor DuckDB.

## Inventário De Extração

O inventário completo dos módulos, consumidores e provas está em
[validator-inventory.md](validator-inventory.md). A suíte preserva as expectativas
dos 579 testes de domínio e acrescenta provas do protocolo e do pacote instalado. Não manter
reexports dos módulos removidos nem um segundo catálogo autoral fora do pacote.

Próxima execução: [P01 do produtor](plans/knowledge-producer/01-producer-contract.md).
O contrato do acervo está em [knowledge-source-contract.md](knowledge-source-contract.md).
O [mapa da fase 02](../../veterinary-clinic/docs/plans/knowledge-server/phase-02-review.md)
define o aproveitamento das provas e a retirada da dependência autoral no hub.
