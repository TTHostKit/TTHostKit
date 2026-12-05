# Guia do usuário

Cada página do TT HostKit, de cima para baixo no menu. Para respostas tarefa a tarefa ("como faço…?"), veja o [FAQ](faq.md).

## Sumário

1. [Como se orientar](#getting-around)
2. [Dashboard](#dashboard)
3. [Live](#live)
4. [Browse](#browse)
5. [Accounts](#accounts)
6. [Recordings](#recordings)
7. [Activity](#activity)
8. [Analytics](#analytics)
9. [O co-piloto e as ferramentas para uma live](#the-live-co-pilot-and-tools-for-a-live)
10. [Search](#search)
11. [Capturar e compartilhar](#capture-and-share)
12. [Settings](#settings)
13. [O app do celular](#the-phone-app)
14. [Trabalhar em equipe](#working-with-a-team)
15. [About e Logs](#about-and-logs)
16. [Gerenciamento de dados](#data-management)
17. [Ícone da bandeja](#tray-icon)
18. [Atalhos de teclado](#keyboard-shortcuts)
19. [Entrar no TikTok (opcional)](#signing-in-to-tiktok-optional)
20. [O que os números cobrem e o que não cobrem](#what-the-numbers-do-and-do-not-cover)
21. [Dados de outras pessoas](#other-peoples-data)

## Como se orientar

### O menu

O menu à esquerda tem dois grupos. **Monitor**: Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search. **App**: Settings e About. Acima dele, **Jump to…** encontra qualquer coisa enquanto você digita.

Na parte de baixo da barra lateral, um cartão diz o que o app está fazendo (Watching, Someone is live, Recording, Paused, Offline ou Do not disturb) e quantas contas estão ao vivo e sendo gravadas. Abaixo dele há quatro botões:

| Botão | O que faz |
|---|---|
| **Pause** / **Resume** | Para e reinicia todas as verificações |
| **Capture** | Abre o menu Capture: captura de tela, gravação, modo de apresentação |
| **Quiet** | Não perturbe: as verificações continuam, os alertas param |
| **Light** / **Dark** | Troca o tema |

O alfinete no topo da barra lateral a mantém aberta ou a deixa encolher para ícones; encolhida, ela se abre quando você aponta para ela.

Você pode tirar do menu as partes que nunca usa: veja [Show these areas](#show-these-areas).

**Menu à esquerda ou à direita.** O botão ao lado do alfinete, no topo do menu, o move para o outro lado. A mesma escolha está em Settings → General → **Sidebar side**: Left, Right ou Follow the language (a direita para árabe e urdu, a esquerda para todos os outros idiomas). Ele muda na hora, sem reiniciar.

### Back and Forward

*Alterado na 2.3.1 (5 de dezembro de 2026): a fileira de páginas anteriores saiu; clique com o botão direito em **Back** para ver as páginas recentes. Enquanto uma conta está escolhida, o início da barra diz isso ("Showing @… only") com **Show all accounts**. A configuração da barra Back e Forward agora oculta só Back e Forward: o seletor de conta sempre fica.*

Uma barra no topo de cada página mostra de onde você veio: as últimas páginas e, depois, a página atual em negrito. Clique em uma página anterior para voltar direto a ela. **Back** e a seta para a frente ficam no canto superior direito. Cada página volta como você a deixou: a mesma conta, a mesma aba e o mesmo ponto da página. **Alt+Left** e **Alt+Right**, e os botões laterais de voltar e avançar do mouse, fazem o mesmo (no Browse, esses botões voltam e avançam na página da web). Settings → General → **Back and Forward bar** oculta a barra; as teclas e os botões do mouse continuam funcionando.

### Uma conta ou todas

*Alterado em 5 de dezembro de 2026, após a 2.3.0: Activity, Recordings, Search e Analytics não têm mais uma caixa de conta própria; o seletor no topo é o único. Enquanto ele mostra All accounts, Analytics indica ao lado do título a conta que está mostrando.*

O **account switch** no topo de cada página, ao lado de Back, diz de quem são os números que o app mostra: **All accounts** ou uma conta. Escolha uma e todas as páginas a seguem: os cartões e contadores do Dashboard, Activity, Recordings, Search, a lista da página Live e Analytics. O seletor fica destacado enquanto uma conta está escolhida, e o **✕** ao lado dele volta para todas as contas. Escolher uma conta na caixa de conta de Activity, Recordings, Search ou Analytics também ajusta o seletor. A página Accounts mantém a lista inteira e mostra a conta escolhida. Os alertas continuam chegando para todas as contas. A escolha é lembrada quando o app fecha.

### Quatro hábitos que funcionam em qualquer lugar

1. **A seta e os três pontos.** Em uma tabela, cada linha tem no fim uma seta que a abre e três pontos que abrem o menu dela. Clique duplo e Enter também abrem. Um único clique apenas seleciona a linha.
2. **Clique com o botão direito.** Toda conta, pessoa, live passada e entrada de atividade tem um menu com todos os caminhos até ela. É o mesmo menu que os três pontos abrem.
3. **Ctrl+K.** "Jump to…" encontra qualquer conta, espectador, seguidor, página ou ação enquanto você digita.
4. **Passar o mouse.** Cada botão e configuração tem uma dica de uma linha.

![Ir a qualquer lugar](images/dark_jump.png)

### Listas e tabelas

Listas longas mostram 100 linhas por vez, com **Show more** embaixo. As páginas se reorganizam para caber em uma janela pequena: fileiras de botões quebram e painéis lado a lado se empilham.

**As pessoas aparecem com a foto** ao lado do nome em todas as tabelas, ou com a inicial quando nenhuma foto foi salva. Palavras que classificam uma linha em um tipo, como "regular", "rising", "finished" ou "above", aparecem como pequenas etiquetas coloridas. Um traço (–) significa que o app não tem o número, não que seja zero.

**Exporte qualquer lista.** Clique com o botão direito em qualquer lista ou tabela e escolha **Export this list (CSV)** ou **Copy this list**. A lista inteira é salva, não só as linhas visíveis, na pasta `Exports`. Muitas listas também têm um botão **Export**.

**A cor diz como um número está.** Um valor que traz um veredito aparece na cor dele, e a palavra sempre fica ao lado: verde para acima do seu normal, uma alta ("+12%") ou um post decolando, vermelho para abaixo do seu normal ou uma queda ("−8%"). Os cartões de números do Dashboard e do Analytics também têm borda e número coloridos: no Dashboard, vermelho quando uma conta está ao vivo ou não pode ser verificada, âmbar quando outra coisa pede a sua atenção, verde quando está tudo bem e gravações foram feitas; no Analytics, verde ou vermelho conforme a mudança em relação ao período anterior.

**Só linhas inteiras.** Uma linha que não cabe inteira na borda de cima ou de baixo de uma tabela ou lista não é desenhada até caber, e a roda do mouse para na borda de uma linha. Uma tabela mais larga que o painel rola para os lados, e apontar para uma célula com o texto cortado mostra o texto inteiro.

**Ordenar e dimensionar.** Clique no título de uma coluna para ordenar a lista inteira (de novo para inverter, uma terceira vez para desfazer). Arraste a borda de um título para dimensionar uma coluna, e o espaço entre dois painéis para redimensioná-los. O app lembra onde você deixou um divisor.

**Detalhes.** Clique com o botão direito em uma linha → **Details** para ver o que está por trás dos números dela: os presentes e comentários de uma pessoa, quem enviou um presente, o que aconteceu em um destaque, como foi uma batalha.

![Details: os presentes de uma pessoa em uma live](images/dark_details.png)

### Contas fixadas

Abra uma conta e pressione **Pin**, ou clique nela com o botão direito em qualquer lugar → **Pin to the top of every list**. Uma conta fixada vem primeiro em toda lista de contas do app, com um pequeno alfinete ao lado do nome. Fixe quantas quiser; **Unpin** nos mesmos lugares.

## Dashboard
![Dashboard](images/dark_dashboard.png)

Sua tela inicial. Ela cumprimenta você e, no canto superior direito, tem **Customise**, **Add account** e **Check all**.

*Alterado na 2.3.1 (5 de dezembro de 2026): **Needs attention** mostra **All good** quando nada precisa de atenção, e um clique em **Live right now**, **Recorded** ou **New posts** abre Live, Recordings ou Activity. **Check all** agora é um botão comum.*

**Quatro contadores** vêm primeiro: ao vivo agora, gravadas em 7 dias, posts novos em 7 dias e quantas coisas precisam da sua atenção. Aponte para **Needs attention** para ler quais são.

Abaixo deles, a página é um conjunto de seções. Uma seção só aparece quando tem algo para mostrar.

| Seção | O que mostra |
|---|---|
| **Live now** | Todos que estão ao vivo, cada um com um botão **Watch**. Clique com o botão direito em uma linha para o menu da conta. |
| **Recorded and missed** | As gravações mais novas com duração e tamanho; clique em uma para reproduzi-la com o chat. Abaixo delas, qualquer live dos últimos 7 dias que não foi gravada, com o motivo. |
| **Last live against usual** | Para cada conta, os diamantes, o pico de espectadores e a duração da live encerrada mais recente, marcados como acima, abaixo ou normal. Clique em uma linha para abrir essa live. |
| **This week** | Diamantes e, se você ligou, o valor líquido, das contas que receberam presentes nos últimos 7 dias. |
| **Supporters to thank** | Os maiores presenteadores das lives mais recentes. **Copy thank-you list** copia os nomes como texto simples. |
| **Space left** | Espaço livre no disco que guarda seus dados, com um aviso antes que a gravação pare, e um botão **Manage data**. |
| **Follower trend** | Um gráfico de uma conta em 24 horas, 7 dias, 30 dias ou todo o período. |
| **Recent activity** | Os eventos mais recentes. Clique com o botão direito em um para rever o momento ou abrir a conta; **View all** abre Activity. |

"Normal" é o valor do meio das dez lives anteriores daquela conta. Uma live conta como acima ou abaixo a partir de 40% a mais ou a menos que ele, e com menos de três lives anteriores a seção diz que ainda não há dados suficientes.

**Customise** oculta seções e muda a ordem delas: desmarque uma para ocultá-la, arraste ou use **Move up** e **Move down**. **Reset** nessa janela traz tudo de volta. A tela Home do app do celular mostra as mesmas seções na mesma ordem.

## Live
![Live](images/dark_live.png)

Dois trabalhos em uma página: ver quem está ao vivo agora e rever lives passadas.

### A lista à esquerda
Todas as contas que você acompanha. **Live now** vem primeiro, com há quanto tempo estão ao vivo, quantos estão assistindo e uma marca REC durante a gravação. **Offline** vem em seguida, com quando cada uma esteve ao vivo pela última vez e quantas das lives dela estão salvas. As contas fixadas lideram cada grupo. A busca fica no canto superior direito; clique com o botão direito em uma conta para o menu dela.

### Assistir a uma live
Escolha uma conta ao vivo. O vídeo toca à esquerda e as abas ficam à direita. Em uma janela estreita, as abas passam para baixo do vídeo. Quando as abas têm pouco espaço, os nomes encurtam e depois só os símbolos aparecem; aponte para um símbolo para ver o nome.

| Aba | O que mostra |
|---|---|
| Chat | Comentários, presentes, follows e entradas conforme acontecem. Clique em um nome para o menu dessa pessoa. |
| Gifts | Todos os presentes, do mais novo para o mais antigo. |
| Top gifters | Todos que deram presentes desde que o app se conectou: diamantes, presentes e participação. |
| Ranking | O ranking do próprio TikTok para a sala. O TikTok envia os primeiros do momento; o app guarda todos que ele classificou. |
| People | Todos que foram vistos na sala e o que cada um fez. Filtre por papel ou busque por nome. |
| Guests | Quem está na tela com o anfitrião. Os nomes aparecem quando o TikTok ou o chat os revela. |
| Stats | Assistindo agora, pico, total de espectadores, tempo ao vivo, comentários, presentes, diamantes, presenteadores, follows e curtidas. |

![Barra de batalha: uma batalha de equipes, um contra um, quatro lados e uma batalha encerrada](images/battle_bars.png)

Acima do vídeo:

1. **Battle bar.** Em uma batalha: os dois placares, a divisão, o tempo restante e os maiores apoiadores de cada lado, depois o resultado. Em uma batalha de equipes, cada equipe é um lado, com o nome dos seus anfitriões e os pontos de cada anfitrião embaixo. Três ou mais lados aparecem como uma lista classificada.
2. **Game board.** Em uma live com vários convidados: os pontos de todos na tela, do melhor para o pior, com o anfitrião marcado.

Controles no cabeçalho do visualizador: silenciar e volume, **Record**, **Mark** (Ctrl+M) para marcar um momento, o co-piloto, abrir no Browse e fechar.

**Before you go live** na página Live de uma conta abre sua lista de verificação e seu plano semanal. Veja [Before you go live](#before-you-go-live).

### Lives passadas
![Lives passadas de uma conta](images/dark_live_past.png)

Escolha qualquer conta e selecione **Past lives** (é a única visualização de uma conta offline). Cada live salva é uma linha com data, duração, pico de espectadores, diamantes, presenteadores, comentários e se existe uma gravação. Clique em um título para ordenar e use a caixa para encontrar uma live. Pressione a seta no fim de uma linha (ou clique duplo, ou Enter) para abrir a live, e os três pontos para o menu dela.

![A aba Stats de uma live passada](images/dark_pastlive_stats.png)

Uma live passada tem quatro abas:

1. **Replay.** A gravação com todo o resto se movendo junto. Veja abaixo.
2. **Stats.** Seis números principais, um gráfico minuto a minuto, as batalhas e os jogos dessa live e os destaques.
3. **Gifts.** Maiores presenteadores, maiores presentes e tipos de presente da live inteira.
4. **People.** Todos que foram vistos, os que mais conversaram, convidados e novos seguidores.

Abra um presente, um convidado, uma batalha ou um destaque nessas abas (seta ou clique duplo) para levar o Replay a esse momento. **Report** gera uma página sobre essa live para enviar ao anfitrião: veja [Um relatório de uma live para enviar](#a-report-of-a-live-to-send).

### Replay
![Replay com o chat se movendo junto](images/dark_replay.png)

O Replay tem o mesmo layout do visualizador ao vivo, com as mesmas sete abas na mesma ordem. Cada aba mostra a live como ela estava no momento reproduzido, então Top gifters, Ranking, Guests e Stats mudam enquanto a gravação toca, e a barra de batalha e o painel de jogo aparecem acima do vídeo quando estavam ativos.

1. **Timeline.** O roxo mostra os trechos gravados. Marcas amarelas são os maiores presentes, azuis são convidados entrando e vermelhas marcam o início ou o fim de uma batalha. Uma legenda sob a barra dá o nome de cada cor, com uma contagem. Aponte perto de uma marca e uma legenda acima da barra diz o horário e o que ela é; clique para ir até lá. Um clique em uma marca começa três segundos antes dela, para você ver acontecer. Clique em qualquer outro ponto para ir até ele, ou arraste.
2. **Aba Chat.** Filtre por tudo, chat, presentes ou follows, convidados e batalhas. Busque por palavra ou pessoa. Clique em uma linha para ir até lá. **Follow the video** mantém a lista no momento atual.
3. **Controles.** Reproduzir, voltar e avançar 10 segundos, velocidade de 0,5× a 4×, volume e abrir o arquivo.
4. **Várias gravações** de uma mesma live são unidas em uma única linha do tempo. Onde não há gravação, o chat e os presentes continuam sem vídeo.
5. **Nenhuma gravação?** O Replay percorre o chat e os presentes no próprio relógio.

![A linha do tempo do Replay: uma legenda sobre uma marca e a chave de cores sob a barra](images/dark_replay_timeline.png)

![Maiores presenteadores no momento reproduzido](images/dark_replay_gifters.png)

**Whole live.** A última aba é a que não se move com o vídeo. Ela cobre a live do começo ao fim:

1. Dez números: tempo ao vivo, pico e total de espectadores, diamantes e o valor estimado deles, presentes, presenteadores, comentários, novos follows e curtidas.
2. **What stands out**: o maior presenteador e a participação dele, quão poucas pessoas deram metade dos diamantes, o maior presente, o minuto mais movimentado e quanto foi dado durante as batalhas.
3. **Top gifters, whole live**: todos que deram presentes, classificados, com participação, presentes, maior presente e primeiro presente.
4. **How gifting was spread**: a participação dos 1, 5 e 10 maiores presenteadores, presentes por tamanho e a participação dada nos primeiros e nos últimos dez minutos.
5. **Biggest gifts**, **Gift types**, o gráfico minuto a minuto, **Battles**, **Games on screen**, **Most active in chat** e **Highlights**.

Abra uma linha para reproduzir esse momento. Na aba Top gifters, alterne entre **Up to this moment** e **Whole live**.

![A live inteira, do começo ao fim](images/dark_replay_whole.png)

O Replay continua rápido em lives muito movimentadas: uma com mais de 100.000 momentos salvos abre em menos de um segundo.

### Um clipe com legendas
No Replay, **Clip with captions…** corta um trecho da gravação, de até dez minutos, como um vídeo vertical (1080×1920) com o chat daquele trecho gravado na imagem e os presentes como linhas em destaque. Escolha a posição (em cima, no meio ou embaixo, longe dos botões do próprio TikTok), o tamanho, uma caixa escura atrás de cada linha e quantas linhas aparecem ao mesmo tempo.

O que ele não faz: as legendas são o chat, não o que foi dito. O app não transforma fala em texto. O botão só aparece quando a live foi gravada, e precisa do ffmpeg. A gravação em si não é alterada, e um clipe nunca substitui um mais antigo. Os clipes são salvos em `Clips/<account>` na pasta de dados.

![Fazer um clipe com legendas: o trecho, a posição e o tamanho](images/dark_clip_captions.png)

### Um relatório de uma live para enviar

Abra uma live passada e pressione **Report**; no Analytics é Host → Broadcasts → **Export** → **Report to send to the host…**. Você recebe uma página sobre essa live: quando foi e quanto durou, pico e média de espectadores, diamantes e o valor estimado deles (e o valor líquido, quando ligado), novos seguidores e comentários; quem agradecer (maiores presenteadores, pessoas que deram pela primeira vez, apoiadores que voltaram); os maiores presentes, convidados e resultados de batalhas; o que repetir; e como a live se comparou com o normal da conta.

**Save HTML** salva em um único arquivo que abre em qualquer navegador, também no celular. Para fazer um PDF, abra-o em um navegador e imprima. **Copy text** coloca o mesmo relatório na área de transferência como texto simples, para um app de mensagens. **Summary card** gera a imagem de resumo. Enquanto **Digest after every live** está ligado (Settings → Live helpers, ligado por padrão), o relatório também é salvo sozinho na pasta Exports depois de cada live que o app acompanhou, e o alerta "After the live" tem um botão **Report** que o abre.

O relatório cita espectadores e o que eles deram. Envie-o apenas a quem deve ver isso. O app não o envia a ninguém: quem envia é você. Ele é feito com o que o app viu enquanto estava conectado; onde há pouco para comparar, ele diz "not enough yet".

![Um relatório de uma live, pronto para enviar ao anfitrião](images/dark_live_report.png)

## Browse
Um navegador completo do TikTok dentro do app, baseado no Chromium. Suas contas acompanhadas ficam à esquerda; clique em uma para abrir o perfil e alterne entre perfil, vídeos e live. Clique em um vídeo para reproduzi-lo no painel à direita, onde você também pode salvá-lo. A barra de endereço aceita qualquer link do TikTok.

## Accounts
![Accounts](images/dark_accounts.png)

A lista à esquerda mostra cada conta com a tendência de seguidores e uma etiqueta para Live, Issue, Pending ou Disabled. As contas fixadas vêm primeiro. Clique com o botão direito em uma conta para o menu dela.

**Add account** aceita @usernames e links de perfil do TikTok, um ou vários, e nada mais. Enquanto você cola, a caixa diz quais contas vai adicionar e quais trechos não são um nome de usuário. Só contas públicas podem ser acompanhadas, e nenhum login é usado.

Para a conta selecionada:

1. **Cabeçalho:** nome, @username, bio, seguidores, seguindo, curtidas e posts, e **Pin**.
*Alterado na 2.3.1 (5 de dezembro de 2026): os botões são **Watch live** (durante a live), **Check now**, **More** e o interruptor **Monitoring**. **More** reúne **Browse their TikTok**, **Overrides…** e **Stop watching and remove…**; a lixeira ao lado do interruptor saiu.*

2. **Botões:** **Check now**, **Watch live** (enquanto ao vivo), **Browse**, **Overrides**, o seletor **Monitoring** e a lixeira.
3. **Overview:** a nota de passagem de turno, o histórico de seguidores e os posts mais recentes.
4. **Posts & stories:** tudo o que foi salvo. Clique com o botão direito para Open, Save a copy, Show in folder, Download now, Download all not yet saved, Open in browser tab e Copy link.
5. **Recordings:** as lives gravadas desta conta. Abra uma para reproduzi-la com o chat e os presentes. As gravações de todas as contas juntas estão na página [Recordings](#recordings).
6. **Chat logs:** o chat salvo de cada live conectada. Selecione e pressione Delete para remover; vão para a Lixeira. O chat de uma live cuja gravação está marcada como Keep for ever é deixado em paz, a menos que você diga o contrário.
7. **Followers** e **Following:** as listas salvas, 100 por vez, com busca, **Current** e **No longer listed**, **Sync** e **Export CSV**. A lista se ajusta ao tamanho da janela.

**Overrides** dá a uma conta os próprios horários de verificação, gravação, downloads e alertas.

**A nota de passagem de turno** é uma nota curta "para quem assume em seguida": o que está planejado, o que observar. Todos os pareados com o app do celular podem lê-la. Veja [Trabalhar em equipe](#working-with-a-team).

*Alterado na 2.3.1 (5 de dezembro de 2026): remova uma conta com **More** → **Stop watching and remove…**; o resto é como abaixo.*

**Remover uma conta** (a lixeira) pergunta antes. A caixa abre na hora e conta os arquivos da conta em segundo plano; depois oferece **Also remove its library** com o número de arquivos e o tamanho deles. Marque e os posts, stories, gravações, logs de chat, clipes e exportações dela vão para a Lixeira. Uma pasta que guarda gravações marcadas como Keep for ever fica onde está, e o mesmo vale para pastas compartilhadas com outra conta.

## Recordings

![Recordings: todas as gravações de todas as contas em uma lista](images/dark_recordings.png)

Todas as gravações de todas as contas em uma lista, da mais nova para a mais antiga. Busque por nome de conta ou data (um dia da semana também funciona), ou escolha uma conta no topo. As colunas são conta, data, duração, tamanho, status e arquivo.

| Para isto | Como |
|---|---|
| Reproduzir com o chat e os presentes | **Play**, a seta, clique duplo ou Enter |
| Abrir no seu próprio player de vídeo | Os três pontos → **Open in your video player** |
| Encontrar o arquivo | **Show in folder** |
| Protegê-la de toda limpeza | **Keep for ever** |
| Reproduzir ou salvar no celular | Os três pontos → **Send to phone…** |
| Excluí-la | **Delete**, ou a tecla Del. Ela vai para a Lixeira depois de uma pergunta |

**Keep for ever.** Nenhuma limpeza, manual ou automática, remove uma gravação mantida, o chat e os presentes da live dela, nem uma imagem feita a partir dela. "Recordings to keep per account" também a ignora. Excluir uma gravação mantida manualmente pergunta antes, citando-a pelo nome.

**Send to phone…** mostra um código. Escaneie-o com um celular pareado com o app do celular e na mesma rede Wi-Fi: a gravação toca lá, e o navegador do celular pode salvá-la. O código não contém chave, então um celular que não está pareado é convidado a parear primeiro. Precisa do app do celular ligado (Settings → Phone app).

### Status e lives perdidas

A segunda aba da página, e a faixa ao lado das abas, respondem a "a gravação está funcionando?".

**Recording status** diz **Recording**, **Armed** (as lives serão gravadas sozinhas) ou **Not armed**, em uma frase, com o espaço livre no disco das gravações. **Accounts** lista cada conta como gravada sozinha ou não, com o motivo. Um problema, como ffmpeg ausente ou disco cheio, aparece com um botão que o resolve.

**Missed lives** lista três tipos:

| Tipo | Significado | Alerta? |
|---|---|---|
| **Not recorded** | Uma live aconteceu e nenhuma gravação foi feita, por exemplo porque o disco estava cheio, o ffmpeg não foi encontrado ou o app não conseguiu entrar | Sim |
| **Recorded in part** | A gravação começou tarde, foi interrompida ou atingiu a duração máxima. A entrada diz quanto está faltando | Sim |
| **May have been missed** | O app não pôde verificar por vinte minutos ou mais: estava fechado, o PC estava suspenso, a verificação estava pausada, ou o TikTok não pôde ser acessado ou estava limitando as verificações | Não, só listada |

O que ele não consegue fazer: o app não tem como saber se alguém entrou ao vivo enquanto ele não estava em execução. "May have been missed" diz quando ele não estava olhando, não que uma live aconteceu. Uma conta com a gravação desligada aparece como "Recording was off for this account", sem alerta.

![Status da gravação e a lista de lives perdidas](images/dark_recordings_status.png)

## Activity
A linha do tempo de tudo o que o app percebeu. Filtre por tipo (Live, Posts, Profile, Guests & audience, System), por conta, por período ou por texto. Abra uma entrada pela seta ou com um clique duplo. Os três pontos, ou um clique com o botão direito, dão **Replay this moment of the live**, os presentes e as pessoas da live, o post ou o arquivo e submenus para a pessoa e a conta envolvidas.

## Analytics

Para anfitriões e editores. Tudo aqui é calculado a partir de lives às quais o app estava conectado, então acompanhe a sua própria conta para ter os seus números. Escolha a conta no canto superior direito.

A página tem uma barra que todas as visualizações obedecem: o **período**, se deve **comparar com o período anterior**, quanto **vale um diamante** e a **Goal** mensal da conta. Abaixo dela há seis lentes.

| Lente | Visualizações |
|---|---|
| **Overview** | Overview, Goals, Forecast |
| **Host** | Broadcasts, Scorecard, What to repeat, Length, Best times, Battles, Chat topics |
| **Posts** | Scoreboard, Growth, Best time to post, Post by post, Posts and lives |
| **Gifters** | Over time, Gifters, Gifts, Gift timing, Lifecycle, Win back, Supporters, Thank-you list |
| **Audience** | Funnel, Loyalty, Followers, New followers, Guests, Shared audience, From TikTok Studio |
| **Reports** | Reports (relatório de uma página, PDF, retrospectiva do ano), Hosts side by side, Rival, Income by month |
| **Explore** | Fatie as lives salvas como quiser (veja [Explore](#explore-slice-and-dice)) |

Cada visualização responde a uma pergunta e tem a mesma forma: a resposta em uma ou duas frases, os números principais, um gráfico e depois as tabelas. As tabelas ordenam, exportam e abrem Details como todas as outras.

![Visão geral do Analytics](images/dark_analytics_overview.png)

**Summary.** Cada lente abre no seu **Summary**, a primeira aba da fileira: as duas ou três respostas principais dessa lente com o número principal, um gráfico e uma lista de todas as visualizações da lente com o que cada uma diz. **See more** sob uma resposta, ou **Open** ao lado de uma visualização, mostra essa visualização completa. O resumo é calculado em segundo plano, então a página abre na hora e avisa enquanto ele trabalha.

![Resumo de uma lente: as respostas principais, um gráfico e todas as visualizações da lente](images/dark_analytics_summary.png)

**Em uma janela estreita** a barra e as abas continuam em uma linha cada. Um controle que não cabe vai para **More** no fim da barra; as abas que não cabem esperam em **More views**, e as lentes em **More lenses**. Nada é removido.

**O período** pode ser todo o período, os últimos 7, 30 ou 90 dias, este mês, o mês passado, este ano, ou **Custom dates…** para duas datas quaisquer.

**Host → Broadcasts** é a lista de lives: uma linha por live salva com data, duração, pico de espectadores, diamantes, presenteadores, comentários e se há gravação. Clique em uma linha para ver o relatório dela embaixo; pressione a seta no fim da linha (ou clique duplo, ou Enter) para abrir a live com o replay, e os três pontos para o menu dela. A mesma lista é usada em todo lugar em que o app lista lives passadas.

**Gifters → Over time** é o ato de dar presentes ao longo do período, dividido em dias, semanas ou meses (escolhido para você, ou escolha com **Steps**): diamantes, valor, presentes, presenteadores e o maior presenteador de cada etapa, depois quem deu ao longo do período. Mude **This account** para **All accounts together** para somar todas as contas. Abaixo, cada conta que você adicionou aparece lado a lado, etapa por etapa e no total, cada uma com o próprio valor do diamante.

![Presentes ao longo do tempo](images/dark_analytics_giving.png)

<table>
<tr>
<td><img src="images/dark_analytics_winback.png" alt="Win-back list"></td>
<td><img src="images/dark_analytics_cohorts.png" alt="Loyalty by week"></td>
</tr>
<tr>
<td><img src="images/dark_analytics_repeat.png" alt="What to repeat"></td>
<td><img src="images/dark_analytics_timing.png" alt="Gift timing"></td>
</tr>
</table>

Algumas das visualizações e a pergunta que cada uma responde:

| Visualização | O que responde |
|---|---|
| Host → Broadcasts | Como foi uma live? Relatório, destaques, clipes, Replay, vídeo de destaques e exportações. |
| Host → Scorecard | Como estão indo minhas lives no geral? Conclusões, oito números principais com a variação, um gráfico live a live, todas as lives em uma tabela, fidelidade do público e o histórico de batalhas. |
| Host → Best times | Quando minhas lives vão melhor? Um mapa de calor de semana por hora. |
| Gifters → Gifters | Quem dá presentes e como isso está mudando? Todos os presenteadores com segmento e tendência, em alta, sumindo, novos presenteadores e quem volta. |
| Gifters → Gifts | O que eu recebo? Totais e valor, tipos de presente, tamanhos, horários, sequências e segmentos. |
| Gifters → Supporters | Quem aparece? Todos que deram presentes ou conversaram, com notas e **Gone quiet**. |
| Audience → Followers | Qual live ou post trouxe seguidores, e qual foi seguido de perdas? |
| Audience → Guests | O que aconteceu enquanto cada convidado estava na tela? Quais anfitriões compartilham um público? |
| Reports → Rival | Como me comparo com outro anfitrião que acompanho? |

![Scorecard](images/dark_scorecard.png)

![Painel de presenteadores](images/dark_gifters.png)

### Posts: scoreboard, growth e best time

A lente **Posts** é feita com o que a verificação de posts já salva: as visualizações e curtidas públicas de cada post recente, anotadas cerca de uma vez por hora durante os primeiros 14 dias dele (Settings → Posts → Performance). Nada extra é buscado, e os stories não são contados.

| Visualização | O que mostra |
|---|---|
| **Scoreboard** | Cada post com visualizações, curtidas e taxa de curtidas, e as visualizações após 1 hora, 24 horas e 7 dias. Cada uma das três é marcada como **above**, **below** ou **usual**. |
| **Growth** | Se cada post ainda está **still growing** ou **finished**, quando um post encerrado estabilizou, como um post recente está indo em relação ao seu normal agora e uma curva de visualizações desde a publicação para os posts mais novos. |
| **Best time to post** | Dia da semana e hora da publicação em relação às visualizações em 24 horas. |

**Comentários, compartilhamentos e engajamento.** As mesmas leituras agora também anotam os comentários e compartilhamentos de cada post, a partir da listagem que a verificação de posts já busca. O Scoreboard os mostra em três colunas no fim da tabela, **Comments**, **Shares** e **Engagement** (curtidas, comentários e compartilhamentos somados e divididos pelas visualizações, a partir de 100 visualizações), com um cartão para cada um acima. Um post lido apenas antes desta versão mostra – para eles, nunca 0.

![Scoreboard de posts: cada post em relação ao normal da conta](images/dark_analytics_scoreboard.png)

Como lê-los:

1. **Seu normal** é o valor do meio, na mesma idade, dos 20 outros posts mais recentes da conta. Um post só é chamado de acima ou abaixo quando pelo menos 5 outros posts têm uma leitura nessa idade; até lá mostra só o número. Acima é pelo menos 1,25 vez o normal, abaixo no máximo 0,8 vez.
2. **Um traço (–) significa desconhecido.** As leituras são feitas com cerca de uma hora de intervalo, então "visualizações após 24 horas" é calculado entre as leituras dos dois lados. Quando nenhuma leitura está perto o bastante, como em um post que já era antigo quando você adicionou a conta ou um publicado com o app fechado, o app mostra – e não adivinha.
3. **Finished** significa que as últimas 24 horas de leituras acrescentaram menos de 2% às visualizações do post. Com menos de 24 horas de leituras, um post está **too new to say**.
4. **Melhor dia e melhor hora** só são citados quando pelo menos dois dias (ou horas) têm 3 posts cada; caso contrário a visualização diz "not enough posts yet". Dia e hora são os do seu computador. Mostra quando seus posts foram bem, não por quê.
5. **Taxa de curtidas** é curtidas divididas por visualizações, mostrada a partir de 100 visualizações.

Os três números (5 posts para um normal, 3 posts para um dia ou hora e o múltiplo abaixo) estão em Settings → Goals & reports → Analytics.

**Um post está decolando.** Quando um post com entre 1 hora e 3 dias tem pelo menos 100 visualizações e pelo menos 3 vezes as visualizações que seus posts costumam ter na mesma idade, o app avisa uma vez sobre esse post, no PC e no celular, e o adiciona a Activity. Os seletores de pop-up e de celular estão em Settings → Notifications → **A post is taking off**. O múltiplo pode ser definido por conta. O alerta precisa de uma leitura recente, então só chega enquanto o app está em execução.

As mesmas três visualizações estão no app do celular em **Insights**: Posts, Post growth e Best time to post.

### Explore: fatiar e cruzar

![Explore: diamantes por dia da semana e hora do dia, como mapa de calor](images/dark_insights_explore.png)

**Explore** responde a perguntas que nenhuma visualização fixa faz. Escolha o que contar (presentes, comentários, follows, compartilhamentos ou lives), como somar (contagem, diamantes, valor, pessoas diferentes, por live ou participação do total), o que é cada linha e, se quiser, o que é cada coluna. A conta e o período são os da barra, como em qualquer outra visualização.

| Linhas e colunas podem ser | |
|---|---|
| Tempo | Dia da semana, hora do dia (faixas de quatro horas), hora, dia, semana, mês, a live, minutos desde o início da live (em passos de dez) |
| Pessoas e presentes | Pessoa, segmento de presenteador (whale, regular, new…), presente, tamanho do presente |
| O que estava acontecendo | Durante uma batalha (sim ou não), convidado na tela (sim ou não) |

1. **Duas dimensões aparecem como mapa de calor**: quanto mais escura a célula, maior o número, com totais no fim de cada linha e coluna. Uma dimensão aparece como barras. **Show as** muda para a tabela simples a qualquer momento.
2. **Clique em uma célula, uma barra, uma linha ou uma coluna** e **Behind the numbers** lista os presentes, comentários ou follows que a compõem. Clique duas vezes em um para reproduzir esse momento no Replay; clique com o botão direito em uma pessoa para o menu dela.
3. **Filters**: durante batalhas ou fora delas, com convidado ou sem, presentes de pelo menos tantos diamantes, uma pessoa, um presente. **Clear filters** mostra tudo de novo.
4. **Comparado com o período anterior**: quando a barra compara, o resumo diz como o total mudou, e uma fatia por uma dimensão que não é uma data ganha as colunas **Period before** e **Change**.
5. **Views**: seis modelos iniciais (quando os diamantes chegam, presentes ao longo de uma live, quem dá presentes em batalhas, tipos de presente por mês, chat por hora do dia, segmentos e convidados) e as visualizações que você salva com **Save view**. Clique com o botão direito em uma sua para renomear, substituir ou excluir. A fatia exibida é lembrada quando o app fecha.
6. **Export** salva a tabela da fatia como um arquivo CSV.

"Stands out" cita a maior célula quando ela é pelo menos uma vez e meia a célula do meio; diz onde olhar, não por quê. Um fato sem nada para uma dimensão (um comentário não tem presente) é listado em –. Só as lives salvas são contadas.

### Thank-you list

**Gifters → Thank-you list** é feita depois de cada live, para a live mais recente do período da barra. Ela lista os maiores presenteadores e o que enviaram, pessoas que deram presentes pela primeira vez, apoiadores que voltaram depois de perder três lives ou mais, pessoas que deram presentes em três ou mais lives seguidas, novos seguidores e convidados. Três botões **Copy** colocam texto pronto na área de transferência: um curto para uma legenda, um mais longo para um comentário fixado e só os @handles.

Os nomes são como cada espectador os escreveu. "First time" e "back" são julgados em relação às lives que o app salvou, não às que ele não gravou. O app não publica nada: você cola o texto onde quiser.

### Income by month

**Reports → Income by month** soma cada mês de um ano: lives, horas ao vivo, diamantes, o valor estimado deles ao seu valor do diamante e, quando **Show take-home money** está ligado (Settings → Goals & reports → Take-home), a parte da plataforma, a taxa da agência e o que sobra. Mostra o ano em que termina o período da barra. **Save as a spreadsheet (CSV)** e **Save a page to print** gravam a tabela na pasta Exports com o valor do diamante, as participações, a moeda, a data e as contas indicados no topo.

São estimativas feitas a partir dos presentes que o app viu em lives salvas. Não são os valores de pagamento do TikTok. Uma live que o app não gravou está ausente, e uma live que ele viu só em parte é parcial: a última coluna conta as lives de um mês em que o app perdeu a conexão, não ouviu nada por cinco minutos ou mais, ou parou antes do fim. O app não sabe dizer quando entrou em uma live depois de ela ter começado.

![Income by month: uma estimativa feita a partir dos presentes que o app viu](images/dark_analytics_income.png)

### Números do TikTok Studio

**Audience → From TikTok Studio** mostra números que o dono da conta baixou do TikTok, ao lado do que o app mediu por conta própria. O app não entra no TikTok para isso; você escolhe o arquivo baixado.

1. No TikTok Studio (na web, conectado como o dono da conta), abra as páginas de analytics. Cada uma tem um modo de baixar seus dados para um intervalo de datas, como arquivo CSV ou XLSX. O TikTok muda esses botões de vez em quando, então procure **Download data** ou **Export** perto do intervalo de datas.
2. No TT HostKit, abra Analytics → Audience → From TikTok Studio e pressione **Import from TikTok Studio…**, depois escolha o arquivo.
3. Confira a prévia. Ela lista todas as colunas do arquivo, com exemplos, e diz quais o app conhecia pelo nome. Defina o que é uma coluna desconhecida, mantenha-a com o nome dela ou deixe-a de fora. Se as datas puderem ser lidas de dois jeitos (03/04 como 3 de abril ou 4 de março), escolha qual.
4. Pressione **Import**. Nada é guardado antes disso. Importar o mesmo arquivo de novo não muda nada; um arquivo mais novo substitui os números dos dias que ele cobre.

Leia a prévia com cuidado. O app foi escrito sem uma amostra de arquivos do próprio TikTok, então os nomes de coluna que ele conhece são os melhores palpites, e o TikTok pode nomeá-las de outro jeito no seu idioma ou mudá-las. É por isso que nada é guardado até você ter visto todas as colunas.

Arquivos com uma linha por dia funcionam melhor. O app lê o arquivo no seu computador e não o envia a lugar nenhum, nunca calcula fórmulas nele e recusa arquivos grandes demais ou que não sejam uma planilha simples. Os números importados são sempre marcados como números que você importou do TikTok: o app não os mediu e não pode verificá-los. **Remove imported numbers…** os retira de novo para essa conta e não mexe em mais nada.

A Thank-you list, a Income by month e os números do Studio também estão no app do celular em **Insights** (importar um arquivo é feito no PC).

### Perfil do presenteador
![Perfil do presenteador](images/dark_gifter_profile.png)

Clique com o botão direito em qualquer presenteador e escolha **Gifter profile**. Uma janela mostra os presentes de um espectador a um anfitrião: segmento, tendência, diamantes, valor, posição e participação, lives em que deu presentes, maior presente, em que momento de uma live costuma dar, presentes durante batalhas ou com um convidado na tela, presentes favoritos e uma tabela live a live. Alterne entre **All time**, 90, 30 ou 7 dias e **One live**; dentro de uma live você vê cada presente com um salto para aquele momento.

### Em uma transmissão
Escolha uma live em Host → Broadcasts:

1. **Replay** reproduz a gravação com chat e presentes.
2. **Highlight reel** corta os melhores momentos em um único vídeo vertical. A live precisa ter sido gravada.
3. **Clip**, ao lado de cada destaque, corta esse momento com o ffmpeg.
4. **Export** dá o relatório para enviar ao anfitrião, o relatório da transmissão (HTML), a lista de capítulos, o CSV de marcadores, o EDL do DaVinci Resolve, as legendas do chat (SRT), o CSV do chat e os cartões para compartilhar.

### Botões no topo do Analytics
1. **Weekly digest** gera agora o resumo de uma página desta semana. Ele também é gerado no dia e na hora definidos em Settings → Weekly digest.
2. **Co-pilot** abre o co-piloto, descrito a seguir.

## O co-piloto e as ferramentas para uma live

O co-piloto é uma pequena janela sempre visível para a sua própria live: perguntas sem resposta, apoiadores que voltaram, pessoas novas no chat, alertas e a sua meta. Abra-o com **Co-pilot** no Analytics ou com o botão do olho no visualizador da live. Ele pode abrir sozinho quando a sua própria conta entra ao vivo (Settings → Live co-pilot).

Uma coisa vale para tudo aqui: **o app só lê uma live. Ele não pode escrever no chat.** Você diz as regras e os resultados em voz alta.

O botão de menu no topo escolhe quais painéis aparecem; um painel vazio diz o que vai aparecer nele. A janela tem três abas: **Chat**, **Giveaway** e **Poll**.

![O co-piloto com as abas Giveaway e Poll e o botão do alto-falante](images/copilot_tools.png)

### Before you go live

Abra-o em **Before you go live** na página Live de uma conta, ou no menu do co-piloto.

1. **Checklist.** Sua própria lista para marcar antes de começar. As marcas são limpas quando a live termina.
2. **Weekly plan.** Seus horários de live da semana. Você recebe um alerta antes de cada horário, 15 minutos antes a menos que você mude **Remind me**, como pop-up no PC e, se os alertas no celular estiverem ligados, no celular. O plano diz se o último horário aconteceu.
3. **Suggested time.** Depois que três lives são salvas, um horário é sugerido a partir dos seus Best times.

O que ele não faz: não inicia uma live nem publica nada, e um lembrete só chega enquanto o app está em execução. "No live was seen" significa que o app não percebeu uma; uma live que ele não viu não é contada.

### Alertas de voz e de som

Clique no botão do **alto-falante** no co-piloto. Enquanto o co-piloto está aberto para uma live, o PC pode dizer um presente de um tamanho que você escolher ou maior ("Maya sent a Lion"), a chegada de um grande apoiador e, se você ligar, novos seguidores e perguntas. Cada evento pode ser um som curto no lugar. As configurações também estão em Settings → Live helpers → Voice alerts.

1. As falas nunca se sobrepõem. Em uma chuva de presentes, as falas mais antigas na espera são descartadas, e uma fala que esperou demais é pulada.
2. O botão do alto-falante silencia na hora.
3. Os nomes são lidos como o espectador os escreveu, sem emoji. Pessoas que você apagou nunca são nomeadas.

O que ele não faz: funciona apenas enquanto o co-piloto está aberto para essa live e é ouvido só no seu PC; nada é enviado à live. Se a sua transmissão captura o som do PC, seus espectadores também ouvem. Um PC sem voz instalada toca os sons curtos no lugar.

### Giveaway

Na aba **Giveaway**, defina quem participa: pessoas que digitaram uma palavra-chave, enviaram um presente (de qualquer tamanho ou a partir de um número de diamantes) ou seguiram durante a live. Escolha uma entrada por pessoa ou uma por ação, quantos vencedores e se vencedores anteriores ficam de fora. A aba mostra quantas pessoas estão participando. **Draw** sorteia com a fonte aleatória segura do computador.

Cada sorteio, e cada novo sorteio, é guardado no **draw log** neste PC com a regra e o número de participantes; um novo sorteio é marcado como tal. **Copy proof** dá o horário, a regra, quantos participaram e o vencedor, para colar onde seus espectadores possam ver.

O que ele não faz: não anuncia o vencedor nem entra em contato com ele, e conta apenas o que o app viu no chat enquanto estava conectado.

### Poll

Na aba **Poll**, escreva de duas a oito opções, defina quanto tempo ela dura, pressione **Start poll** e leia em voz alta a linha mostrada. Os espectadores votam digitando o número ou a palavra de uma opção. Um voto por pessoa é contado, o primeiro ou o último, como você escolher. Uma linha que cita duas opções é ignorada.

O que ele não faz: o app não pode publicar a enquete no chat e conta apenas os comentários que chegam enquanto o co-piloto está aberto com a enquete em andamento.

### Enquete e vencedor na sua transmissão

Com os overlays ligados (Settings → Live helpers → **Overlays for OBS**), `/poll` e `/winner` são páginas de fonte de navegador para a enquete em andamento e o nome do vencedor, ao lado da barra de meta, do ranking e dos presentes recentes. Elas só aparecem depois que você pressiona **Show on overlay**. Os overlays são servidos somente neste PC.

## Search
![Search](images/dark_search.png)

Encontre qualquer comentário, presente, follow, convidado ou batalha em qualquer live salva.

1. Digite palavras: todas devem aparecer na mensagem, no nome do presente ou no nome da pessoa.
2. Restrinja por tipo, conta, período, pessoa (**From**) e tamanho do presente.
3. A linha de resumo conta resultados, pessoas, lives e diamantes.
4. Abra um resultado (a seta ou clique duplo) para rever esse momento exato. Os três pontos dão o menu da pessoa ou **Only this person**.
5. **Export CSV** salva os resultados.

## Capturar e compartilhar

**Capture** na parte de baixo da barra lateral abre o menu Capture. Os atalhos dele funcionam em todas as janelas do app.

| Para isto | Como | Resultado |
|---|---|---|
| Captura de tela | **Ctrl+Shift+S** | PNG da janela da frente, copiado para a área de transferência |
| Gravar | **Ctrl+Shift+R** para iniciar e parar | MP4 com o som do PC |
| Salvar os últimos 30 segundos | **Ctrl+Shift+L** | Um clipe cortado da gravação da live em andamento |
| Modo de apresentação | **Ctrl+Shift+P**, **Esc** para sair | Sem barra lateral, texto maior, janela 9:16 |
| Um painel | Clique com o botão direito em um painel → **Save as image** ou **Record this** | Só esse painel |

As capturas são salvas em `Screenshots/<account>` na pasta de dados; os clipes em `Clips/<account>`.

![Modo de apresentação](images/dark_presentation.png)

**Share cards.** Analytics → Host → Broadcasts → **Export** → **Share card** gera uma imagem a partir dos números da live: maiores presenteadores com as fotos de perfil, um resultado de batalha, um marco ou o resumo da live. **Animated card** gera um vídeo curto da corrida do ranking, da contagem de diamantes ou do placar da batalha. **End-of-live pack** reúne o cartão de resumo, o cartão dos maiores presenteadores, as legendas e o vídeo de destaques em uma pasta. Cada cartão abre em uma prévia e é copiado para a área de transferência com uma legenda já escrita.

<table>
<tr>
<td width="34%"><img src="images/card_gifters.png" alt="Top gifters card"></td>
<td width="34%"><img src="images/card_safe_zones.png" alt="The same card with the TikTok safe-zone guide"></td>
<td><img src="images/card_recap_square.png" alt="Live recap card, square"><br><img src="images/card_battle_wide.png" alt="Battle result card, wide"></td>
</tr>
</table>

**Brand kit.** Settings → Capture: duas cores da marca, seu crédito e hashtags, para todo o app ou por conta. Os tamanhos são 9:16, 1:1 e 16:9.

**Safe-zone guide.** Mostra onde ficam os botões e a legenda do TikTok. Ele é desenhado apenas nas prévias e no modo de apresentação, nunca em um arquivo salvo.

## Settings
![Settings](images/dark_settings_notifications.png)

Cada temporizador e seletor, salvo conforme você muda. Cada um tem uma explicação de uma linha, e a caixa de busca no topo encontra uma configuração pelo nome. As seções são Essentials, General, Monitoring, Live, Guests & audience, Followers & following, Insights & clips, Goals & reports, Live helpers, Live co-pilot, Weekly digest, Posts, Notifications, Phone app, Capture, TikTok account, Network, Storage e Updates. Veja a [referência de configurações](settings.md).

### Essentials e Advanced

A primeira entrada, **Essentials**, mostra em uma página as duas dúzias de configurações de que a maioria das pessoas precisa. Em todas as outras seções, essas vêm primeiro e as demais ficam em **Advanced: N more settings**, que abre com um clique e fica como você deixou. **Show all advanced**, ao lado da caixa de busca, abre todas em todos os lugares. A busca sempre olha todas as configurações, diz quantas encontrou e abre o que corresponder.

![Settings: a página Essentials](images/dark_settings_essentials.png)

### Show these areas

Em Essentials e em General. Oculta as partes do app que você não usa: Browse, Analytics, Search, Activity, Recordings e o co-piloto. Uma página oculta sai do menu, e o Ctrl+número dela não faz nada. Nada é excluído; ligue de novo quando quiser. Settings e About sempre aparecem.

### Configuração inicial

Na primeira vez que o app inicia sem contas, quatro passos curtos oferecem adicionar uma conta, escolher o que é gravado, definir alertas e horas de silêncio e ligar o app do celular. O primeiro passo tem a lista Language no topo. Cada passo pode ser pulado, e cada escolha é uma configuração comum. **Run setup again**, no fim de Essentials, o abre a qualquer momento.

### Idioma

O app está em 26 idiomas: inglês, gujarati e nepalês, depois árabe, bengali, chinês (simplificado), chinês (tradicional), holandês, filipino, francês, alemão, hindi, indonésio, italiano, japonês, coreano, malaio, polonês, português, russo, espanhol, tailandês, turco, ucraniano, urdu e vietnamita. Até você escolher, ele usa o idioma do seu PC se o tiver e o inglês caso contrário.

![Settings, General: a lista Language com o botão English ao lado](images/dark_settings_language.png)

![O dashboard em gujarati](images/dark_dashboard_gujarati.png)

![O dashboard em árabe, organizado da direita para a esquerda](images/dark_dashboard_arabic.png)

Nestas duas imagens as linhas de atividade ainda estão em inglês: elas foram salvas antes de o idioma ser mudado, e as linhas salvas mantêm o idioma em que foram escritas.

Há três lugares para escolher:

1. **Settings → General → Language**, a primeira configuração dessa página. Também está em Essentials.
2. A primeira tela da configuração inicial.
3. O menu do ícone da bandeja → **Language**. Em outro idioma, a entrada mostra a própria palavra e "Language" juntas, e o inglês é o primeiro da lista, com um globo.

Cada idioma é listado na própria escrita com o nome em inglês. O app muda na hora, sem reiniciar: o menu, todas as páginas, a bandeja e os alertas. Uma janela que já está aberta por conta própria (um replay, o co-piloto, o visualizador da live) mantém o texto até você abri-la de novo.

**O botão English.** Ao lado da lista há um botão marcado **English**. Ele é escrito em inglês em qualquer idioma em que o app esteja, para que uma pessoa que não consegue ler a tela ainda o encontre. Um clique volta o app para o inglês.

O que acompanha o idioma:

- **Da direita para a esquerda.** Em árabe e urdu, a janela inteira é organizada da direita para a esquerda. Gráficos, a linha do tempo do replay e o vídeo mantêm a direção, porque o tempo corre do mesmo modo nos dois sentidos.
- **Datas, números e plurais.** Nomes de meses e dias, a ordem de uma data, como os dígitos são agrupados e formas como "1 gift" e "5 gifts". Os dígitos são sempre de 0 a 9.
- **O app do celular.** Ele acompanha o PC. No celular, **More → Language** escolhe outro só para esse celular.
- **O que você envia.** Um relatório, um cartão para compartilhar, uma lista exportada e um alerta para Discord ou Telegram são escritos no idioma em que o app está naquele momento. Os nomes de arquivo e as datas dentro de um arquivo CSV mantêm uma só forma em todos os idiomas, para ordenar e abrir em qualquer lugar.
- **Listas que você digita.** Em Add accounts, nas palavras-chave do chat e nas configurações de lista do co-piloto e do Analytics, a vírgula de um teclado japonês, chinês, árabe ou urdu separa itens como a vírgula comum.

O que ele não faz:

- **As traduções foram feitas por máquina.** Nenhum falante nativo as leu até o fim ainda, então algumas palavras ficarão duras ou erradas. Para corrigir uma, veja [O app em outros idiomas](translating.md#8-translating-a-language) ou [abra um issue](https://github.com/tthostkit/tthostkit/issues).
- **O site e esta ajuda estão apenas em inglês**, e o instalador e as linhas de instalação também.
- **Chat, nomes, nomes de presentes e títulos de lives são mostrados como o TikTok os envia.** O app não traduz o que as pessoas escreveram, e suas próprias notas ficam como você as digitou.
- **Alguns botões do próprio sistema** (Yes, No, Cancel) continuam em inglês.
- **As palavras-chave digitadas continuam em inglês.** Onde uma configuração pede que você digite uma palavra-chave de uma lista que ela mostra, digite a palavra em inglês mostrada.
- **Entradas antigas mantêm o idioma.** Um alerta em Activity, o draw log de um sorteio e a lista de verificação de um plano ficam no idioma em que foram feitos.

### Mudar para outro PC

**Settings → Storage → Move to another PC.** Copia seus dados uma única vez; não mantém dois PCs sincronizados depois.

1. No PC antigo, pressione **Make a file to take to another PC**. O banco de dados, suas configurações e as fotos das contas acompanhadas sempre entram. Marque o que mais você quiser: chat e presentes das lives (necessários para o Replay, a Search e o Analytics de lives passadas), posts salvos, gravações. Cada um mostra o tamanho antes de você começar, e o espaço livre no disco que você escolher é verificado.
2. Copie o arquivo para o novo PC e pressione **Import a file from another PC** lá. Você vê o que há no arquivo ao lado do que há naquele PC antes de qualquer coisa mudar.
3. Reinicie o TT HostKit quando ele pedir. As listas importadas assumem o lugar delas nessa reinicialização.

Importar **substitui** as contas, lives, posts, atividade e pessoas daquele PC pelas do arquivo. Dois conjuntos não podem ser mesclados. Uma cópia do banco de dados anterior é guardada na pasta Backups da pasta de dados. Gravações, arquivos de chat e posts que já estão naquele PC nunca são excluídos nem sobrescritos.

O que não está no arquivo: as configurações do app do celular, sua chave de pareamento e a lista de pessoas que podem se conectar (ligue o app do celular e pareie de novo; uma importação mantém os pareamentos e a lista do PC em que roda), as pastas, o proxy e o caminho do ffmpeg do PC antigo e, a menos que você marque **Include my alert keys**, seu tópico e token do ntfy, o link do webhook do Discord e o token do bot e o ID do chat do Telegram.

Mantenha o arquivo privado. É um arquivo zip comum, sem senha. Ele contém o chat, os nomes e os presentes de outras pessoas das suas lives, e as suas notas sobre espectadores. Exclua-o quando a mudança terminar.

## O app do celular

**Settings → Phone app** liga uma versão do TT HostKit do tamanho de um celular que o seu próprio PC serve a celulares da sua rede doméstica. Escaneie o código dessa página com a câmera de um celular para parear. O celular mostra as mesmas seções iniciais do Dashboard, quem está ao vivo, cada live salva com a gravação e o chat, presenteadores e analytics e, se **Let the phone make changes** estiver ligado, pode pausar, verificar agora, gravar, marcar um momento e adicionar uma conta. Ele nunca pode excluir nada. O app do celular está no idioma do PC; **More → Language** em um celular escolhe outro só para esse celular. **New key** muda apenas o seu próprio código: os celulares pareados com ele escaneiam o novo, e as pessoas que você adicionou mantêm os próprios links.

Se outras pessoas ajudam com as suas lives, dê a cada uma um link próprio em **People who can connect**, com acesso total ou só para ver. Pareamento, acesso, notas, segurança e soluções estão em [TT HostKit no seu celular](phone.md).

## Trabalhar em equipe

Quatro coisas permitem que outras pessoas acompanhem as suas lives sem ficar no seu PC. Cada uma fica desligada até você ligar.

| O quê | Onde | Quem vê o quê |
|---|---|---|
| Um link do app do celular para cada ajudante | Settings → Phone app → **People who can connect** | Todos os pareados veem o que o app salvou: lives, chat, presentes, apoiadores, gravações, analytics. **View only** limita o que uma pessoa pode mudar, não o que pode ver. Somente na rede doméstica. |
| Notas compartilhadas | O Overview de uma conta (nota de passagem de turno); a página de um apoiador (nota sobre um espectador) | Notas de passagem de turno: todos os pareados. Notas sobre espectadores: ninguém no celular até você ligar **Show notes about viewers in the phone app**. |
| Alertas para Discord ou Telegram | Settings → Notifications → **Alerts for a team** | Todos naquele canal ou chat leem o texto dos alertas que você escolheu. |
| Um relatório de uma live | **Report** em uma live passada | Quem receber o arquivo ou o texto de você. |

A explicação completa de quem pode ver o quê, e as boas práticas para uma equipe, estão em [Privacidade quando uma equipe usa o app](phone.md#part-3-privacy-when-a-team-uses-it).

### Alertas para o Discord ou o Telegram de uma equipe

**Settings → Notifications → Alerts for a team** envia os alertas que você escolher para um canal do Discord ou um chat do Telegram, para que uma equipe de suporte os veja sem ficar neste PC. Você precisa do seu próprio webhook do Discord ou do seu próprio bot do Telegram; o app não vem com nenhum dos dois.

- **Discord:** nas configurações do canal, abra Integrations → Webhooks → New Webhook → Copy Webhook URL e cole o link.
- **Telegram:** crie um bot com o @BotFather, adicione o bot ao seu grupo e cole o token do bot e o ID do chat do grupo.

Ligue o canal e pressione **Send a test message**. Quais alertas vão para lá é escolhido por alerta na tabela **Events** (em Advanced na mesma página), nas colunas Discord e Telegram. No início estes vêm marcados: entrou ao vivo, live encerrada, um post está decolando, gravação concluída, erros repetidos e o resumo depois de uma live. Do not disturb, as horas de silêncio e o seletor "Alerts on" de uma conta também valem para eles.

O que é enviado, e a quem: o texto de cada alerta que você marcou (a conta, o que aconteceu e, em alguns alertas, o nome de um espectador ou palavras do chat) e um link se o alerta tiver um. Nenhuma imagem e nenhum arquivo. Vai para o Discord ou o Telegram, e todos naquele canal ou chat podem lê-lo. Nada é enviado até você ligar um canal.

O link do webhook e o token do bot funcionam como senhas. Eles ficam no arquivo de configurações neste PC, são digitados ocultos e nunca são escritos no log. Se um vazar, exclua o webhook no Discord ou revogue o token com o @BotFather e cole um novo.

## About e Logs
**About** tem a versão, **Check for updates**, **Update download tools**, **Open data folder**, **Manage data**, **Settings**, **Website**, **Test with TikTok**, as versões das ferramentas e o local de cada arquivo.

**Logs** é acessado a partir de About: **Open logs** mostra o que o app está fazendo, com um filtro de nível, e **Open log folder** abre os arquivos. **Ctrl+Shift+G** abre Logs de qualquer lugar.

As atualizações são verificadas antes de serem instaladas: a lista de checksums da versão deve estar assinada com a chave do projeto, e o download deve corresponder à lista. Veja [Atualizar](updating.md).

Na cópia da Microsoft Store, About diz **Updates come from the Microsoft Store** no lugar dos botões de atualização: a Store atualiza o app e as ferramentas de download. Veja [o FAQ](faq.md#i-installed-it-from-the-microsoft-store-how-is-it-updated).

## Gerenciamento de dados
![Manage data](images/dark_manage_data.png)

About → **Manage data**. Mostra o que está guardado para doze tipos de dados: gravações, posts salvos, chat e presentes das lives, clipes, exportações, entradas de atividade, histórico de seguidores, amostras de posts, seguidores que não aparecem mais, espectadores lembrados, arquivos temporários e logs.

1. Marque um tipo e diga quão antigo ele pode ficar. Um limite de tamanho está disponível para gravações.
2. **Would be removed** mostra uma prévia exata do que as regras selecionam, para todas as contas ou uma.
3. **Clean up now** as executa. Os arquivos vão para a Lixeira; arquivos temporários, logs e entradas do banco de dados são excluídos de vez.
4. **Automatic clean-up** executa suas regras salvas algumas vezes por dia. Fica desligado até você ligar.

Arquivos que estão sendo gravados nunca são tocados.

**Keep for ever.** Marque uma gravação como **Keep for ever** na página Recordings. Nenhuma limpeza a remove, nem o chat e os presentes da live dela, nem uma imagem feita a partir dela; a prévia diz quantos foram mantidos. As gravações mantidas também não contam para o limite de tamanho, então manter uma nunca empurra outra para fora. Se a lista de gravações mantidas não puder ser lida, ou uma pasta não puder ser lida até o fim, a limpeza não remove nada dela naquela vez.

**Apagar uma pessoa.** Quando um espectador pede que você remova o que o app salvou sobre ele, clique nele com o botão direito → **Erase this person's data…**. A caixa conta o que está guardado e depois o exclui de vez do banco de dados, das cópias diárias dele, das cópias que uma importação de outro PC deixou em Backups e dos logs de chat, e deixa as linhas das outras pessoas como estavam. O que não pode ser apagado e como funciona a lista de não armazenar estão no [FAQ](faq.md#a-viewer-asked-me-to-remove-their-data-how-do-i-do-that).

## Ícone da bandeja
O ícone muda conforme o estado:

| Estado | Distintivo |
|---|---|
| Alguém está ao vivo | ponto vermelho |
| Gravando | ponto vermelho com o centro branco |
| Pausado | âmbar |
| Offline (TikTok inacessível) | cinza |
| Não perturbe | violeta |

Clique com o botão direito nele para **Open TT HostKit**, **Live now**, **Recent posts**, **Check all now**, **Pause monitoring**, **Do not disturb**, **Open downloads**, **Settings**, **Language** e **Quit**. Um clique no ícone mostra ou oculta a janela.

**Language** abre a lista de idiomas, com o que está em uso marcado e o inglês primeiro. É o caminho mais rápido de volta se o app estiver em um idioma que você não consegue ler: veja [Idioma](#language).

Por padrão, fechar a janela encerra o app. Para mantê-lo em execução na bandeja, ligue Settings → General → **Close button hides to tray**.

## Atalhos de teclado
| Teclas | Ação |
|---|---|
| `Ctrl+K` | Ir para qualquer conta, espectador, seguidor, página ou ação |
| `Ctrl+1` … `Ctrl+9` | O menu de cima para baixo: Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings |
| `Ctrl+0` | About |
| `Ctrl+Shift+G` | Logs |
| `F5` | Verificar todas as contas agora |
| `Ctrl+M` | Marcar este momento em uma live |
| `Enter` | Abrir a linha selecionada |
| `Del` | Na página Recordings: excluir a gravação selecionada |
| `Space`, `Left`, `Right` | No Replay: reproduzir ou pausar, voltar ou avançar 10 segundos |
| `Ctrl+Shift+S`, `R`, `L`, `P` | Captura de tela, gravar, salvar os últimos 30 segundos, modo de apresentação |
| `Ctrl+W` | Ocultar a janela |
| `Esc` | Fechar uma janela de Replay ou de perfil |

O número de uma página que você ocultou não faz nada; os outros números continuam como estão.

## Entrar no TikTok (opcional)

Tudo funciona sem entrar. Se você quer que o Browse mostre o que a sua própria conta pode ver, vá em **Settings → TikTok account** e pressione **Sign in to TikTok**. Você entra na própria página do TikTok; o TT HostKit nunca vê a sua senha. **Sign out** esquece a sessão. **Use my sign-in for checks** faz downloads e verificações usarem a sua sessão; vem desligado por padrão.

## O que os números cobrem e o que não cobrem

1. **Só o que o app viu.** Tudo vem de lives às quais o app estava conectado. Qualquer coisa antes de ele entrar, ou enquanto estava desconectado, está ausente.
2. **Os ganhos são estimativas:** diamantes multiplicados pelo valor que você definiu. O pagamento do TikTok é diferente. Income by month e o valor líquido são a mesma estimativa, somada.
3. **Espectadores silenciosos** não podem ser listados por nenhuma ferramenta. O app vê as pessoas que o TikTok informa: as que conversam, dão presentes, curtem, seguem, compartilham, entram ou entram no ranking.
4. **As listas de seguidores são parciais em contas grandes.** O TikTok entrega apenas parte de uma lista grande, então ninguém é marcado como "no longer listed" a menos que quase a lista inteira tenha voltado.
5. **Lives mais antigas guardam menos.** Os placares de batalha são salvos a partir da 1.4.0; pontos de vários convidados, o ranking do TikTok, compartilhamentos, curtidas por pessoa e pessoas que só assistiram, a partir da 1.5.0.
6. **As verificações rodam por temporizador,** então um alerta pode chegar um ou dois minutos depois de algo acontecer.
7. **Números que você importou do TikTok Studio** são do TikTok, não do app. Eles são marcados como importados e não são verificados.

## Dados de outras pessoas

O app salva o que outras pessoas fizeram em lives públicas: seus nomes, comentários e presentes, e gravações em que aparecem. Isso fica no seu PC a menos que você o envie para algum lugar. Vale saber algumas coisas:

1. **As gravações de outras pessoas são responsabilidade sua.** Se você pode gravar, guardar ou publicar a live de outra pessoa depende da lei do lugar onde você está e dos direitos dela. Pergunte antes de publicar a live de outra pessoa e exclua uma gravação quando ela pedir.
2. **Um espectador pode pedir para ser removido.** **Erase this person's data…** exclui o que o app salvou sobre ele. Não pode tirá-lo de uma gravação, de um clipe, de uma captura de tela ou de um arquivo que você já exportou; exclua esses arquivos se mostrarem a pessoa.
3. **O que você compartilha traz os nomes deles.** Um relatório de uma live, uma thank-you list, um alerta do Discord ou do Telegram e um arquivo feito para mudar para outro PC contêm nomes de espectadores, e alguns contêm as palavras deles. Envie-os apenas a quem deve ver isso.
4. **Os ajudantes veem o que você vê.** Qualquer pessoa que você pareie com o app do celular pode ler o chat salvo, os presentes e os apoiadores. Veja [Privacidade quando uma equipe usa o app](phone.md#part-3-privacy-when-a-team-uses-it).
