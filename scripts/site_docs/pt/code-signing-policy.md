# Política de assinatura de código

**Situação: o instalador ainda não está assinado para Windows.** O TT HostKit está se preparando para pedir à
SignPath Foundation a assinatura de código gratuita para projetos de código aberto. Até que o pedido seja aceito,
o `TTHostKit-Setup.exe` não é assinado, o Windows mostra o aviso "Windows protected your PC" e
cada versão publica checksums SHA-256 para que um download possa ser verificado.

**A cópia da Microsoft Store é assinada.** Desde a versão 2.2.4, cada versão também gera um pacote da Microsoft Store (MSIX) a partir do mesmo código-fonte. A Store assina esse pacote, então uma cópia instalada pela Store abre sem o aviso. O instalador no GitHub não mudou e continua sem assinatura.

Além disso, desde a versão 2.2.0 o app verifica as próprias atualizações: a lista de checksums da versão é
assinada com uma chave que pertence a este projeto, e o app recusa uma atualização cuja lista não esteja
assinada com ela. Isso não é um certificado de assinatura de código do Windows e não remove o aviso.
Veja [A chave de atualização do próprio projeto](#the-projects-own-update-key).

Quando o projeto for aceito, as versões terão esta declaração:

> Free code signing provided by SignPath.io, certificate by SignPath Foundation

O certificado pertence à SignPath Foundation, então o Windows mostrará **SignPath Foundation**
como o editor do instalador.

## O que é assinado

Apenas o `TTHostKit-Setup.exe`, o instalador, gerado a partir do código-fonte em
[tthostkit/tthostkit](https://github.com/tthostkit/tthostkit). Ele contém os arquivos do próprio projeto e
nada de terceiros; a lista completa está nos
[avisos de terceiros](https://github.com/tthostkit/tthostkit/blob/main/THIRD-PARTY-NOTICES.md).

## A chave de atualização do próprio projeto

O `SHA256SUMS.txt`, a lista de checksums dos arquivos Windows de uma versão, é assinado durante a build
com uma chave Ed25519. A assinatura é publicada ao lado dele como `SHA256SUMS.txt.sig`. A metade
privada é um segredo do repositório do GitHub, usada apenas pela build; a metade pública está no app
(`tthostkit/update_key.py`). Antes de instalar uma atualização, o app verifica a assinatura da
lista, depois o download em relação à lista, e não instala nada se uma das duas verificações falhar.

Desde a versão 2.2.0, a lista de checksums dos arquivos do Mac (`SHA256SUMS-mac-*.txt`) é assinada da
mesma forma, com a assinatura ao lado. Nada verifica essa assinatura por você: ela existe para
quem quiser conferir um download do Mac manualmente.

O que isto não cobre: o instalador que uma pessoa baixa manualmente, as linhas de instalação do Windows e do Mac
(elas verificam apenas o checksum) e um git clone. Também não protege contra alguém que
tenha tomado o controle do próprio repositório.

## Como uma versão é gerada

1. Uma tag de versão (por exemplo `v2.0.4`) é enviada ao repositório.
2. O GitHub Actions executa o [`build-installer.yml`](https://github.com/tthostkit/tthostkit/blob/main/.github/workflows/build-installer.yml)
   em um runner Windows hospedado pelo GitHub. Nada é gerado em um computador pessoal.
3. A build compacta os arquivos que o git acompanha e compila o instalador. Depois instala o resultado
   em uma pasta temporária, executa lá os testes do app e o desinstala.
4. Após a aceitação, a mesma execução enviará o instalador à SignPath. Cada solicitação de assinatura é
   aprovada manualmente para cada versão, e a SignPath verifica se o arquivo veio desta build
   deste repositório.
5. A mesma execução anexa o instalador, o zip, os checksums SHA-256 deles, a assinatura dessa
   lista e os scripts de instalação a uma versão rascunho do GitHub para a tag. O único passo feito por uma pessoa é ler esse rascunho e publicá-lo;
   nenhum arquivo é baixado e enviado de novo manualmente.

## Funções da equipe

| Função | Quem |
|---|---|
| Committers e revisores | [Proprietários da organização TTHostKit](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |
| Aprovadores | [Proprietários da organização TTHostKit](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |

O projeto tem um único mantenedor, KIT ([@kit.surii](https://www.tiktok.com/@kit.surii)), que escreve
o código, revisa toda contribuição de qualquer outra pessoa antes de ela ser integrada e aprova cada
solicitação de assinatura. Todos com acesso usam login com autenticação multifator no GitHub e na SignPath.

## Política de privacidade

O TT HostKit não tem conta nem servidor próprio e não envia telemetria, análises nem relatórios de falha
a ninguém. O que ele salva fica no PC do usuário.

Para funcionar, ele se conecta ao seguinte, e a nada mais:

- **TikTok**, para verificar as contas que o usuário adicionou, reproduzir e gravar lives e ler o chat da live.
- **Um serviço de assinatura (Euler Stream)** usado pela biblioteca de código aberto TikTokLive para abrir a
  conexão com o chat da live. Ele recebe o nome de usuário da live à qual está se conectando.
- **GitHub**, uma vez por dia por padrão, para ver se existe uma versão mais nova; isso pode ser desligado
  em Settings → Updates. Também o índice de pacotes Python (PyPI): quando o app se atualiza e
  uma vez por dia por padrão para manter as ferramentas de download atualizadas, o que pode ser desligado no mesmo lugar.
- **ntfy.sh**, somente se o usuário ligar as notificações no celular. Vem desligado por padrão.
- **Discord ou Telegram**, somente se o usuário configurar alertas para uma equipe com o próprio webhook ou
  bot. Vem desligado por padrão, e apenas o texto dos alertas escolhidos é enviado.

O app do celular, também desligado por padrão, é servido pelo próprio PC do usuário a dispositivos da rede
do próprio usuário e não envia nada à internet.

A declaração completa está na [página de privacidade](https://tthostkit.github.io/privacy.html), e o
instalador aponta para ela antes de instalar qualquer coisa.

## Instalar e remover

O instalador diz o que vai adicionar (atalhos e iniciar com o Windows, cada um com a própria caixa de seleção)
antes de fazer qualquer coisa, não exige direitos de administrador e registra um desinstalador
em Windows Settings → Apps. Desinstalar mantém as gravações, os dados e as configurações do usuário.

## Relatar um problema

Se você acredita que um arquivo assinado para este projeto viola as regras da SignPath, escreva para
support@signpath.io. Para qualquer outro assunto, [abra um issue](https://github.com/tthostkit/tthostkit/issues).
