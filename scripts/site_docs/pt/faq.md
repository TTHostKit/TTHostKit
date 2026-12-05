# FAQ: como faço…?

Respostas curtas, agrupadas pelo que você quer fazer. Cada uma diz onde clicar.

Três coisas funcionam quase em todo lugar e vale aprender primeiro:

1. **A seta e os três pontos** no fim de uma linha: a seta abre a linha, os pontos abrem o menu dela. Um clique com o botão direito abre o mesmo menu.
2. **Ctrl+K** vai a qualquer conta, espectador, seguidor, página ou ação digitando algumas letras.
3. **Passe o mouse** sobre qualquer botão ou configuração para ver uma dica de uma linha.

## Contents

1. [Primeiros passos](#1-getting-set-up)
2. [Contas](#2-accounts)
3. [Alertas](#3-alerts)
4. [Assistir a uma live](#4-watching-a-live)
5. [Gravação](#5-recording)
6. [Batalhas e jogos](#6-battles-and-games)
7. [Rever uma live passada](#7-replaying-a-past-live)
8. [Pessoas: presenteadores, espectadores e seguidores](#8-people-gifters-viewers-and-followers)
9. [Números para apresentadores](#9-numbers-for-hosts)
10. [Busca](#10-searching)
11. [Posts e stories](#11-posts-and-stories)
12. [Clipes, reels e exportações](#12-clips-reels-and-exports)
13. [Como se locomover](#13-getting-around)
14. [Armazenamento, limpeza e privacidade](#14-storage-clean-up-and-privacy)
15. [Atualizações](#15-updates)
16. [Quando algo dá errado](#16-when-something-is-wrong)
17. [Sobre o app](#17-about-the-app)
18. [Capturar e compartilhar](#18-capturing-and-sharing)
19. [Análises e relatórios](#19-analytics-and-reports)
20. [Ajudantes de live e ferramentas do apresentador](#20-live-helpers-and-host-tools)
21. [Trabalhar em equipe](#21-working-with-a-team)

---

## 1. Primeiros passos

### Como instalo?
O jeito mais fácil: baixe [TTHostKit-Setup.exe](https://github.com/tthostkit/tthostkit/releases/latest/download/TTHostKit-Setup.exe), abra e clique em **Install**. O Windows mostra um aviso azul porque o arquivo não é assinado com um certificado pago: clique em **More info** e depois em **Run anyway**.

Ou cole isto no PowerShell e pressione Enter:

```powershell
irm https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.ps1 | iex
```

Ele instala o app, coloca um ícone na área de trabalho e no menu Iniciar, e o abre. Veja [Primeiros passos](getting-started.md).

### Posso usar em um Mac?
Sim, como uma **beta que ainda não foi testada em um Mac de verdade**. Ela é compilada e testada apenas nas máquinas Mac do GitHub, então relate o que encontrar. Abra o **Terminal**, cole esta linha e pressione Return:

```sh
curl -fsSL https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.sh | sh
```

Ele coloca o TT HostKit na pasta Aplicativos do seu próprio usuário, onde o Launchpad e o Spotlight o encontram. Não pede senha e não instala mais nada. Execute a mesma linha de novo para atualizar. Para remover, acrescente ` -s -- --uninstall` ao fim da linha; suas gravações, dados e configurações são mantidos.

O que é diferente no Mac:

- Ele fica na **barra de menus** no alto da tela, não em uma bandeja.
- Os alertas têm título, texto e som, mas não têm botões nem imagem, e o Mac os lista em "Script Editor". O primeiro alerta pode pedir que você permita notificações.
- A gravação precisa do **ffmpeg**, que não é instalado para você. Com o Homebrew: `brew install ffmpeg`.
- As gravações do próprio app levam apenas o som dos players de live, replay e post.
- Na primeira vez que você grava o app, o Mac pede para deixar o TT HostKit gravar a tela: permita em System Settings → Privacy & Security → Screen Recording e depois inicie a gravação de novo.
- A versão é para Macs Intel. Um Mac com chip Apple a executa pelo Rosetta, que a Apple se oferece para instalar.
- **Start with Windows** se chama **Start at login**.

### Tenho dois ícones "TT HostKit" na área de trabalho, ou o ícone não faz nada. Por quê?
Sua área de trabalho é compartilhada entre seus PCs pelo OneDrive. Um ícone criado em um PC aponta para os arquivos desse PC, então não faz nada no outro. Desde a versão 2.0.6 o instalador deixa em paz o ícone do outro PC e dá a cada PC o seu, chamado **TT HostKit (nome do PC)**. Use o que tem o nome deste PC, ou a entrada do menu Iniciar, que nunca é compartilhada.

### Preciso de uma conta do TikTok?
Não. Tudo funciona em páginas públicas sem login. Entrar é opcional; veja [Como faço login no TikTok?](#how-do-i-sign-in-to-tiktok)

### Como faço para iniciar junto com o Windows?
Settings → General → **Start with Windows**. **Start minimised to tray** decide se a janela abre ou se o app inicia em silêncio na bandeja. Isso funciona também na cópia da Microsoft Store.

### Como mantenho o app rodando quando fecho a janela?
Settings → General → **Close button hides to tray**. Com isso desligado, fechar a janela encerra o app. Para sair pela bandeja, clique com o botão direito no ícone da bandeja e escolha **Quit**.

### Como alterno entre escuro e claro?
Clique em **Light** ou **Dark** na parte de baixo da barra lateral, ou escolha Settings → General → **Theme**.

### Posso usar o app no meu idioma?
Sim, se for um dos 26: inglês, gujarati, nepalês, árabe, bengali, chinês (simplificado), chinês (tradicional), holandês, filipino, francês, alemão, hindi, indonésio, italiano, japonês, coreano, malaio, polonês, português, russo, espanhol, tailandês, turco, ucraniano, urdu e vietnamita. Escolha em um de três lugares:

1. a primeira tela da configuração, na primeira vez que o app inicia;
2. Settings → General → **Language**;
3. clique com o botão direito no ícone da bandeja → **Language**.

O app muda na hora, sem reiniciar, e o app do celular acompanha. Árabe e urdu são exibidos da direita para a esquerda. Datas, números e plurais seguem o idioma. Uma janela que já está aberta sozinha, como um replay ou o co-pilot, mostra o novo idioma quando você a abre de novo. Veja [Idioma](user-guide.md#language) no guia do usuário.

### Como volto para o inglês?
Pressione o botão marcado **English** ao lado da lista Language (Settings → General, ou a primeira tela da configuração). Ele está sempre escrito em inglês, com um globo. Ou clique com o botão direito no ícone da bandeja → **Language** → **English**, a primeira entrada.

### Uma tradução está errada. Como corrijo?
As traduções foram feitas por máquina e ainda não foram lidas por um falante nativo de cada idioma, então correções são bem-vindas. Duas formas:

1. [Abra uma issue](https://github.com/tthostkit/tthostkit/issues) com o idioma, o texto como o app o mostra, onde ele está e o que deveria dizer.
2. Altere você mesmo: cada idioma é um arquivo, `tthostkit/locale/<code>.json`, em que cada texto em inglês tem a tradução ao lado. Corrija o texto e abra um pull request. [O app em outros idiomas](translating.md#8-translating-a-language) traz os passos e as regras, como manter cada `{placeholder}` como está.

### Por que parte do texto continua em inglês?
Algumas coisas ficam em inglês ou como vieram, de propósito:

1. **Chat, nomes, nomes de presentes e títulos de lives** aparecem como o TikTok os envia. O app não traduz o que as pessoas escreveram, e suas próprias notas ficam como você digitou.
2. **Alguns botões do próprio sistema**, como Yes, No e Cancel, ficam em inglês.
3. **Palavras-chave que você digita.** Quando uma configuração pede que você digite uma palavra-chave de uma lista que ela mostra, a palavra-chave é a palavra em inglês mostrada: o app só entende essas.
4. **Os nomes** TT HostKit, TikTok, Discord, Telegram, ntfy e ffmpeg, e nomes de arquivos e pastas.
5. **O site, esta ajuda e o instalador** estão só em inglês.
6. **Entradas antigas.** Um alerta que já está em Activity continua no idioma em que foi escrito.

Se uma frase inteira do próprio app está em inglês enquanto o resto está traduzido, essa tradução está faltando ou foi recusada por estar com defeito: [relate](https://github.com/tthostkit/tthostkit/issues), por favor.

### Como oculto ou fixo a barra lateral?
Clique no alfinete no alto da barra lateral. Desafixada, ela encolhe para ícones e se abre quando você passa o mouse.

### Há configurações demais. Quais importam?
Abra Settings → **Essentials**: as duas dúzias de que a maioria das pessoas precisa, em uma página. Todo o resto está em sua própria seção em **Advanced**. A caixa de busca olha todas as configurações e diz quantas encontrou.

### Como oculto partes do app que nunca uso?
Settings → Essentials → **Show these areas**. Desligue Browse, Analytics, Search, Activity, Recordings ou o co-pilot de live e a área sai do menu. Nada é apagado; ligue de novo quando quiser.

### Como vejo de novo a configuração da primeira execução?
Settings → Essentials → **Run setup again**, no fim da página. Ela altera as mesmas configurações da página Settings.

### O TikTok só funciona para mim por uma VPN. Há algo a configurar?
Conecte a VPN e o app a usa. Se você usa um proxy, informe-o em Settings → Network → **Proxy**. Quando o TikTok não pode ser alcançado, a barra lateral diz **Offline** e as verificações esperam em vez de falhar.

### Como faço login no TikTok?
1. Vá em Settings → **TikTok account** e pressione **Sign in to TikTok**.
2. Entre na página do próprio TikTok, que abre dentro do app. O app nunca vê nem guarda sua senha.
3. Opcional: ligue **Use my sign-in for checks** para que downloads e verificações usem sua sessão.

Saia de novo no mesmo lugar.

---

## 2. Contas

### Como vejo só uma conta em todo lugar?
Escolha-a no seletor de conta no alto de qualquer página, ao lado de Back. Cada página passa a mostrar só essa conta, até você pressionar o **✕** ao lado do seletor ou escolher **All accounts**. Os alertas continuam chegando de todas as contas. Veja [Uma conta, ou todas elas](user-guide.md#one-account-or-all-of-them).

### Como adiciono uma conta para acompanhar?
1. Abra **Accounts** e pressione **Add account**.
2. Cole um @username ou um link de perfil. Você pode colar vários de uma vez.

Só são aceitos nomes de usuário e links de perfil do TikTok. Enquanto você cola, a caixa diz quais contas vai adicionar e quais pedaços não são um nome de usuário. A primeira verificação é silenciosa: os posts existentes são anotados, não anunciados.

### Como mantenho uma conta no topo de todas as listas?
Abra-a e pressione **Pin**, ou clique com o botão direito → **Pin to the top of every list**. As contas fixadas vêm primeiro em toda lista de contas. **Unpin** nos mesmos lugares.

### Como adiciono alguém que vejo em uma lista?
Clique com o botão direito em qualquer lugar (um presenteador, um seguidor, um convidado, um nome do chat) e escolha **Start watching this account**.

### Como paro de acompanhar uma conta?
1. Para pausar, abra a conta e desligue **Monitoring**, ou clique com o botão direito e escolha **Pause monitoring**.
*Alterado na 2.3.1 (5 de dezembro de 2026): a lixeira agora fica em **More** → **Stop watching and remove…** na conta.*

2. Para remover, abra a conta e pressione o ícone da lixeira. A caixa conta os arquivos salvos; marque **Also remove its library** e eles vão para a Lixeira. Uma pasta com gravações marcadas como Keep for ever fica onde está.

### Como verifico uma conta agora?
Abra-a e pressione **Check now**, ou clique com o botão direito e escolha **Check now**. **F5** verifica todas as contas.

### Como dou a uma conta suas próprias configurações?
*Alterado na 2.3.1 (5 de dezembro de 2026): **Overrides** agora fica em **More** na conta, aqui e nas respostas abaixo.*

Abra a conta e pressione **Overrides**. Você pode definir seus próprios horários de verificação, gravação, downloads e alertas. As configurações marcadas como **per account** na página Settings são as que você pode substituir.

### Como vejo o histórico de seguidores de uma conta?
Abra a conta. A aba **Overview** tem o gráfico de seguidores; escolha 24 horas, 7 dias, 30 dias ou tudo.

### Por que uma conta mostra "Issue"?
Abra-a e leia a linha embaixo dos botões. As causas habituais são um nome de usuário errado, uma conta que ficou privada ou foi removida, ou o TikTok limitando as verificações por um tempo. Veja [Quando algo dá errado](#16-when-something-is-wrong).

---

## 3. Alertas

### Como desligo os alertas de uma conta?
Accounts → escolha a conta → **Overrides** → **Notifications** → mude **Alerts on** para Custom e desligue. Essa conta continua aparecendo em Activity; só deixa de gerar pop-ups e alertas no celular.

### Como dou a uma conta seu próprio som de alerta?
Accounts → escolha a conta → **Overrides** → **Notifications**. Mude **Which sound** para Custom e escolha um som do Windows, **My own sound file** (um .wav que você escolhe logo abaixo) ou **No sound**. **Hear its alert**, no alto, toca o som. O som para todos os outros está em Settings → Notifications.

### Como recebo alertas no celular?
1. Instale o app gratuito **ntfy** pela Play Store ou App Store.
2. Em Settings → **Notifications**, escaneie o código QR com o celular e toque em Subscribe.
3. Ligue **ntfy push to phone** e pressione **Send test to phone**.

Se o teste não chegar, veja [Alertas no celular: quando algo dá errado](phone.md#phone-alerts-when-something-is-wrong).

### Posso usar o TT HostKit no celular?
Sim, no seu Wi-Fi de casa. Settings → **Phone app** → ligue **Phone app**, depois aponte a câmera do celular para o código e abra o link. O navegador do celular mostra quem está ao vivo, cada live salva com sua gravação e chat, presenteadores e análises, e pode iniciar uma gravação. Nada é instalado e nada vai para a internet. O guia passo a passo é [TT HostKit no seu celular](phone.md#part-2-the-phone-app).

### O app do celular é um app separado? Posso abri-lo em um tablet ou outro computador?
Ele é um complemento do app no seu PC, não um app separado: o PC acompanha e grava, e o complemento mostra. É uma página web servida pelo seu PC, então qualquer navegador moderno da sua rede doméstica pode abri-la. Um tablet escaneia o código como um celular. Em outro computador, pressione **Copy link** em Settings → Phone app, envie o link para você mesmo e abra-o lá. Veja [Abra em um tablet ou outro computador](phone.md#open-it-on-a-tablet-or-another-computer).

### Como pareio um celular?
1. Settings → **Phone app** → ligue **Phone app**. Se o Firewall do Windows perguntar, permita em redes **Private**.
2. Coloque o celular no mesmo Wi-Fi do PC.
3. Aponte a câmera do celular para o código nessa página e toque no link.

Para colocar na tela inicial: no Chrome toque em **⋮** → **Add to Home screen**; no Safari toque em **Share** → **Add to Home Screen**.

### Meu celular não consegue abrir o app do celular. Por quê?
Quase sempre uma de três coisas: o celular está em dados móveis ou em um Wi-Fi de convidados em vez do Wi-Fi do PC; o Firewall do Windows está bloqueando (permita o **Python** em redes **Private**); ou uma VPN no PC o esconde da sua rede doméstica (ligue o "allow local network access" da VPN). Cada caso, com sua solução, está em [O app do celular: quando algo dá errado](phone.md#the-phone-app-when-something-is-wrong).

### Outra pessoa pode abrir o meu app do celular?
Só com uma chave de pareamento, e só a partir da sua própria rede. Sua própria chave está dentro do código que você escaneia: não compartilhe uma foto dele. Se ela pode ter vazado, pressione **New key** em Settings → Phone app: isso muda só o seu próprio código, então os celulares pareados com ele escaneiam o novo, e as pessoas que você adicionou mantêm seus próprios links. Para deixar um ajudante entrar, não entregue o seu código: [dê a ele um link próprio](#how-do-i-let-a-helper-use-the-phone-app). O app do celular nunca pode apagar nada, e com **Let the phone make changes** desligado ele só pode olhar.

### Como reviso uma live no celular?
No app do celular abra **Replays**, toque em uma live marcada como **Recorded** e pressione play. O chat, os presentes e as batalhas rolam junto com o vídeo; toque em qualquer linha, destaque ou convidado para ir até lá. Gravações salvas como MP4 tocam no celular.

### Como escolho sobre o que ser alertado?
Settings → Notifications tem uma linha para cada tipo de evento, com um botão para pop-ups do Windows e outro para o celular. Os eventos são: entrou ao vivo, live terminou, novo post, novo story, convidado entrou, uma conta acompanhada é convidada em outra live, uma pessoa acompanhada vista em uma audiência, uma palavra-chave dita no chat, apelido, bio ou avatar alterado, marco de seguidores, gravação concluída, uma live que não foi gravada, um post decolando, uma live planejada prestes a começar, post baixado, erros repetidos, atualização do app, resumo semanal. Algumas linhas ficam em **Advanced** nessa página.

### Como silencio os alertas por um tempo?
Clique em **Quiet** na parte de baixo da barra lateral, ou clique com o botão direito no ícone da bandeja e escolha **Do not disturb**. As verificações continuam; só os alertas param.

### Como recebo um alerta quando uma palavra é dita no chat de uma live?
Settings → Live → **Chat keywords to alert on**. Digite palavras separadas por vírgulas, por exemplo seu nome ou "collab". A vírgula de um teclado japonês, chinês, árabe ou urdu funciona tanto quanto a comum.

### Como recebo um alerta quando uma pessoa específica aparece na live de alguém?
Settings → **Guests & audience** → **Extra people to spot**. Digite os @usernames. As pessoas que você já acompanha são notadas automaticamente. O app vê pessoas que comentam, dão presentes, curtem, seguem, compartilham ou entram no ranking; ele não vê espectadores silenciosos pelo nome, a menos que o TikTok informe que entraram.

### Como recebo um alerta quando alguém entra em uma live como convidado?
Convidados de apresentadores acompanhados são detectados automaticamente. Para ser avisado de todo convidado, ligue Settings → Guests & audience → **Alert on every guest**.

### Como mudo a rapidez com que ele percebe as coisas?
*Corrigido em 5 de dezembro de 2026: desde a versão 2.2.1, as lives são verificadas a cada minuto por padrão, e não a cada 2 minutos como diz a linha seguinte.*

Settings → **Monitoring**. Por padrão as lives são verificadas a cada 2 minutos, os perfis a cada 15, os posts a cada 20 e os stories a cada 30. Tempos mais curtos em muitas contas arriscam fazer o TikTok limitar você.

Perto do horário em que uma conta costuma entrar ao vivo (de meia hora antes até uma hora depois, segundo as lives das últimas quatro semanas) as verificações de live rodam duas vezes mais, nunca mais do que a cada 30 segundos. Desligue isso com Settings → Monitoring → **Check more often near usual live times**. Uma única busca de live que falhou é tentada de novo após 15 segundos; após falhas repetidas, a espera mais longa é de 10 minutos. Enquanto o TikTok não pode ser alcançado de jeito nenhum, o app testa a conexão a cada 20 segundos.

**Depois de atualizar para a 2.2.1 meus intervalos mudaram.** Onde suas configurações ainda tinham os padrões antigos (120 segundos para lives, 3600 segundos para a espera mais longa, 60 segundos para o teste de conexão), elas passaram uma vez para os novos. Um valor que você mesmo escolheu foi deixado em paz, e você pode voltar aos valores antigos em Settings → Monitoring.

### Não recebo pop-ups no Windows. Por quê?
Verifique Windows Settings → System → Notifications → TT HostKit, e desligue Do Not Disturb ou Focus. Depois pressione **Test Windows toast** em Settings → Notifications.

---

## 4. Assistir a uma live

### Como assisto a uma live?
1. Abra **Live**. Quem está ao vivo fica no topo da lista.
2. Clique em um. O vídeo toca à esquerda, com abas à direita.

Um botão **Watch** também aparece no Dashboard, no alerta e em todo menu de clique com o botão direito enquanto alguém está ao vivo.

### Quais são as abas ao lado do vídeo?
| Aba | O que mostra |
|---|---|
| Chat | Comentários, presentes, follows e entradas conforme acontecem |
| Gifts | Cada presente, o mais novo primeiro |
| Top gifters | Todos que deram presentes desde que o app se conectou, com diamantes, presentes e fatia |
| Ranking | O ranking do próprio TikTok para a sala |
| People | Todos vistos na sala e o que cada um fez |
| Guests | Quem está na tela com o apresentador |
| Stats | Assistindo agora, pico, total de espectadores, tempo, comentários, presentes, diamantes, presenteadores, follows, curtidas |

### Como vejo os maiores presenteadores e os números completos de uma live gravada inteira?
Abra o replay e escolha a aba **Whole live**. Ela tem os números finais, o ranking completo de presenteadores, como os presentes se distribuíram, os maiores presentes, tipos de presente, batalhas, jogos e os comentaristas mais ativos. Na aba **Top gifters**, mude de **Up to this moment** para **Whole live** para ver o ranking final.

### Por que Top gifters é diferente de Ranking?
Eles medem coisas diferentes. **Top gifters** é a contagem do próprio app de diamantes dos presentes que ele viu depois de se conectar. **Ranking** é o ranking do TikTok em pontos do TikTok, que pode incluir presentes dados antes de o app entrar. O TikTok envia apenas os primeiros colocados do momento; o app guarda todos que ele viu no ranking.

### Posso ver todo mundo que está assistindo?
Nenhuma ferramenta consegue listar todos os espectadores silenciosos. A aba **People** lista todos que o TikTok informa: pessoas que comentam, dão presentes, curtem, seguem, compartilham, entram ou aparecem no ranking. Filtre por Gifters, Chatters, Followed or shared, Likers ou Only watched.

### Como procuro alguém a partir do chat?
Clique ou clique com o botão direito no nome no chat. O menu oferece o perfil, o Gifter profile, os comentários e presentes e Start watching.

### Como marco um momento para voltar a ele?
Pressione **Mark** no visualizador, ou **Ctrl+M**. As marcas aparecem como destaques daquela live.

### Como abro a página do TikTok da pessoa?
Pressione **Profile**, ou o botão de bússola no visualizador. Abre no navegador do próprio app (a página **Browse**).

### Como faço o visualizador abrir sozinho quando alguém entra ao vivo?
Settings → Live → **Auto-open live viewer**. Use Overrides para fazer isso só em uma conta.

---

## 5. Gravação

### Como faço as gravações ocuparem menos espaço?
Settings → Live → **Make recordings smaller**. Depois que uma live termina, o app codifica a gravação de novo no nível que você escolher: Light, Balanced, Strong, Smallest ou Custom com seus próprios números. Usa o processador por um tempo e nunca toca em uma gravação até a menor estar completa. Para fazer isso em uma só conta, defina em Overrides → Live & recording dessa conta.

### Como guardo só as últimas gravações de uma conta?
Settings → Live → **Recordings to keep per account**. 0 guarda todas. Com 5, a sexta mais nova e as mais antigas vão para a Lixeira depois de cada nova gravação. Cada conta pode ter seu próprio número em seus Overrides.

### Como gravo uma live?
Pressione **Record** no visualizador. O botão mostra claramente quando a gravação está ligada. Pressione de novo para parar.

### Como gravo todas as lives automaticamente?
Settings → Live → **Auto-record lives**. Para gravar só algumas contas, deixe isso desligado e ligue nos **Overrides** de cada conta.

### Para onde vão as gravações?
`Recordings\<username>` dentro da sua pasta de dados. No app: a página **Recordings** lista todas as gravações de todas as contas, e a aba **Recordings** de uma conta lista as dela. About → Locations mostra a pasta.

### O que preciso para gravar?
ffmpeg. Se a gravação não iniciar, execute `winget install Gyan.FFmpeg`, ou defina o caminho em Settings → Live → **ffmpeg**.

A cópia da Microsoft Store nunca instala o ffmpeg sozinha (apps da Store não podem baixar programas), então nessa cópia instale uma vez com a linha acima.

### Como evito que as gravações encham meu disco?
1. Settings → Live → **Maximum recording length** e **Stop recording below free space**.
2. [Gerenciamento de dados](#how-do-i-free-up-space) pode remover gravações com mais de um número de dias, ou manter as gravações abaixo de um tamanho.

### Posso reiniciar o app enquanto ele grava?
Sim. Sair pela bandeja, ou reiniciar após uma atualização, termina antes o arquivo de gravação. Um novo arquivo começa quando o app se reconecta, e o Replay junta os dois em uma só linha do tempo.

### Onde vejo todas as gravações?
Abra **Recordings** no menu (Ctrl+5): todas as gravações de todas as contas, a mais nova primeiro. Busque por nome ou data, ou escolha uma conta. **Play** abre com seu chat e presentes.

### Como sei se a gravação está funcionando?
Recordings → **Status and missed lives**. O cartão diz **Recording**, **Armed** ou **Not armed** em uma frase, lista quais contas são gravadas sozinhas e por que as outras não são, e mostra o espaço livre no disco das gravações.

### Como garanto que uma gravação nunca seja apagada?
Na página **Recordings** selecione-a e pressione **Keep for ever** (também está no menu de três pontos e na aba Recordings de uma conta). Nenhuma limpeza a remove, nem o chat e os presentes da live dela, sejam quais forem as regras, e "Recordings to keep per account" a ignora. Apagá-la à mão pergunta antes por ela pelo nome.

### Como sei que uma live não foi gravada?
Você recebe um alerta que diz por quê, por exemplo o disco estava cheio ou o ffmpeg não foi encontrado, e a live aparece em **Recordings → Status and missed lives** e no Dashboard. Uma live gravada só em parte também aparece, com o que falta.

### O app ficou fechado ontem à noite. Perdi uma live?
O app não tem como saber, e diz isso: as contas que você grava recebem uma nota "may have been missed" com os horários em que ele esteve fechado, em Recordings → Status and missed lives. Só é anotado quando o app ficou fora por vinte minutos ou mais, e não há alerta para isso.

### Como levo uma gravação para o celular?
Na página Recordings pressione os três pontos na gravação → **Send to phone…** e escaneie o código com um celular pareado com o app do celular, no mesmo Wi-Fi. Ela toca lá e o navegador do celular pode salvá-la. Não há chave nesse código, então um celular que não está pareado é convidado a parear primeiro. O app do celular precisa estar ligado.

---

## 6. Batalhas e jogos

### Como vejo o placar de uma batalha?
Abra a live. Quando o apresentador está em uma batalha, uma barra de placar aparece acima do vídeo com as duas pontuações, o tempo restante e os maiores apoiadores de cada lado. Ela mostra o resultado quando a batalha termina.

### E as batalhas em equipe?
A barra trata cada equipe como um lado, com o nome de seus apresentadores, com os totais da equipe e os pontos de cada apresentador logo abaixo. Com três ou mais apresentadores ou equipes ela vira uma lista classificada. O TikTok informa os nomes dos apresentadores quando uma batalha começa, então se você entra no meio da batalha um apresentador sem nome aparece como "Host" com o fim do seu id até a próxima batalha começar.

### O que é o quadro em uma live com vários convidados?
Quando várias pessoas estão na tela, o TikTok dá pontos a cada uma. O app os mostra como um quadro classificado acima do vídeo: todos na tela, o melhor primeiro, com o apresentador marcado.

### As pontuações são salvas?
Sim, junto com o chat, a partir da versão 1.4.0 (batalhas) e 1.5.0 (pontos com vários convidados). O Replay as mostra no momento em exibição, e a aba **Stats** de uma live passada lista suas batalhas e jogos. Lives salvas por versões mais antigas não têm pontuações salvas.

---

## 7. Rever uma live passada

### Como reviso uma live passada?
1. Abra **Live** e escolha a conta (contas offline aparecem abaixo das que estão ao vivo).
2. Escolha **Past lives** e abra a live: pressione a seta no fim da linha, ou dê um clique duplo.
3. A aba **Replay** toca a gravação com o chat e os presentes se movendo junto.

Você também pode abrir uma gravação na página **Recordings**, ou clicar com o botão direito em qualquer live passada e escolher **Replay with chat and gifts**.

### O que posso fazer no Replay?
1. Clique em qualquer linha para levar o vídeo até lá.
2. Use a linha do tempo: roxo é o gravado, as marcas amarelas são os maiores presentes, as azuis são convidados entrando, as vermelhas marcam o início ou o fim de uma batalha. Aponte perto de uma marca para ler o que é; clique para ir logo antes dela. A legenda embaixo da barra dá o nome das cores.
3. Use as mesmas abas de uma live. Cada uma mostra a live como estava no momento em exibição, então Top gifters e Ranking vão se preenchendo conforme a gravação toca.
4. Filtre o chat por tipo, ou busque nele.
5. Mude a velocidade até 4×. **Space** toca e pausa; **Left** e **Right** movem 10 segundos.

### E se a live não foi gravada?
O Replay ainda funciona. Ele percorre o chat e os presentes pelo próprio relógio, sem vídeo.

### Onde está a lista de maiores presenteadores de uma live inteira?
Abra a live passada e clique na aba **Gifts** ao lado de Replay. **Top gifters** é a primeira tabela. No próprio Replay, a aba **Top gifters** mostra o ranking até o momento em exibição.

### Como vou direto a um presente, um convidado ou um destaque?
Dê um clique duplo nele na aba **Gifts**, **People** ou **Stats** da live passada. O Replay abre naquele momento.

### Como vejo os números de uma live passada?
A aba **Stats** da live passada: tempo ao vivo, pico de espectadores, comentários, diamantes, ganhos estimados, novos seguidores, um gráfico minuto a minuto, batalhas, jogos e destaques.

---

## 8. Pessoas: presenteadores, espectadores e seguidores

### Como descubro tudo sobre um presenteador?
Clique com o botão direito nele em qualquer lista e escolha **Gifter profile**. Ele mostra:

1. o segmento (baleia, regular, novo, afastado, de uma vez, ocasional) e se os presentes estão aumentando ou diminuindo;
2. diamantes, valor estimado, posição e fatia, lives em que deu presentes, média por live e maior presente;
3. em que momento de uma live ele costuma dar presentes e quanto durante batalhas ou com um convidado na tela;
4. uma tabela live a live e seus presentes favoritos.

Escolha **All time**, 90, 30 ou 7 dias, ou **One live** no alto; todos os números acompanham.

### Como vejo quem são meus maiores apoiadores?
Analytics → Gifters → **Gifters** lista cada presenteador com segmento e tendência; filtre por segmento ou busque pelo nome. Gifters → **Supporters** lista todos que deram presentes ou comentaram.

### Como vejo quem está dando mais e quem está se afastando?
Analytics → Gifters → Gifters tem as listas **Rising**, **Slipping away** e **New gifters**, e **Who comes back**: dos presenteadores de primeira vez de cada live, quantos deram de novo.

### Como encontro apoiadores que pararam de vir?
Analytics → Gifters → Supporters → **Gone quiet** lista os principais apoiadores que perderam suas lives recentes. Defina quantas em Settings → Insights & clips → **Gone quiet after**.

### Como guardo uma nota privada sobre um espectador?
Analytics → Gifters → Supporters → abra o espectador e digite na caixa de nota. As notas ficam no seu PC, a menos que você ligue **Show notes about viewers in the phone app** (Settings → Phone app); aí todos pareados com o app do celular podem lê-las. A caixa diz qual é o caso: "Private note (only on this PC)" ou uma nota que as pessoas pareadas podem ler.

### Como vejo os seguidores e os seguidos de uma conta?
Abra a conta e escolha **Followers** ou **Following**. A lista mostra 100 por vez com **Show more**, e **Search** alcança a lista inteira. **No longer listed** mostra as pessoas que saíram.

### Como exporto os seguidores para uma planilha?
Abra a conta → Followers (ou Following) → **Export CSV**.

### Por que a lista de seguidores tem menos pessoas do que o perfil diz?
O TikTok entrega só parte de uma lista grande, e uma parte diferente a cada vez. O app guarda todos que recebeu. Por isso ninguém é marcado como "no longer listed" a menos que quase a lista inteira tenha voltado.

### Como abro o perfil do TikTok de alguém?
Clique com o botão direito nele e escolha **View profile** (dentro do app) ou **Open profile in web browser**. Dar um clique duplo em um seguidor ou em um espectador do ranking faz o mesmo.

### Como vejo tudo o que uma pessoa disse ou enviou?
Clique com o botão direito nela e escolha **Find their comments and gifts**. Search abre nessa pessoa em todas as lives salvas.

---

## 9. Números para apresentadores

Tudo aqui é calculado a partir de lives às quais o app estava conectado. Acompanhe a sua própria conta para obter os seus próprios números.

### Como vejo como minhas lives vão no geral?
Analytics → Host → **Scorecard**. Ele dá as conclusões em frases simples, oito números principais com a mudança do recente contra o anterior, um gráfico live a live que você pode alternar entre nove medidas, cada live em uma tabela, a fidelidade da audiência e seu histórico de batalhas.

### Como vejo o relatório de uma live?
Analytics → Host → **Broadcasts** → clique na live; o relatório dela aparece embaixo. Ou abra a partir de Live → Past lives.

### Como vejo que presentes recebo?
Analytics → Gifters → **Gifts**: totais e valor, maiores presenteadores, tipos de presente, maiores presentes, tamanhos de presente, quando os presentes chegam, sequências e segmentos de presenteadores.

### Como vejo qual live ou post trouxe seguidores?
Analytics → Audience → **Followers**. Cada ganho ou perda é creditado à última live ou post antes dele. A lista de seguidores é relida cerca de uma vez por dia, então uma mudança só é conhecida dentro desse intervalo.

### Como vejo como um post está indo?
Analytics → **Posts**. Scoreboard compara cada post com o seu normal, e **Post by post** mostra a curva de um post. Visualizações e curtidas são amostradas ao longo do tempo, então as curvas se formam a partir do dia em que você começa.

### Como vejo quais convidados ajudam?
Analytics → Audience → **Guests** compara o tempo de cada convidado na tela com o resto da mesma live, e mostra a audiência compartilhada entre apresentadores que você acompanha.

### Como encontro o melhor horário para entrar ao vivo?
Analytics → Host → **Best times**: um mapa de calor de semana por hora. Uma hora precisa de pelo menos 10 minutos de live para contar.

### Como uso o co-pilot durante a minha própria live?
Pressione **Co-pilot** em Analytics, ou o botão de olho no visualizador. Uma pequena janela fica por cima mostrando perguntas sem resposta, apoiadores que voltaram, quem comentou pela primeira vez e sua meta. Clique em uma pergunta depois de respondê-la. Defina sua meta em Settings → **Live co-pilot**.

### Como recebo o resumo semanal?
Pressione **Weekly digest** em Analytics para gerá-lo agora. Ele também é gerado no dia e na hora de Settings → **Weekly digest**, e a manchete pode ir para o seu celular.

---

## 10. Busca

### Como encontro um comentário, presente ou pessoa em qualquer live salva?
Abra **Search**. Digite palavras e depois restrinja:

1. por tipo: chat, presentes, follows, convidados ou batalhas;
2. por conta e por período;
3. por pessoa (**From**);
4. por tamanho do presente (**Gifts from N diamonds**).

Dê um clique duplo em um resultado para rever aquele momento exato. **Export CSV** salva os resultados.

### Como encontro os maiores presentes de todas as minhas lives?
Search → **Gifts** → defina **Gifts from 500 diamonds** (ou qualquer tamanho).

### Como busco o que o app notou, e não o que foi dito?
Abra **Activity** e use seus filtros e a caixa de busca. Clique com o botão direito em uma entrada para **Replay this moment of the live**.

### Como vou rápido a uma conta ou página?
Pressione **Ctrl+K** e digite. Ele encontra contas, espectadores, seguidores, páginas e ações.

---

## 11. Posts e stories

### Como salvo novos posts automaticamente?
Já vem ligado: Settings → Posts → **Auto-download new posts** e **Auto-download stories**. Os stories somem após 24 horas, então todo story encontrado é salvo.

### Como salvo posts que existiam antes de eu adicionar a conta?
Settings → Posts → **Download existing posts at first check**, antes de adicionar a conta. Para uma conta já adicionada, clique com o botão direito em qualquer post e escolha **Download all not yet saved**.

### Como salvo ou abro um post?
Clique com o botão direito nele para **Open**, **Save a copy to…**, **Show in folder**, **Download now**, **Open in browser tab** e **Copy link**.

### Como assisto a um post dentro do app?
Abra **Browse**, escolha a conta e clique em um vídeo. Ele toca no painel à direita.

### Onde estão os posts salvos?
`Downloads\<username>` na sua pasta de dados, ou a aba **Posts & stories** da conta.

### Como um post se saiu em relação ao meu normal?
Analytics → Posts → **Scoreboard** lista cada post com suas visualizações, curtidas e taxa de curtidas, e suas visualizações após 1 hora, 24 horas e 7 dias, cada uma marcada como acima, abaixo ou normal. O seu normal é o valor do meio dos 20 outros posts mais recentes da conta na mesma idade. Veja [Posts: scoreboard, crescimento e melhor horário](user-guide.md#posts-scoreboard-growth-and-best-time).

### Por que um post mostra – em vez de suas visualizações após 1 hora ou 24 horas?
O app anota as visualizações de cada post recente cerca de uma vez por hora e calcula o número entre as duas leituras em volta daquele momento. Se ele não estava rodando então, ou se o post já era antigo quando você adicionou a conta, não há leitura perto o bastante, então ele mostra – e não adivinha.

### Por que nada está marcado como acima ou abaixo?
Um post é comparado com pelo menos 5 outros posts que tenham uma leitura na mesma idade. Até a conta ter tantos, o scoreboard mostra os números sem um veredito. Mude o 5 em Settings → Goals & reports → Analytics.

### Um post ainda está crescendo ou terminou?
Analytics → Posts → **Growth**. Um post terminou quando suas últimas 24 horas de leituras acrescentaram menos de 2% às suas visualizações. A tela também mostra quanto tempo os posts terminados levaram para chegar a 95% das suas visualizações, e uma curva para cada um dos posts mais novos.

### O que é o alerta "post is taking off"?
Um post entre 1 hora e 3 dias de idade tem pelo menos 3 vezes as visualizações que seus posts costumam ter na mesma idade. Você é avisado uma vez por post, no PC e no celular. Desligue, ou desligue para uma conta, em Settings → Notifications → **A post is taking off**. Mude o 3 em Settings → Goals & reports → Analytics → **Posts: taking off means**.

### Qual é o melhor horário para postar?
Analytics → Posts → **Best time to post** compara o dia da semana e a hora da postagem com as visualizações em 24 horas. Um melhor dia ou hora só é indicado quando pelo menos dois têm 3 posts cada; antes disso ele diz "not enough posts yet". Mostra o que deu certo até agora, não o que causou isso.

---

## 12. Clipes, reels e exportações

### Como corto um clipe de uma live?
Analytics → Host → Broadcasts → escolha a live → pressione **Clip** ao lado de um destaque. A live precisa ter sido gravada. Defina o início e o fim extras em Settings → Insights & clips.

### Os clipes com legendas usam o que eu disse?
Não. Em um replay, **Clip with captions…** grava no vídeo o chat salvo daquele trecho, até dez minutos. O app não tem conversão de voz em texto. Ele precisa de uma gravação e do ffmpeg.

### Como faço um vídeo de melhores momentos?
Analytics → Host → Broadcasts → escolha a live → **Highlight reel**. Ele corta os melhores momentos em um só vídeo vertical. Defina a duração e as legendas em Settings → Insights & clips.

### O que posso exportar de uma live?
Analytics → Host → Broadcasts → **Export**: o relatório da transmissão (HTML), uma lista de capítulos, marcadores de destaques (CSV), marcadores do DaVinci Resolve (EDL), o chat como legendas (SRT) e o chat e os presentes (CSV).

### Como exporto uma lista?
Clique com o botão direito em qualquer lista ou tabela do app e escolha **Export this list (CSV)**. A lista inteira é salva, inclusive as linhas atrás de "Show more". **Copy this list** a coloca na área de transferência, pronta para colar em uma planilha. Top gifters, Ranking, People e as tabelas de Whole live também têm um botão **Export**.

### Como exporto o chat e os presentes de um replay?
No Replay, clique com o botão direito na lista Chat ou na lista Gifts → **Export this list (CSV)**. Cada linha tem o tempo na live, a data e a hora, quem, o quê e os diamantes. A lista Chat exporta o que o filtro e a busca estão mostrando.

### Para onde vão as exportações?
A pasta `Exports` na sua pasta de dados. O app abre a pasta quando uma exportação termina.

---

## 13. Como se locomover

### O que faz o clique com o botão direito?
| Clique com o botão direito em | Você obtém |
|---|---|
| Uma conta | Assistir, gravar, lives passadas, detalhes, posts, seguidores, insights, análise de presentes, perfil, copiar nome de usuário, verificar agora, pausar |
| Uma pessoa | Ver perfil, abrir no navegador, copiar nome de usuário, Gifter profile, histórico de apoio, seus comentários e presentes, começar a acompanhar |
| Uma live passada | Replay, números, presentes, pessoas, janela própria, exportações, mostrar a gravação |
| Uma gravação | Tocar com chat e presentes, seu player de vídeo, mostrar na pasta, enviar ao celular, Keep for ever, apagar |
| Uma entrada de atividade | Rever aquele momento, os presentes e as pessoas da live, abrir o post ou arquivo, mais a pessoa e a conta |
| Um post ou gravação | Abrir, salvar, baixar, mostrar na pasta |

### O que são a seta e os três pontos no fim de uma linha?
A seta abre a linha: toca a gravação, abre a live ou vai àquele momento. O clique duplo e o Enter fazem o mesmo. Os três pontos abrem o menu da linha, o mesmo que o clique com o botão direito abre. Um clique só seleciona a linha. Nas listas de chat e de presentes do Replay, um clique vai àquele momento.

### Quais são os atalhos de teclado?
| Teclas | Faz |
|---|---|
| Ctrl+K | Ir a qualquer coisa |
| Ctrl+1 a Ctrl+9 | Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings (o menu de cima para baixo) |
| Ctrl+0 | About |
| Ctrl+Shift+G | Logs (também um botão na página About) |
| F5 | Verificar todas as contas agora |
| Ctrl+M | Marcar este momento em uma live |
| Space, Left, Right | No Replay: tocar ou pausar, voltar ou avançar 10 segundos |
| Ctrl+W | Ocultar a janela |
| Esc | Fechar uma janela de Replay ou de perfil |

### O que há no menu da bandeja?
Clique com o botão direito no ícone da bandeja para: abrir o app, quem está ao vivo, posts recentes, verificar tudo agora, pausar o monitoramento, não perturbe, abrir downloads, configurações, idioma e sair.

### Uma lista para em 100 pessoas. Como vejo o resto?
Pressione **Show more** embaixo da lista para os próximos 100.

### Como ordeno uma lista?
Clique no título de uma coluna. Clique de novo para inverter, e uma terceira vez para a ordem original. A lista inteira é ordenada, inclusive as linhas atrás de "Show more".

### Como deixo uma coluna ou um painel mais largo?
Arraste a borda do título de uma coluna; dê um clique duplo para ajustar. Arraste o espaço entre dois painéis (a lista e o que ela abre) para redimensioná-los; o app lembra onde você parou.

### Como vejo o que há por trás de um número?
Clique com o botão direito na linha → **Details**. Em uma pessoa: cada presente, comentário e follow dela na live ou lives em exibição. Em um tipo de presente: quem o enviou. Em uma faixa de tamanho de presente, um destaque ou uma batalha: tudo o que há dentro. Dê um clique duplo em uma linha em Details para tocar aquele momento.

---

## 14. Armazenamento, limpeza e privacidade

### Onde estão meus arquivos?
About → Locations lista todas as pastas. A pasta de dados padrão é `%LOCALAPPDATA%\TTHostKit\Data`; mude em Settings → Storage. As configurações ficam em `%APPDATA%\TTHostKit\settings.json`.

### Como libero espaço?
1. Abra About → **Manage data** (ou Ctrl+K e digite "manage").
2. Marque um tipo de dado e diga qual a idade máxima. Você também pode limitar o espaço que as gravações ocupam.
3. Leia **Would be removed** e pressione **Clean up now**.

Os arquivos vão para a Lixeira. Arquivos temporários, logs e entradas do banco de dados são apagados de vez. Arquivos que estão sendo gravados nunca são tocados.

### Como limpo automaticamente?
Em **Manage data**, defina as regras, pressione **Save these rules** e ligue **Automatic clean-up**. Ele fica desligado até você ligar e remove apenas o que as suas regras salvas dizem.

### Como limpo só uma conta?
Em Manage data, escolha a conta em **Apply to**.

### Como apago chats salvos?
Abra a conta → **Chat logs**, selecione um ou mais e pressione Delete, ou use o menu para remover os antigos ou todos. Eles vão para a Lixeira. Remover o chat de uma live o remove do Replay, da Search e do Analytics.

### Um espectador pediu que eu remova os dados dele. Como faço?
1. Clique com o botão direito nele em qualquer lista (chat, presenteadores, apoiadores, seguidores, convidados, resultados de busca), ou pressione os três pontos na linha dele, e escolha **Erase this person's data…**.
2. Leia o que o app guarda sobre ele: as linhas de chat e os presentes, seu lugar em listas de convidados e rankings, a entrada na lista de seguidores, a sua nota sobre ele com as versões anteriores, a foto salva.
3. Pressione **Erase**.

É apagado de vez, não movido para a Lixeira. As linhas de todas as outras pessoas ficam exatamente como estavam. Se a caixa disser que uma live ainda está no ar, apague de novo depois que ela terminar: o chat de uma live em andamento não é tocado.

**Do not store this person again** vem marcado para você. Com ele, o app deixa a pessoa de fora de toda live, lista e alerta futuros. Para reconhecê-la, guarda uma marca embaralhada do ID do TikTok dela, não o nome. Ela ainda aparece no visualizador enquanto uma live está no ar; nada disso é salvo.

### O que fica quando apago uma pessoa?
1. Gravações, clipes, capturas de tela e cartões. Um vídeo ou uma imagem não pode ter uma pessoa retirada; apague o arquivo se ele a mostra.
2. Arquivos que você exportou. A caixa diz quantos arquivos em `Exports` a citam.
3. O que outras pessoas digitaram sobre ela no chat.
4. Os totais de uma live, como seus diamantes e comentários. São números simples.
5. Tudo o que já foi enviado: um relatório, um alerta no Discord ou Telegram, um arquivo feito para outro PC.

As cópias do banco de dados em `Backups` também são limpas: as diárias e as guardadas quando você importou um arquivo de outro PC (com "before-import" ou "replaced" no nome).

Uma pessoa é encontrada pelo ID do TikTok, então outra pessoa com o mesmo nome de exibição nunca é tocada. Uma conta que você acompanha não é apagada assim: [remova a conta](#how-do-i-stop-watching-an-account).

### Como volto a guardar uma pessoa apagada?
Clique com o botão direito nela (no visualizador de uma live em que ela está) e escolha **Store this person's data again…**. O que foi apagado não volta.

### O que é salvo de cada live?
Cada comentário, presente, follow e compartilhamento; curtidas por pessoa; mudanças de convidados; pontuações de batalhas e jogos; o ranking do TikTok; o número de espectadores ao longo do tempo; e todos vistos na sala. Pessoas entrando uma a uma não são salvas, a menos que você ligue Settings → Live → **Log viewer joins**.

### Alguma coisa sai do meu PC?
Só estas:

1. requisições ao TikTok;
2. o nome de usuário de uma live em que se entra, para o serviço de assinatura (Euler Stream) que a biblioteca de chat de live usa para abrir o chat;
3. requisições ao GitHub para verificar atualizações, e ao índice de pacotes do Python quando o app ou suas ferramentas de download se atualizam;
4. alertas que você escolhe enviar ao ntfy;
5. alertas que você escolhe enviar ao seu próprio canal do Discord ou chat do Telegram. Ambos ficam desligados até você configurá-los.

Não há telemetria. O app do celular é servido pelo seu próprio PC à sua própria rede e não envia nada à internet. Um relatório, uma lista de agradecimentos ou um arquivo para outro PC só sai quando você mesmo o envia. A [página de privacidade](https://tthostkit.github.io/privacy.html) tem a declaração completa.

### Como levo tudo para um PC novo?
Settings → Storage → Move to another PC. Gere um arquivo no PC antigo, copie-o, importe-o no novo e reinicie. Ele copia uma vez; não é uma sincronização.

### Importar mescla com o que está no PC?
Não. Ele substitui as contas, lives, posts, atividade e pessoas que estão lá, depois de guardar uma cópia do banco de dados antigo em Backups. Gravações, arquivos de chat e posts que já estão lá nunca são apagados nem sobrescritos.

### O que há dentro do arquivo que movo, e ele é privado?
O banco de dados, suas configurações, as fotos das contas acompanhadas e o que você marcou: chat, posts, gravações. É um arquivo zip comum, sem senha, e contém nomes, comentários e presentes de outras pessoas e suas notas sobre espectadores. Mantenha-o privado e apague-o depois da mudança. Sua chave de pareamento do celular, as configurações do app do celular e a lista de pessoas que podem se conectar nunca estão nele; as chaves de alerta só se você marcar. Importar um arquivo deixa os pareamentos de celular daquele PC como estavam.

---

## 15. Atualizações

### Como atualizo o app?
About → **Check for updates** e depois **Install update**. Seus dados e configurações são mantidos. O app também pode verificar sozinho: Settings → Updates.

### Como sei que uma atualização é a verdadeira?
O app verifica por você. A lista de checksums de cada versão é assinada com a chave do projeto; o app recusa uma atualização cuja lista não esteja assinada com ela e depois confere o download com a lista. Se qualquer uma das verificações falhar, nada é instalado. Isso começa na versão 2.2.0: as versões mais antigas verificam apenas o checksum. O arquivo do instalador que você baixa por conta própria não é verificado por nada; você pode compará-lo com `SHA256SUMS.txt` à mão. Veja [Atualização](updating.md).

### Como atualizo as ferramentas de download?
About → **Update download tools**. Isso resolve a maioria dos problemas que aparecem depois que o TikTok muda seu site.

### Instalei pela Microsoft Store. Como ele é atualizado?
Pela Store, como qualquer app da Store. Na cópia da Store, a verificação de atualização do próprio app e as atualizações das ferramentas de download (yt-dlp, gallery-dl) ficam desligadas, e About diz **Updates come from the Microsoft Store**: as regras da Store não deixam um app baixar código novo, e os arquivos de um app da Store não podem ser alterados. As novas ferramentas de download chegam a cada atualização da Store.

### Posso alternar entre a cópia da Store e a cópia deste site?
Sim. Ambas guardam configurações, gravações e estatísticas nas mesmas pastas, então uma encontra o que a outra salvou. Remover a cópia da Store não as apaga. A cópia da Store é assinada pela Microsoft, então o Windows não mostra o aviso azul ao instalá-la.

### Como vejo o que mudou?
Leia o [changelog](../CHANGELOG.md) ou a [página de versões](https://github.com/tthostkit/tthostkit/releases).

---

## 16. Quando algo dá errado

### Como verifico se tudo funciona?
About → **Test with TikTok**. Ele verifica todas as contas, conecta a uma live se houver alguma no ar e grava por um curto período. Precisa que o TikTok esteja acessível.

### A barra lateral diz Offline. O que faço?
O TikTok não pode ser alcançado. Conecte sua VPN ou verifique seu proxy. O app tenta de novo sozinho e segue quando o TikTok responder.

### Diz que o TikTok está limitando as verificações. O que isso significa?
O TikTok está respondendo sem dados por enquanto, em geral porque vieram requisições demais da sua conexão. O app descansa essas verificações, por mais tempo a cada vez, e tenta de novo sozinho. Lives, chat e gravação em geral continuam funcionando. Aumentar os tempos de verificação em Settings → Monitoring ajuda.

### Um convidado aparece como um número. Por quê?
O TikTok envia os convidados como ids de usuário. O nome é preenchido quando eles comentam, curtem ou entram no ranking, e é lembrado nas próximas lives.

### Onde vejo o que o app está fazendo?
About → **Open logs**, ou **Ctrl+Shift+G** de qualquer lugar. Os arquivos estão em `Logs` na sua pasta de dados; **Open log folder** em About a abre.

### Como redefino minhas configurações?
Feche o app, renomeie `%APPDATA%\TTHostKit\settings.json` e inicie o app de novo. Seus dados não são tocados.

### Onde relato um problema?
[Abra uma issue](https://github.com/tthostkit/tthostkit/issues/new/choose) com a versão de About, o que você fez, o que aconteceu e as últimas linhas do log. Remova os nomes de usuário que você não quer tornar públicos. Mais soluções estão em [Solução de problemas](troubleshooting.md).

---

## 17. Sobre o app

### Ele pode acompanhar contas privadas?
Não. Uma conta privada é informada como privada, e nada sobre ela pode ser lido.

### O valor em dinheiro é exato?
Não. Ele multiplica os diamantes pelo valor que você define, como estimativa. O pagamento do TikTok a um criador é diferente.

### Os números cobrem uma live inteira?
Cobrem o que o app viu enquanto estava conectado. Tudo o que veio antes de ele entrar, ou enquanto estava desconectado, está faltando.

### Isto é afiliado ao TikTok?
Não. É uma ferramenta independente. Use com responsabilidade e respeite os direitos e a privacidade dos criadores.

---

## 18. Capturar e compartilhar

### Como tiro uma captura de tela do app?
Pressione **Ctrl+Shift+S** em qualquer janela do app, ou clique em **Capture** na parte de baixo da barra lateral → **Screenshot**. A janela da frente é salva como PNG em `Screenshots/<account>` e copiada para a área de transferência.

### Como gravo o app com som?
Pressione **Ctrl+Shift+R**, ou Capture → **Record**. Um pequeno selo vermelho com um cronômetro e um botão de parar aparece sobre a barra de título; ele não aparece na gravação. Pressione o atalho de novo ou o botão de parar para terminar. O MP4 é salvo ao lado das capturas de tela. O som é o que o PC estiver tocando; desligue com Capture → **Record sound**.

### Como gravo no formato do TikTok?
Capture → **Recording shape** → 9:16. Para uma imagem que preenche o quadro, ligue antes o **Presentation mode**.

### O que é o modo de apresentação?
Capture → **Presentation mode**, ou **Ctrl+Shift+P**. A barra lateral some, o texto fica maior e a janela vira 9:16, então a gravação já sai no formato do TikTok e legível em um celular. **Esc** sai dele.

### Como capturo só um painel?
Clique com o botão direito em qualquer quadro (Top gifters, um gráfico, o scorecard) → **Save as image** ou **Record this**. Nada mais na tela entra no resultado.

### Como faço um cartão de agradecimento para meus maiores presenteadores?
Analytics → Host → Broadcasts → escolha a live → **Export** → **Share card** → **Top gifters card**. A imagem é salva, mostrada em uma prévia e copiada para a área de transferência junto com uma legenda redigida. Os presenteadores aparecem com suas fotos de perfil.

### Que outros cartões existem?
**Battle result**, **Live recap** e **Milestone** (um marco de seguidores, ou um novo recorde de pico de espectadores). **Animated card** faz vídeos curtos: uma corrida de ranking, uma contagem crescente de diamantes e um replay do placar da batalha.

### Como obtenho tudo para um post de uma vez?
Export → **End-of-live pack**. Uma pasta com o cartão de resumo, o cartão de maiores presenteadores, as legendas e, quando a live foi gravada, o vídeo de melhores momentos.

### Como mudo o tamanho dos cartões?
Settings → Capture → **Card size**: 9:16 para TikTok, Reels e Shorts, 1:1 para um post no feed, 16:9 para o YouTube.

### Como coloco minhas cores e meu crédito em tudo?
Settings → Capture → **Brand kit**: duas cores, o crédito do seu editor e as hashtags das legendas. Cada conta pode ter o seu (Accounts → a conta → suas próprias configurações). Capturas de tela, imagens de painéis e gravações desse apresentador recebem uma faixa fina com a foto do apresentador, o @ e o seu crédito.

### O que é o guia de zona segura do TikTok?
Ele marca onde ficam os botões e a legenda do próprio TikTok em um vídeo vertical. Ligue-o pelo menu Capture ou em uma prévia de cartão. É só um guia e nunca aparece em um arquivo salvo. As zonas são aproximadas: o TikTok não publica números exatos.

### Como salvo o momento que acabou de acontecer em uma live?
Pressione **Ctrl+Shift+L** (Capture → **Save the last 30 seconds**). Ele corta os últimos 30 segundos da gravação que já está rodando para `Clips/<account>`. A live precisa estar sendo gravada; o app avisa quando não está. A duração está em Settings → Capture.

### De onde vêm as fotos dos presenteadores?
O app salva a foto de cada presenteador quando o presente dele chega. Para lives salvas antes da versão 1.9.0, ele tenta o link do TikTok daquela época; esses links expiram após alguns dias, então presenteadores mais antigos podem mostrar uma inicial.

---

## 19. Análises e relatórios

### Como é a página Analytics?
Seis lentes no alto: **Overview**, **Host**, **Posts**, **Gifters**, **Audience** e **Reports**, cada uma com suas próprias telas embaixo. Cada tela tem o mesmo formato: a pergunta, a resposta em uma ou duas frases, os números principais, um gráfico e depois as tabelas.

### Por onde começo no Analytics?
Escolha uma lente. Ela abre em um **Summary**: as respostas principais dessa lente, um gráfico e cada tela listada com o que ela diz. Pressione **See more** ou **Open** para ler uma tela por inteiro.

### Alguns botões do Analytics somem em uma janela pequena. Para onde foram?
Para **More** no fim da barra (comparar, o valor de um diamante, Goal), as abas para **More views** no fim da linha de abas, e as lentes para **More lenses**. Nada é removido: alargue a janela e eles voltam para a linha.

### Como olho um período, ou comparo dois?
Escolha o período ao lado das lentes (todo o tempo, os últimos 7, 30 ou 90 dias, este mês, o mês passado, este ano, ou **Custom dates…** para duas datas quaisquer). **Compared with the period before** acrescenta a variação de cada número em relação ao período imediatamente anterior. Todas as telas da página seguem ambos.

### Como vejo os presentes de um período, de uma conta ou de todas?
Analytics → Gifters → **Over time**. Escolha o período na barra. Você obtém diamantes, valor, presentes e presenteadores por dia, semana ou mês (**Steps** muda o corte), o maior presenteador de cada passo e quem deu presentes no período. **All accounts together** soma todas as contas, e as duas tabelas no fim colocam lado a lado cada conta que você adicionou. Conta os presentes que o app viu enquanto conectado a cada live.

### Como defino quanto vale um diamante?
Clique no botão de valor do diamante na barra do Analytics (em uma janela estreita ele fica em **More**). Defina o valor e o símbolo da moeda, para todas as contas ou só para a que está em exibição. Os mesmos dois estão em Settings → Insights & clips. Todo valor em dinheiro do app os usa. É uma estimativa: o pagamento real do TikTok varia.

### Como defino uma meta mensal?
Analytics → **Goal**. Defina diamantes e novos seguidores para o mês. Overview → **Goals** mostra então onde você está, onde o mês vai terminar nesse ritmo e quantas lives mais são necessárias.

### Quem devo tentar reconquistar?
Analytics → Gifters → **Win back**: presenteadores regulares que perderam as últimas três lives ou mais, classificados pelo que costumavam dar. **Lifecycle** mostra quanto tempo os presenteadores ficam e quando costumam parar.

### Quando vêm os presentes, e quanto valem as batalhas?
Gifters → **Gift timing** mostra a melhor parte de uma live e quanto veio durante batalhas ou com um convidado na tela. Host → **Battles** compara diamantes por minuto dentro e fora de batalhas, por adversário, e lista presenteadores que só dão presentes em batalhas.

### Minha audiência está crescendo ou se perdendo?
Audience → **Loyalty**: das pessoas vistas pela primeira vez em uma semana, quantas voltaram nas semanas seguintes. **Funnel** mostra quantos espectadores comentam, seguem e dão presentes. **New followers** mostra quantas pessoas que seguiram voltaram.

### O que devo repetir, e quanto tempo devo ficar ao vivo?
Host → **What to repeat** classifica suas lives por dia, hora do dia, duração e se houve batalha ou convidado. **Length** mostra onde os diamantes por minuto caem.

### Sobre o que as pessoas falam no chat?
Host → **Chat topics**: as palavras mais usadas (por pelo menos duas pessoas) e as perguntas feitas, com o que está subindo em relação ao período anterior.

### Como comparo vários apresentadores?
Reports → **Hosts side by side**: uma linha por apresentador acompanhado nas mesmas medidas, cada um com o seu próprio valor de diamante.

### Como obtenho um relatório para enviar?
Para um período: Reports → **Make the report** abre um relatório de uma página para a conta e o período na barra; **Save as PDF** o salva como PDF. Um relatório mensal também é gerado sozinho no início de cada mês (Settings → Goals & reports). Para uma live, veja [Como envio ao apresentador um relatório de uma live?](#how-do-i-send-the-host-a-report-of-one-live)

### O que são os alertas sobre lives incomuns?
Depois de uma live, o app avisa se foi um recorde, bem abaixo do seu normal, ou se trouxe de volta um grande presenteador depois de um intervalo. Escolha quais você recebe em Settings → Notifications.

### Até quando esses dados voltam no tempo, e o que eles deixam de fora?
Cobrem toda live salva no período. Os números cobrem apenas o que o app viu enquanto conectado. Loyalty e New followers precisam de lives em pelo menos duas semanas diferentes antes de dizerem alguma coisa.

### Como agradeço às pessoas que deram presentes na minha última live?
Analytics → Gifters → **Thank-you list**. Ela lista os maiores doadores, os doadores de primeira vez, as pessoas que voltaram e os novos seguidores da live mais recente, com três botões **Copy**: um texto curto para uma legenda, um mais longo para um comentário fixado e só os @handles. O **Supporters to thank** do Dashboard também tem uma cópia rápida. O app não publica nada; você cola.

### Quanto ganhei em cada mês?
Analytics → Reports → **Income by month**: lives, horas, diamantes e seu valor estimado de cada mês, com a parte da plataforma e a taxa da agência se o valor líquido estiver ligado. Salve como planilha ou como página para imprimir. É uma estimativa a partir dos presentes que o app viu, não o pagamento do TikTok; a última coluna conta lives que o app viu só em parte.

### Posso trazer meus números do TikTok Studio?
Sim, de um arquivo. Baixe um CSV ou XLSX das páginas de análise do TikTok Studio e depois Analytics → Audience → From TikTok Studio → **Import from TikTok Studio…**. Confira a prévia: o app foi escrito sem uma amostra dos arquivos do TikTok, então mostra todas as colunas e pergunta o que cada uma é antes de guardar qualquer coisa. Os números importados são marcados como importados, e **Remove imported numbers…** os tira de novo. Veja o [guia](user-guide.md#numbers-from-tiktok-studio).

---

## 20. Ajudantes de live e ferramentas do apresentador

### Por que os seguidores de uma conta não estão sincronizando, e como vejo o que ela está fazendo?
Abra a conta → Followers. A linha embaixo da contagem diz o que está acontecendo: lendo agora (com um indicador girando, uma contagem em andamento e uma barra de progresso), quando a próxima leitura está prevista, ou por que está esperando (o TikTok não pode ser alcançado, o TikTok está limitando leituras de lista, o monitoramento está pausado, a lista está desligada ou é privada). As listas são relidas uma vez por dia por padrão; **Sync** lê agora. A barra lateral e o cabeçalho da conta mostram o mesmo enquanto qualquer verificação está rodando.

### Como sou avisado quando a sala está esvaziando?
O painel **Alerts** do co-pilot avisa quando os espectadores ou o ritmo do chat caem em uma certa proporção dentro de um certo tempo. Settings → Live helpers → Drop alerts define a proporção, o tempo, o período de silêncio depois de um aviso e se deve observar espectadores, chat ou ambos.

### Como sei quando chega um grande apoiador?
O co-pilot avisa uma vez quando alguém dos segmentos que você escolheu entra ou fala pela primeira vez, com um som opcional. Settings → Live helpers → Supporter arrives. O TikTok não envia todas as entradas em uma sala grande, então uma chegada pode aparecer no primeiro comentário ou presente da pessoa.

### O que é a linha embaixo da barra de batalha?
A diferença, a velocidade com que cada lado está pontuando e o que você precisa por minuto para empatar. Os segundos finais ficam destacados. Settings → Live helpers → Battles define a duração dessa janela.

### O que recebo depois de cada live?
Um resumo: os principais momentos, as maiores quedas de espectadores, qualquer novo nome entre seus maiores presenteadores e até cinco sugestões. Ele é salvo em Exports e aparece em Activity. Settings → Live helpers → After a live.

### Como coloco uma barra de meta, ranking ou presentes recentes no OBS?
Settings → Live helpers → **Overlays for OBS** e depois reinicie o app. Abra `http://127.0.0.1:8765/` para ver os endereços (barra de meta, ranking, presentes recentes, enquete e vencedor) e adicione um como fonte de Browser. Eles funcionam só neste PC e usam as cores da sua marca.

### Como vejo o que fica comigo depois da plataforma e da minha agência?
Settings → Goals & reports → Take-home: defina a parte da plataforma e a taxa da agência. Analytics → Overview mostra então o valor líquido ao lado do valor estimado.

### A meta da live pode subir sozinha?
Sim. Settings → Goals & reports → "Raise the live goal when it is reached", com o passo e um limite opcional.

### Como mando uma mensagem a um apoiador que sumiu?
Clique com o botão direito nele → **Copy a message for them**. Seu próprio modelo é preenchido e copiado; cole onde quiser enviar. O app não envia nada.

### Os posts impulsionam a próxima live, e que intervalo funciona melhor?
Analytics → Posts → **Posts and lives** compara a live depois de cada post com o seu normal, e mostra qual intervalo entre postar e entrar ao vivo deu mais certo, com quantos posts sustentam isso.

### Como me comparo com outro apresentador?
Analytics → Reports → **Rival**. Escolha o rival em Settings → Goals & reports, ou deixe vazio para o apresentador acompanhado com quem você divide mais espectadores. Ele também lista os presenteadores dele que nunca foram vistos nas suas lives.

### O que é a previsão?
Analytics → Overview → **Forecast** estima diamantes para as horas em que você planeja entrar ao vivo, a partir das suas lives recentes, com uma faixa provável. É uma estimativa, não uma promessa.

### Como oculto spam e marco palavras no co-pilot?
Settings → Live helpers → Spam and warn words. Uma mensagem repetida demais fica de fora das listas. "My warn words" é a sua própria lista; ela não diz nada sobre as regras do TikTok.

### O que é a visão de moderador?
O co-pilot sem valores em dinheiro, para quem ajuda na sala. Você também pode escolher quais painéis ele mostra.

### O app pode ler os presentes em voz alta enquanto estou ao vivo?
Sim, enquanto o co-pilot está aberto para aquela live. Clique no botão de alto-falante no co-pilot. Escolha o que é falado e o menor presente que merece uma linha. É ouvido só no seu PC; nada é enviado à live. Feche o co-pilot e ele para. Um PC sem voz instalada toca sons curtos no lugar.

### Como faço um sorteio justo?
Co-pilot → Giveaway. Defina a regra, leia-a em voz alta e pressione Draw. O vencedor é escolhido pela fonte aleatória segura do computador. "Copy proof" dá a hora, a regra, quantos participaram e o vencedor. Um novo sorteio é registrado como novo sorteio.

### O app pode publicar uma enquete ou um vencedor no chat?
Não. O app só lê uma live. A aba Poll mostra uma frase para dizer em voz alta e depois conta um voto por pessoa a partir do chat, enquanto o co-pilot estiver aberto com a enquete rodando.

### Como sou lembrado antes de uma live que planejei?
Menu do co-pilot → **Before you go live…**, ou o botão **Before you go live** na página Live da conta → Weekly plan. Adicione seus horários. O alerta vem 15 minutos antes; mude isso ao lado de "Remind me". Só vem enquanto o app está rodando.

### Outras ferramentas podem reagir a grandes presentes?
Settings → Live helpers → Gift-tier triggers. Uma linha é escrita em `Triggers/events.jsonl` na pasta de dados quando um presente atinge um nível, e enviada a `/api/events` quando os overlays estão ligados. Só neste PC.

---

## 21. Trabalhar em equipe

### Como deixo um ajudante usar o app do celular?
Settings → Phone app → **People who can connect**. Digite o nome, escolha **Full access** ou **View only** e pressione **Add a person**. Um link e um código são mostrados uma vez: a pessoa escaneia o código, ou você envia o link. Ela precisa estar na mesma rede do PC. Não dê a ninguém o seu próprio código. Veja [Compartilhe com ajudantes](phone.md#share-it-with-helpers-a-link-for-each-person).

### O que um ajudante só de visualização pode ver?
Tudo o que uma pessoa com acesso total pode ver: lives, chat, presentes, apoiadores, gravações, análises e notas de passagem de turno. View only limita o que a pessoa pode alterar, não o que pode ver. Ela não pode pausar, gravar, adicionar uma conta nem, a menos que você permita, escrever notas.

### Quem pode ler minhas notas sobre espectadores?
Só você, no PC, até você ligar Settings → Phone app → **Show notes about viewers in the phone app**. Vem desligado por padrão. Depois de ligado, todos pareados com o app do celular podem lê-las, e quem tem acesso total pode escrevê-las. As notas de passagem de turno de uma conta são diferentes: todos os pareados sempre podem lê-las.

### Como paro um ajudante?
Settings → Phone app → People who can connect → a lixeira ao lado do nome. O link dele deixa de funcionar e um celular que ele tenha aberto é cortado em segundos. Ninguém mais é afetado. **New link** dá a ele um link novo e encerra o antigo.

### Como envio ao apresentador um relatório de uma live?
Abra a live passada e pressione **Report** (ou Analytics → Host → Broadcasts → Export → **Report to send to the host…**). Save HTML dá um arquivo que abre em qualquer navegador e imprime em PDF; Copy text dá o mesmo para um app de mensagens. Ele cita espectadores e seus presentes, então envie só a quem deve ver isso.

### Os alertas podem ir para o Discord ou Telegram da minha equipe?
Sim, com seu próprio webhook do Discord ou bot do Telegram: Settings → Notifications → Alerts for a team. Cole um link de webhook do Discord, ou um token de bot do Telegram e o ID do chat, ligue e envie um teste. Escolha quais alertas vão para lá na tabela Events.

### O que um alerta do Discord ou Telegram envia, e quem o vê?
Só o texto dos alertas que você marcou: a conta, o que aconteceu e às vezes o nome ou as palavras de um espectador. Vai para o Discord ou Telegram, e todos naquele canal ou chat podem lê-lo. Nada é enviado enquanto o canal está desligado.

### O link do meu webhook do Discord ou o token do bot do Telegram está seguro no app?
Ele fica guardado no arquivo de configurações deste PC, digitado oculto e nunca escrito no log. O app o envia apenas aos endereços do próprio Discord e do Telegram. Trate-o como uma senha; se vazar, apague o webhook ou revogue o token.

### O que uma equipe deve combinar?
Quem pode ver os nomes e os presentes dos espectadores, para onde vão relatórios e alertas e quem apaga arquivos depois do uso. Uma lista curta está em [Privacidade quando uma equipe usa](phone.md#part-3-privacy-when-a-team-uses-it).
