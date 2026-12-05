# TT HostKit no seu celular

São duas coisas separadas, e você pode usar uma ou as duas. A [Parte 3](#part-3-privacy-when-a-team-uses-it) é para quando outras pessoas ajudam com as suas lives: quem pode ver o quê e boas práticas para uma equipe.

| | Alertas no celular | App do celular |
|---|---|---|
| O que é | Uma mensagem no seu celular no momento em que algo acontece | Um complemento do app no seu PC: o próprio TT HostKit, no tamanho de um celular, em qualquer navegador |
| Use para | "Nova está AO VIVO", novos posts, uma gravação terminada | Consultar coisas, rever uma live com o chat, presenteadores, análises, iniciar uma gravação |
| Funciona onde | Em qualquer lugar em que o celular tenha internet | Em casa, no mesmo Wi-Fi do seu PC |
| Precisa no celular | O app gratuito **ntfy** | Nada para instalar: só um navegador. Um tablet ou outro computador também serve |
| Precisa no PC | TT HostKit em execução | TT HostKit em execução |
| Configure em | Settings → **Notifications** | Settings → **Phone app** |

O PC faz todo o trabalho nos dois casos. Se o PC estiver desligado ou em repouso, ou o TT HostKit estiver fechado, nada é verificado e nenhum dos dois tem o que mostrar.

---

## Parte 1. Alertas no celular

Os alertas são enviados pelo **ntfy**, um serviço de notificações gratuito. O seu PC posta cada alerta em um canal privado, e o app ntfy no seu celular o mostra.

### Configure

1. No celular, instale o **ntfy** pela Play Store (Android) ou pela App Store (iPhone).
2. No PC, abra o TT HostKit → **Settings** → **Notifications**. Um código aparece no alto.
3. No app ntfy, toque em **+** e escaneie o código. Se a câmera do celular abrir uma página da web, toque em **Subscribe** nessa página.
4. De volta ao PC, ligue **ntfy push to phone**.
5. Pressione **Send test to phone**. Seu celular deve vibrar em poucos segundos.

### Veja sem um celular

Settings → Notifications → **See it on a phone** mostra a tela de bloqueio de um celular com exemplos dos alertas que as suas chaves enviariam, nas palavras do próprio app. Nada é enviado. A aparência exata depende do celular; **Send test to phone** testa um de verdade.

### Escolha o que chega ao seu celular

- **Quais eventos.** Settings → Notifications tem uma linha para cada tipo de evento, com uma chave para o PC e outra para o celular.
- **Quais contas.** Abra uma conta → as configurações dela → **Alerts on**, para silenciar uma conta sem mexer nas demais.
- **Quando.** **Quiet hours** retém os alertas durante a noite; **Do not disturb** retém tudo até você desligar.
- **Quão alto.** Cada evento tem uma prioridade de 1 a 5. O app ntfy pode tratar as prioridades altas de outra forma, por exemplo deixando-as passar pelo não perturbe do próprio celular.

### Mantenha em privado

O nome do canal é longo e aleatório e funciona como uma senha: **quem o souber pode ler os seus alertas**. Não poste uma captura de tela do código. Se ele pode ter vazado, pressione **New topic** em Settings → Notifications e escaneie o novo código.

Os alertas viajam pelo serviço ntfy.sh na internet. Eles contêm o que você vê no alerta: o nome da conta e o que aconteceu. Se você prefere não usar um serviço público, o ntfy pode rodar no seu próprio servidor; coloque o endereço dele em **ntfy server**.

### Alertas no celular: quando algo está errado

| O que você vê | Por quê | O que fazer |
|---|---|---|
| O teste nunca chega | O celular não está inscrito neste canal | Escaneie o código de novo no app ntfy e confira se o canal na lista do app corresponde ao link mostrado no PC. |
| O teste chega, os alertas reais não | A chave do celular daquele evento está desligada, ou os alertas da conta estão desligados | Settings → Notifications: ligue a coluna do celular para os eventos que você quer. Confira o **Alerts on** da própria conta. |
| Nada chega em certos horários | Quiet hours ou Do not disturb no TT HostKit | Settings → Notifications → **Quiet**. **Quiet** na parte de baixo da barra lateral mostra se Do not disturb está ligado. |
| Os alertas chegam atrasados no Android | O celular está economizando bateria e colocando o ntfy para dormir | Android Settings → Apps → ntfy → Battery → **Unrestricted**. No ntfy, as configurações do canal também podem usar "instant delivery". |
| Os alertas chegam sem som | As configurações de notificação do celular para o ntfy | Phone Settings → Notifications → ntfy: permita som. No ntfy, confira se o canal não está silenciado. |
| Nada chega, e o PC mostra "ntfy failed" em Logs | O PC não alcança o servidor ntfy | Confira a internet do PC. Se você usa uma VPN ou um proxy, confira se ele permite ntfy.sh. |
| Os alertas pararam depois de "New topic" | O celular ainda escuta o canal antigo | Escaneie o novo código. Remova o canal antigo no app ntfy. |

---

## Parte 2. O app do celular

Ligue-o e o seu celular pode abrir o TT HostKit no navegador: sem loja de apps, nada para instalar e nada é enviado à internet. O celular fala só com o seu próprio PC.

Ele é um **complemento** do app no seu PC, não um app separado com dados próprios. O PC continua acompanhando, gravando e salvando; o complemento é uma janela para ele. Como é uma página da web que o seu PC serve, **qualquer navegador moderno na sua rede doméstica pode abri-lo**: um celular, um tablet, um notebook ou outro PC.

### O que você pode fazer nele

<table>
<tr>
<td><img src="images/phone_home.png" alt="The phone app's home: who is live now, quick buttons and recent activity"></td>
<td><img src="images/phone_replay.png" alt="A saved live on the phone: the recording with its chat in step"></td>
<td><img src="images/phone_insights.png" alt="Analytics on the phone: how gifting has gone over the period"></td>
<td><img src="images/phone_supporters.png" alt="Top supporters on the phone"></td>
</tr>
</table>

| Aba | O que há nela |
|---|---|
| **Home** | Quem está ao vivo agora, com um relógio correndo. Botões Check all, Pause e Quiet. Depois as mesmas seções do Dashboard no PC, na ordem que você escolheu lá com **Customise**: gravadas e perdidas, última live em relação ao normal, esta semana, apoiadores a agradecer, espaço restante, tendência de seguidores, atividade recente. |
| **Accounts** | Todas as contas que você acompanha. Abra uma para ver a tendência de seguidores, as lives, os últimos posts e as três chaves dela: acompanhar, alertas, gravar cada live. Adicione uma conta com **+**. |
| **Replays** | Todas as lives salvas. Abra uma para **tocar a gravação com o chat, os presentes e as batalhas rolando em sincronia**. Toque em qualquer linha do chat, destaque ou convidado para levar o vídeo até lá. |
| **Insights** | As análises do PC: visão geral, metas, presentes, apoiadores, quem reconquistar, horário dos presentes, batalhas, o que funciona, melhor duração, como foi cada post, crescimento dos posts, o melhor horário para postar, a lista de agradecimentos, renda por mês, números importados do TikTok Studio e mais, para qualquer período. |
| **More** | Toda a atividade com busca, busca entre contas e pessoas, espaço usado, escuro ou claro, o idioma e "Forget this phone". |

**Idioma.** O app do celular fica no idioma do app no PC e muda junto com ele: escolha-o no PC em Settings → General → **Language**. Para ter um celular em outro idioma, abra **More → Language** nesse celular e escolha um; **Same as the PC** volta ao padrão. Só esse celular muda, e a escolha fica guardada nele. Números e relatórios calculados no PC continuam no idioma do PC. O inglês é o primeiro da lista e é sempre escrito "English". Árabe e urdu são exibidos da direita para a esquerda. As traduções foram feitas por máquina e ainda não foram lidas por falantes nativos; chat, nomes e nomes de presentes aparecem como o TikTok os envia.

Quando uma conta está ao vivo, tocar nela em Home abre a **sala ao vivo** dela: espectadores, diamantes, curtidas e presentes à medida que mudam, os maiores presenteadores até agora, o chat conforme chega e botões para **Record** e **Mark moment**.

### O que você precisa

- TT HostKit 2.1 ou mais novo, aberto no seu PC. Um link para cada ajudante, acesso só para ver e notas compartilhadas precisam da 2.2.
- O celular e o PC no **mesmo Wi-Fi ou rede doméstica**.
- Qualquer navegador moderno: Chrome no Android, Safari no iPhone ou iPad, ou Edge, Chrome ou Safari em outro computador.

### Pareie o seu celular

1. No PC: **Settings** → **Phone app** → ligue **Phone app**.
2. Se o Windows mostrar uma caixa azul **Windows Defender Firewall**, marque **Private networks** e pressione **Allow access**. É isso que permite ao celular alcançar o PC; deixe "Public networks" desmarcado.
3. Um código aparece no alto dessa página. Aponte a **câmera** do celular para ele e toque no link que aparece.
4. O TT HostKit abre no navegador do celular. Esse celular agora está pareado e continua pareado.

Cada celular é pareado uma vez. Para parear outro celular ou um tablet, escaneie o mesmo código nele.

### Abra em um tablet ou em outro computador

Um tablet é pareado como um celular: escaneie o código com a câmera dele. Um computador não tem câmera para apontar, então use o link.

1. No PC que roda o TT HostKit: Settings → Phone app → **Copy link**.
2. Envie o link para você mesmo, por exemplo em um e-mail ou em uma nota que só você possa ler.
3. No outro computador, abra o link no navegador. Ele agora está pareado, como um celular.

O outro computador precisa estar na mesma rede. O link contém a chave de pareamento, então envie-o só para os seus próprios dispositivos. Em uma tela larga, o complemento continua como uma coluna organizada no meio da janela.

### Experimente primeiro no PC

Settings → Phone app → **Try it on this PC** abre o app do celular em uma janela do tamanho de um celular no computador, com os seus próprios dados. Não precisa de celular, então é um jeito rápido de ver o que ele faz e de distinguir uma falha do app de uma falha da rede: se funciona aqui mas não no celular, a causa é o Wi-Fi, o firewall ou uma VPN (veja a tabela abaixo).

A janela usa o Edge ou o Chrome, se algum estiver instalado; senão, o seu navegador de costume.

### Coloque na tela inicial

Depois ele abre em tela cheia a partir de um ícone, como qualquer outro app.

- **Android (Chrome):** toque em **⋮** no canto superior direito → **Add to Home screen**.
- **iPhone (Safari):** toque no botão **Share** → **Add to Home Screen**.

### Só olhar, ou olhar e controlar

Settings → Phone app → **Let the phone make changes** (em **Advanced** nessa página).

- **On:** o celular pode pausar e retomar a verificação, verificar agora, silenciar os alertas, iniciar e parar uma gravação, marcar um momento, adicionar uma conta e mudar as três chaves de uma conta.
- **Off:** o celular só pode olhar.

Nos dois casos, o celular **não pode apagar nada**, não pode alterar as outras configurações do app e não pode ver os seus arquivos: ele recebe só as imagens e os vídeos que o próprio TT HostKit salvou.

### Envie uma gravação para um celular

Na página **Recordings** do PC, pressione os três pontos de uma gravação → **Send to phone…** e escaneie o código com um celular pareado no mesmo Wi-Fi. A gravação toca ali, e o navegador do celular pode salvá-la. O código não contém chave: um celular que não está pareado é convidado a parear primeiro. Só gravações e clipes podem ser enviados assim.

### Compartilhe com ajudantes: um link para cada pessoa

O código no alto de Settings → Phone app é **seu**. Se outras pessoas ajudam com as lives, não entregue o seu código a elas: dê a cada uma um link próprio, com o nome delas. Assim você vê quem está conectado, deixa algumas só olharem e para uma pessoa sem incomodar as outras.

![Settings, Phone app: people who can connect, each with their own access](images/dark_phone_people.png)

![The phone app for a view-only helper](images/phone_view_only.png)

**Adicione uma pessoa**

1. No PC: Settings → Phone app → **People who can connect**.
2. Digite o nome, escolha **Full access** ou **View only** e pressione **Add a person**.
3. Um código e um link aparecem, **uma só vez**. A pessoa escaneia o código com o celular, ou você envia o link. Ela precisa estar no mesmo Wi-Fi do PC.

O app guarda só uma forma embaralhada da chave de cada pessoa, então o link não pode ser mostrado uma segunda vez. Se for perdido, pressione **New link** ao lado do nome; o link antigo para de funcionar na hora.

**O que cada tipo de pessoa pode fazer**

| | Você (seu próprio código) | Full access | View only |
|---|---|---|---|
| Ver quem está ao vivo, replays, chat, presenteadores, apoiadores, análises, atividade | Sim | Sim | Sim |
| Ler a nota de passagem de turno de uma conta | Sim | Sim | Sim |
| Ler as notas sobre espectadores | Só se você ligar isso | Só se você ligar isso | Só se você ligar isso |
| Pausar, verificar agora, silenciar alertas, gravar, marcar um momento, adicionar uma conta, mudar as chaves de uma conta | Sim | Sim | **Não** |
| Escrever notas de passagem de turno, e notas sobre espectadores quando elas são compartilhadas | Sim | Sim | Não, a menos que você permita |
| Apagar qualquer coisa, alterar outras configurações, ver os seus arquivos, adicionar ou remover pessoas | Não. Isso é feito no PC | Não | Não |

Uma pessoa com View only vê **View only** no alto de todas as telas, e os botões que mudam algo não aparecem. A regra é mantida pelo PC, não pela página: uma mudança enviada por um celular com View only é recusada seja qual for o que esse celular mostra. Desligar **Let the phone make changes** impede toda mudança de todos os celulares, inclusive o seu, e isso vale também para escrever notas. O seu celular passa então a dizer em **More** que as mudanças feitas por celular estão desligadas no PC.

A tela de cada pessoa diz quem ela é: **More** → **Signed in as Maya · view only**.

**Altere ou remova uma pessoa**

- **Mudar o acesso:** escolha Full access ou View only ao lado do nome. Vale já no próximo toque dela.
- **Dar um novo link:** **New link**. O link que ela tinha para de funcionar na hora.
- **Removê-la:** a lixeira ao lado do nome, depois **Remove**. O link dela para de funcionar e um celular que ela tenha aberto é desconectado em segundos. As notas que ela escreveu são mantidas, com o nome dela. Ninguém mais é afetado.

**New key** (ao lado do seu próprio código) muda só o seu próprio código. Não remove as pessoas da lista: remova-as ali.

A lista mostra quando cada pessoa se conectou pela última vez. Aponte para essa linha para ver o endereço da sua rede de onde ela veio.

### Notas que a sua equipe compartilha

Há dois tipos de nota, e eles são compartilhados de formas diferentes.

- **Notas de passagem de turno** são para a equipe. Todos os pareados podem lê-las, sempre.
- **Notas sobre espectadores** ficam no PC. Nenhum celular pode lê-las nem escrevê-las até você ligar **Show notes about viewers in the phone app**. Vem desligado por padrão, para que notas escritas só para os seus olhos não sejam mostradas aos ajudantes por acidente.

**Uma nota sobre um espectador.** Depois de ligar isso, abra um apoiador no app do celular (uma conta → **Supporters** → uma pessoa) para ler a nota sobre ele e, se você puder, escrevê-la: um aniversário, o que a pessoa gosta, o que foi prometido. É a mesma nota que o app no PC mostra quando você abre esse apoiador, e o PC diz qual é: "Private note (only on this PC)" ou uma nota que as pessoas pareadas podem ler. Abaixo dela está quem a alterou por último e quando, por exemplo "Last edited by Maya, 2 h ago", e **History** lista todas as versões anteriores. Um pequeno lápis ao lado de um nome na lista Supporters significa que essa pessoa tem uma nota.

Se duas pessoas alteram a mesma nota no mesmo instante, vale o último salvamento. O texto anterior **não se perde**: está em History, e a pessoa que salvou em segundo lugar é avisada de que a nota mudou enquanto ela escrevia. No PC o app pergunta antes: se alguém alterou uma nota sobre um espectador enquanto você a tinha aberta, ele mostra a nota da pessoa e a sua, e nada é salvo até você escolher **Keep theirs**, **Keep mine** ou **Go back** para continuar editando.

**Uma nota de passagem de turno em uma conta.** Uma nota curta "para quem entrar em seguida", no alto da tela dessa conta: o que está planejado, no que prestar atenção. Todos os pareados podem lê-la, qualquer que seja a chave das notas sobre espectadores. No PC ela fica no alto do Overview da conta. Tem a mesma linha "last edited by" e o mesmo History.

As notas são texto simples, de até 2.000 caracteres para um espectador e 500 para uma nota de passagem de turno.

Duas chaves em Settings → Phone app → **Notes** (em **Advanced** nessa página):

- **Show notes about viewers in the phone app.** Desligada por padrão: as notas sobre espectadores ficam no PC, e nenhum celular pareado pode lê-las nem escrevê-las. Ligue-a e todos os pareados poderão lê-las na página de um apoiador. Leia as suas notas antes: tudo o que foi escrito só para os seus olhos será visto pelos seus ajudantes.
- **View-only people may write notes.** Desligada por padrão. Ligue-a para deixar quem tem View only escrever notas de passagem de turno e, quando elas são compartilhadas, notas sobre espectadores. Essas pessoas continuam sem poder alterar mais nada.

### Quem pode ver o quê

Dito com clareza, para não haver surpresas:

- **Qualquer pessoa que você tenha pareado**, com o seu código ou com um link próprio, vê o que o app salvou sobre as contas que você acompanha: lives, chat, presentes, apoiadores, gravações, posts, análises, atividade, quanto espaço em disco é usado e as notas de passagem de turno. View only limita o que uma pessoa pode **mudar**, não o que ela pode **ver**.
- **Notas sobre espectadores** não são vistas por ninguém em um celular até você ligar "Show notes about viewers in the phone app". Depois de ligado, todos os pareados as veem.
- **O nome de uma pessoa** aparece ao lado das notas que ela escreve, para todos os pareados.
- **Você**, no PC, vê o nome de cada pessoa, o acesso dela, quando se conectou pela última vez e o endereço da sua rede de onde ela se conectou. Nada mais sobre o celular dela é registrado.
- **Ninguém fora da sua rede** vê nada. O app do celular responde só a dispositivos da mesma rede do PC, e nada nele é enviado à internet. Um ajudante em outra casa não pode usá-lo; para ele, use os alertas no celular ou os alertas da equipe em Settings → Notifications.
- **Apagar uma pessoa** a pedido (os dados dela, a partir do PC) também remove a nota sobre ela e todas as versões anteriores dessa nota.

### Como ele é mantido seguro

- Fica **desligado** até você ligá-lo.
- Responde só a dispositivos da própria rede deste PC. Quem chama da internet, ou do outro lado de uma VPN, é recusado seja qual for a chave que tenha.
- Nada abre sem a **chave de pareamento**, que está dentro do código que você escaneia. Trate uma foto desse código como uma senha.
- A chave é longa demais para ser adivinhada. Depois de dez chaves erradas vindas de um endereço da sua rede em dez minutos, esse endereço é mandado esperar dez minutos; a chave certa continua funcionando na hora, então ninguém consegue trancar você do lado de fora.
- Para desparear um celular: nesse celular, **More** → **Forget this phone**.
- Para desparear de uma vez todo celular que usou o **seu próprio código**: no PC, Settings → Phone app → **New key**. Um celular conectado nesse momento é desconectado em segundos. Depois escaneie o novo código nos celulares que você ainda quer.
- Para barrar uma pessoa que você adicionou: Settings → Phone app → **People who can connect** → a lixeira ao lado do nome. Ela é desconectada em segundos. A chave de cada pessoa é só dela, e só uma forma embaralhada dela é guardada no PC.
- Para barrar todo mundo de uma vez: desligue **Phone app**.

Uma coisa a saber: dentro da sua rede doméstica a conexão não é criptografada, como uma impressora ou uma TV inteligente. Use em uma rede em que você confia. Não ligue enquanto o PC estiver em um Wi-Fi público, como o de um café ou de um hotel.

### O app do celular: quando algo está errado

| O que você vê | Por quê | O que fazer |
|---|---|---|
| A página nunca carrega ("site can't be reached") | O celular e o PC não estão na mesma rede | Ponha o celular no mesmo Wi-Fi do PC. Os dados móveis não funcionam. Uma rede Wi-Fi de **convidados** geralmente não alcança outros dispositivos: use a principal. |
| Nunca carrega, e os dois estão no mesmo Wi-Fi | O Firewall do Windows está bloqueando | No PC: Start → digite **Allow an app through Windows Firewall** → Change settings → ache **Python** (o TT HostKit roda nele) → marque **Private** → OK. Depois tente de novo. |
| Nunca carrega, e o firewall está liberado | Uma VPN no PC o isola da rede doméstica | No app da VPN, ligue "allow local network access" (pode se chamar LAN access ou split tunnelling). Sem isso, uma VPN esconde o PC do seu celular. |
| Funcionava e agora não carrega | O PC entrou em repouso, o TT HostKit foi fechado ou o roteador deu um novo endereço ao PC | Acorde o PC e abra o TT HostKit. Se ainda falhar, escaneie o código de novo: o endereço dentro dele é sempre o atual. |
| A página "Pair this phone" aparece | Este celular não tem chave, ou a chave foi mudada com **New key** | Escaneie o código em Settings → Phone app de novo. |
| "That code is no longer valid" | O código foi escaneado de uma foto antiga ou de um link antigo | Escaneie o código como está agora na tela do PC. |
| "Too many wrong tries" | Dez chaves erradas vieram deste celular, geralmente de um link antigo | Escaneie o código como está agora na tela do PC. A chave certa funciona na hora. |
| Settings diz "could not start on this port" | Outro programa usa esse número de porta | Settings → Phone app → **Port**: tente 8788 ou 8790. O código se atualiza sozinho; escaneie-o de novo. |
| Nenhum código é mostrado | O app do celular está desligado | Ligue **Phone app** nessa página. |
| Um replay mostra o chat, mas "No recording for this live" | Essa live não foi gravada | Ligue **Record every live** para a conta. Chat, presentes e números são salvos para toda live em que o app entra (Settings → Live → **Auto-connect to live chat**). |
| "The recording cannot play in a phone browser" | Foi salva como MKV, que os celulares não tocam | Settings → Live → **Recording format** → MP4. As gravações feitas a partir daí tocam no celular. |
| O vídeo fica preto ou não inicia, em um celular mais antigo | A gravação usa um formato de vídeo mais novo que o celular não consegue decodificar | Settings → Live → Smaller recordings → **Encode with** → **H.264: plays everywhere**, para as gravações feitas a partir daí. Toque esta no PC. |
| Faltam botões como Record | O controle está desligado | Settings → Phone app → Advanced → **Let the phone make changes**. |
| "View only" aparece no alto e faltam botões | Este celular foi pareado com um link View only | O dono muda isso no PC: Settings → Phone app → People who can connect → **Full access** ao lado do seu nome. |
| Um ajudante de repente vê "Pair this phone" | Ele foi removido ou recebeu um novo link | Envie o novo link a ele, ou adicione-o de novo em People who can connect. |
| Não há nota na página de um apoiador | As notas sobre espectadores ficam no PC até você compartilhá-las | Settings → Phone app → Advanced → Notes → **Show notes about viewers in the phone app**. Todos os pareados poderão lê-las. |
| "Too many wrong tries" só no celular de um ajudante | Esse celular continuou abrindo um link antigo | Dê a ele um **New link**. As outras pessoas não são afetadas: a contagem é feita por endereço da sua rede. |
| A sala ao vivo diz "not connected to this live's chat" | O app não entrou nessa sala | Settings → Live → **Auto-connect to live chat**, ou abra a live no visualizador no PC. |
| O app do celular está em um idioma que não consigo ler | O idioma do PC foi mudado, ou um idioma foi escolhido neste celular | No celular: **More** (a última aba) → abra a lista suspensa nessa tela → **English**. Fica perto do alto da lista e é sempre escrito "English". Para mudar o PC e todo celular que o acompanha, veja [Solução de problemas](troubleshooting.md#language). |
| Os números parecem velhos | A página ficou em segundo plano | Abra-a de novo; ela se atualiza sozinha. Puxe para baixo ou reabra a aba se não. |
| Não funciona longe de casa | Por projeto | O app do celular é para a sua rede doméstica. Longe de casa, use os alertas no celular (Parte 1). |

Ainda travado? Veja [Solução de problemas](troubleshooting.md), ou [abra um issue](https://github.com/tthostkit/tthostkit/issues/new/choose) com o que você tentou.

---

## Parte 3. Privacidade quando uma equipe o usa

O TT HostKit salva o que outras pessoas fizeram em lives públicas: os nomes, os comentários, os presentes e as gravações em que aparecem. Sozinho, isso fica no seu PC. Com uma equipe, parte disso chega a outras pessoas. Esta parte diz exatamente o quê, e como manter tudo em ordem.

### Todas as formas de algo chegar a outra pessoa

| O que você liga ou faz | O que sai do PC | Quem pode então ver | Como impedir |
|---|---|---|---|
| O app do celular, com o seu próprio código | Nada vai para a internet. Dispositivos da sua rede que têm a sua chave podem ler o que o app salvou | Você, nos seus próprios dispositivos | **New key** (muda só o seu próprio código; os ajudantes mantêm os links deles), ou desligue o app do celular |
| Um link para um ajudante (full access ou view only) | O mesmo, para o dispositivo dessa pessoa | Essa pessoa: lives, chat, presentes, apoiadores, gravações, posts, análises, atividade, notas de passagem de turno | A lixeira ao lado do nome dela |
| **Show notes about viewers in the phone app** (desligado por padrão) | Suas notas sobre espectadores, para os dispositivos pareados | Todos os pareados, com o nome de quem escreveu cada nota | Desligue de novo |
| Alertas no celular (ntfy) | O texto de cada alerta, pelo serviço ntfy | Qualquer pessoa que saiba o nome do seu canal | **New topic** |
| **Alerts for a team** (Discord ou Telegram) | O texto de cada alerta que você marcou e o link dele, se tiver. Sem imagens, sem arquivos | Todos naquele canal ou chat, e o próprio Discord ou Telegram | Desligue o canal; apague o webhook ou revogue o token do bot |
| Um **Report** de uma live, uma lista de agradecimentos, uma lista exportada | Um arquivo ou texto que você mesmo envia | Quem você enviar, e quem essa pessoa repassar | Não pode ser desfeito depois de enviado |
| **Send to phone…** | Uma gravação, para um celular pareado na sua rede | A pessoa que está com esse celular, que pode salvar o arquivo | Não pode ser desfeito depois de salvo |
| **Move to another PC** | Um arquivo zip com o banco de dados e o que você marcou | Quem tiver o arquivo. Ele não tem senha | Apague o arquivo depois da mudança |

Nada nesta tabela está ligado até você ligar ou fazer. O app não tem servidor próprio e não tem telemetria.

### O que View only significa e o que não significa

**View only** impede uma pessoa de mudar coisas: ela não pode pausar, gravar, marcar um momento, adicionar uma conta nem, a menos que você permita, escrever notas. Não esconde nada. Um ajudante com View only lê o mesmo chat, presentes, apoiadores e análises que você, valores em dinheiro inclusive. Se alguém não deve ver isso, não o pareie; envie um relatório ou use os alertas da equipe.

### O que você, o dono, pode ver sobre os ajudantes

O nome de cada pessoa, o acesso dela, quando se conectou pela última vez e o endereço da sua rede de onde se conectou. Nada mais sobre o celular dela é registrado. O nome dela aparece ao lado das notas que escreve, para todos os pareados, e continua nessas notas depois que você a remove.

### O que fica onde

- **Chaves de pareamento.** O app guarda só uma forma embaralhada da chave de cada ajudante, então um link não pode ser mostrado duas vezes. A sua própria chave de pareamento e as chaves do Discord e do Telegram ficam no arquivo de configurações no PC como são: quem consegue abrir a sua conta do Windows pode lê-las.
- **Na sua rede**, a conexão do app do celular não é criptografada. Use em uma rede em que você confia.
- **Um arquivo para outro PC** não contém a lista de ajudantes nem nenhuma chave de pareamento. Importar um arquivo deixa os pareamentos daquele PC como estavam, então em um PC novo você liga o app do celular e adiciona os seus ajudantes de novo.

### Quando um espectador pede para ser removido

No PC, clique com o botão direito na pessoa → **Erase this person's data…**. Isso apaga o que o app salvou sobre ela, inclusive a sua nota sobre ela e todas as versões anteriores dessa nota, e pode impedir que ela seja guardada de novo. Não alcança o que já saiu do PC: um relatório que alguém recebeu, uma mensagem do Discord ou do Telegram, uma gravação salva no celular de um ajudante, um arquivo feito para outro PC. Peça a quem os tem que os apague. Gravações, clipes e capturas de tela que mostram a pessoa também não são alterados; apague os arquivos se eles devem sumir. Os detalhes estão no [FAQ](faq.md#a-viewer-asked-me-to-remove-their-data-how-do-i-do-that).

### Boas práticas para uma equipe

1. **Um link por pessoa.** Nunca compartilhe o seu próprio código nem o link de um ajudante com uma segunda pessoa. Assim, remover uma pessoa não incomoda ninguém, e cada nota leva o nome certo.
2. **Comece com View only.** Dê Full access às pessoas que realmente precisam pausar, gravar ou adicionar contas.
3. **Leia as suas notas antes de compartilhá-las.** Ligue as notas sobre espectadores só quando tudo nelas puder ser lido pela equipe inteira. Escreva as notas como se o espectador pudesse um dia pedir para vê-las.
4. **Remova as pessoas quando saírem da equipe,** no mesmo dia. Olhe "last connected" de vez em quando; remova quem você não reconhece e pressione **New key** para o seu próprio código.
5. **Mantenha os alertas da equipe em um canal privado.** Use um canal do Discord ou um chat do Telegram em que só a equipe esteja, e marque só os alertas de que a equipe precisa. Os alertas podem levar o nome ou as palavras de um espectador.
6. **Trate links, códigos e chaves como senhas.** Envie um link de pareamento direto à pessoa, nunca em um grupo. Não poste uma captura de tela da página Phone app ou Notifications.
7. **Envie relatórios só ao apresentador e às pessoas que ele indicar.** Eles listam os espectadores e o que cada um deu.
8. **Apague o que só era necessário uma vez:** um arquivo feito para outro PC, uma gravação enviada a um celular, uma lista exportada.
9. **As gravações de outras pessoas são responsabilidade sua.** Se você pode gravar, guardar ou postar a live de outra pessoa depende da lei do lugar onde você está e dos direitos dela. Combinem na equipe quem pode postar o quê e apague uma gravação quando a pessoa que aparece nela pedir.
10. **Só em uma rede em que você confia.** Desligue o app do celular enquanto o PC estiver em um Wi-Fi público.
