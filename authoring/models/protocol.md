# Roteiro De Autoria De Um Protocolo

O protocolo é um template de `clinical`. O app materializa seu conteúdo no banco
privado, com identidade e estrutura próprias. A edição da instância depende do
fluxo do app; mudanças no molde não alteram os registros já criados.

1. Criar identidade própria, nome localizado e tipo no manifesto da pasta.
2. Informar a população e opções por referências tipadas, cada qual com sua fonte.
3. Escrever `steps` na ordem pretendida, com IDs estáveis e nomes por idioma.
4. Em cada transição, informar o período em `intervalToNext` no item de origem.
5. Declarar `ending`: parada, ou retorno explícito a uma etapa com modo de repetição.
6. Informar o início, fontes e revisão antes da publicação.

Não deduzir dose de um rótulo como “1ª”, duração de proteção do intervalo ou
repetição do prazo final. Quantidades administradas, quando informadas, exigem
alvo, unidade e fonte; a publicação exige via. Não copiar quantidades de embalagem.

Markdown e mídia são opcionais. Quando usados, seguem o
[contrato editorial](../../docs/editorial-contract.md). O contrato completo está
em [protocols-contract.md](../../docs/protocols-contract.md), com
[modelos sintéticos](../examples/protocols/README.md).
