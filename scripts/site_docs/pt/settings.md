# Referência das configurações

Toda configuração fica na página **Settings** e é salva à medida que você a altera. Esta página é gerada a partir de `tthostkit/settings_schema.py`.

As configurações **por conta** podem ser substituídas para uma só conta em **Accounts → Overrides**. **Reiniciar** significa que a mudança só vale depois de reiniciar o app.

## General

| Setting | Default | Notes |
|---|---|---|
| Language | auto | O idioma do app. O botão English ao lado sempre volta para o inglês. |
| Theme | Dark | Cores escuras ou claras. 'Follow Windows' segue a configuração do seu Windows. |
| Sidebar | Pinned open | Pinned mantém o menu aberto. Auto-hide reduz o menu a ícones e o abre quando você aponta para ele. |
| Sidebar side | Follow the language | Põe o menu à esquerda ou à direita. 'Follow the language' põe à direita para árabe e urdu, e à esquerda nos demais. |
| Back and Forward bar | On | Mostra de onde você veio, com Back e Forward no canto superior direito. Alt+Left, Alt+Right e os botões laterais do mouse também funcionam. |
| Start with Windows | On | Abre o TT HostKit automaticamente quando você entra no Windows, para você nunca perder uma live. |
| Start minimised to tray | On | Quando inicia com o Windows, espera em silêncio na bandeja em vez de abrir uma janela. |
| Close button hides to tray | Off | On: o X esconde a janela na bandeja e continua acompanhando. Off: o X fecha o app por completo. |
| Ask before quitting | Off | Pergunta 'Tem certeza?' antes de sair, para você não parar de acompanhar por acidente. |
| Log level | Info | Quanta informação vai para a página Logs. Deixe em Info, a menos que vá relatar um problema. |
| Browse | On | Mostra Browse no menu. Desligue se você nunca olha o TikTok dentro do app; nada é apagado. |
| Analytics | On | Mostra Analytics no menu. Desligue se você só grava lives; nada é apagado. |
| Search | On | Mostra Search no menu. Desligue se você nunca busca em chats e pessoas; nada é apagado. |
| Activity | On | Mostra Activity no menu. Desligue se você não lê a lista de eventos; eles continuam sendo guardados. |
| Recordings | On | Mostra Recordings no menu. Desligue se você não grava lives; os arquivos já salvos ficam. |
| Live co-pilot | On | Mostra os botões Co-pilot em Analytics e no visualizador de live. Desligue se você nunca faz live; nada é apagado. |

## Monitoring

| Setting | Default | Notes |
|---|---|---|
| Profile check interval | 900 s | Com que frequência verificar o perfil de cada pessoa: novos seguidores e mudanças de nome, bio e foto. _(por conta)_ |
| Posts check interval | 1200 s | Com que frequência procurar novos vídeos e posts de fotos. _(por conta)_ |
| Stories check interval | 1800 s | Com que frequência procurar novos stories. Os stories somem após 24 horas, então a cada 30 minutos basta. _(por conta)_ |
| Follower / following list interval | 86400 s | Com que frequência reler as listas de seguidores e de quem a pessoa segue. São listas grandes, então uma vez por dia é razoável. _(por conta)_ |
| Live check interval | 60 s | Com que frequência verificar se alguém entrou ao vivo. Menos tempo significa alertas mais rápidos, mas mais tráfego. _(por conta)_ |
| Check more often near usual live times | On | Perto do horário em que uma conta costuma entrar ao vivo, as verificações ocorrem duas vezes mais seguido (nunca abaixo de 30 segundos). _(por conta)_ |
| Jitter | 20 % | Soma um pouco de aleatoriedade ao horário de cada verificação, para o app se comportar menos como um robô. |
| Stagger between accounts | 8 s | Espalha as primeiras verificações quando o app inicia, em vez de verificar todas as contas de uma vez. |
| Concurrent requests | 3 | Quantas verificações podem rodar ao mesmo tempo. Menos é mais leve para a sua conexão. |
| Request timeout | 30 s | Quanto esperar a resposta do TikTok antes de desistir daquela verificação. |
| Backoff base | 60 s | Depois de uma verificação que falhou, espera este tempo antes de tentar de novo. A espera dobra a cada nova falha. |
| Backoff ceiling | 600 s | O máximo que o app espera entre tentativas quando algo continua falhando. |
| Alert after consecutive failures | 5 | Avisa quando uma conta falhou este número de verificações seguidas. |
| Follower milestone step | 1000 | Alerta quando os seguidores passam de um número redondo, por exemplo a cada 1.000. Use 0 para desligar. _(por conta)_ |
| Minimum gap between history points | 600 s | Com que frequência um ponto é salvo no gráfico de seguidores quando nada mudou. As mudanças são sempre salvas. |

## Live

| Setting | Default | Notes |
|---|---|---|
| Auto-connect to live chat | On | Quando alguém entra ao vivo, entra no chat em silêncio (sem login) para registrar comentários, presentes e convidados. _(por conta)_ |
| Auto-open live viewer | Off | Abre a janela do visualizador de live automaticamente assim que alguém entra ao vivo. _(por conta)_ |
| Auto-record lives | Off | Grava cada live em um arquivo de vídeo no seu PC automaticamente. _(por conta)_ |
| Viewer starts muted | On | O visualizador de live abre sem som. Clique no alto-falante para ativar o som. |
| Viewer volume | 60 % | Volume inicial do visualizador de live. |
| Stream quality | Best available | Qualidade do vídeo para assistir e gravar. Menos qualidade usa menos internet e menos espaço em disco. |
| Save chat logs | On | Guarda uma cópia do chat, dos presentes e dos convidados de cada live para você ler depois. _(por conta)_ |
| Log viewer joins | Off | Também registra todos que entram na live. Útil para localizar pessoas, mas deixa os registros muito maiores. |
| Chat lines kept in viewer | 2000 | Quantas mensagens do chat o visualizador mantém na tela. As mais antigas saem de vista. |
| Reconnect attempts | 5 | Se a conexão com a live cair enquanto a pessoa ainda está ao vivo, tenta reconectar este número de vezes. |
| End-of-live grace | 90 s | Depois que a conexão cai, espera este tempo antes de decidir que a live realmente terminou. |
| Chat keywords to alert on | auto | Palavras ou nomes a procurar nos chats das lives, separados por vírgulas. Você recebe um alerta quando um deles é dito. _(por conta)_ |
| Keyword alert cooldown | 120 s | Depois de um alerta de palavra, fica quieto sobre a mesma palavra na mesma live por este tempo. |
| ffmpeg | auto | A ferramenta gratuita que grava as lives. Deixe vazio e o app a encontra para você. |
| Recordings to keep per account | 0 recordings | Só as gravações mais novas de cada conta são mantidas; as mais antigas vão para a Lixeira. 0 mantém todas. _(por conta)_ |
| Make recordings smaller | Off: keep as recorded | Depois que uma live termina, codifica a gravação de novo para ocupar menos espaço. Usa o processador do PC por algum tempo. _(por conta)_ |
| Custom: quality number | 29 | Para Custom. 18 é quase como gravado, 40 é muito pequeno e suave. De 26 a 32 serve para a maioria das lives. _(por conta)_ |
| Custom: picture size | Keep the size | Para Custom. Diminui a própria imagem, o que economiza mais espaço. _(por conta)_ |
| Encode with | H.265: smallest | H.265 gera o menor arquivo. H.264 é maior, mas toca em qualquer coisa, inclusive celulares antigos e editores. |
| Recording format | MP4 (remux after) | Tipo de arquivo das gravações. MP4 toca em todo lugar. TS é o arquivo bruto e o mais seguro se o PC travar. |
| Maximum recording length | 6.0 h | Para uma gravação depois deste tempo, para que uma live esquecida não encha o seu disco. _(por conta)_ |
| Stop recording below free space | 5.0 GB | Para de gravar se o seu disco chegar tão perto de ficar cheio. |
| Warn when free space is below | 10.0 GB | O status da gravação avisa quando o disco das gravações tem menos espaço livre que isto, antes que a gravação precise parar. |

## Guests & audience

| Setting | Default | Notes |
|---|---|---|
| Detect guests in watched rooms | On | Mostra quem entra na tela com o apresentador em lives com vários convidados. _(por conta)_ |
| Alert on every guest | Off | Alerta para cada convidado. Off: alerta só quando alguém que você acompanha entra como convidado. |
| Resolve guest names | On | Descobre os nomes dos convidados comparando-os com pessoas vistas no chat ou em lives anteriores. |
| Audience spotting | On | Observa os chats das lives atrás das pessoas que importam para você e avisa quando elas aparecem. |
| Spot watched accounts in audiences | On | Também localiza as contas da sua lista Accounts quando aparecem na live de outra pessoa. |
| Extra people to spot | auto | Outros @usernames para procurar nas lives, separados por vírgulas. Você não precisa acompanhá-los. |
| Spot alert cooldown per person/room | 1800 s | Depois de localizar alguém, espera este tempo antes de alertar sobre a pessoa de novo na mesma live. |

## Followers & following

| Setting | Default | Notes |
|---|---|---|
| Cache follower and following lists | On | Guarda uma cópia de quem segue cada conta e de quem ela segue, para você buscar e ver mudanças. _(por conta)_ |
| Cache followers | On | Inclui a lista de quem segue a conta. _(por conta)_ |
| Cache following | On | Inclui a lista de quem a conta segue. _(por conta)_ |
| Most people kept per list | 20000 | Para de ler uma lista depois deste número de pessoas. Listas enormes levam muito tempo e muitas requisições. _(por conta)_ |
| Pause between pages | 1.5 s | Pausa curta entre as páginas de uma lista, para o TikTok não ser acessado rápido demais. |

## Insights & clips

| Setting | Default | Notes |
|---|---|---|
| Value of one diamond | 0.005 | Mais ou menos quanto rende um diamante de presente, usado na estimativa de ganhos. Os pagamentos reais variam. _(por conta)_ |
| Currency symbol | $ | O símbolo de moeda mostrado ao lado das estimativas de ganhos. _(por conta)_ |
| Clip lead-in | 15 s | Quanto vídeo guardar antes de um destaque ao fazer um clipe. |
| Clip lead-out | 20 s | Quanto vídeo guardar depois de um destaque ao fazer um clipe. |
| Clip export | Instant, lossless | Instant é rápido e mantém a qualidade total, mas pode começar um segundo antes. Frame-accurate é exato, mas mais lento. |
| Chat subtitle display time | 4.0 s | Quanto tempo cada mensagem do chat fica na tela nas legendas de chat exportadas. |
| Gone quiet after | 3 lives | Um grande apoiador é marcado como 'gone quiet' depois de faltar a este número de lives suas seguidas. |
| Follower attribution window | 172800 s | Um seguidor novo ou perdido é creditado à última live ou post dentro deste tempo antes dele. |
| Highlight reel length | 60 s | Mais ou menos quanto deve durar o vídeo de melhores momentos automático. |
| Captions on reel moments | On | Mostra uma legenda curta em cada momento do vídeo, como 'Gift burst'. |
| Vertical reel (9:16) | On | Deixa o vídeo em pé (9:16) para TikTok, Reels e Shorts. Off mantém o formato da gravação. |

## Goals & reports

| Setting | Default | Notes |
|---|---|---|
| Monthly diamond goal | 0 | O Analytics mostra o seu ritmo em relação a ela. 0 = sem meta. Cada conta pode ter a sua. _(por conta)_ |
| Monthly follower goal | 0 | Novos seguidores a ganhar em um mês. 0 = sem meta. Cada conta pode ter a sua. _(por conta)_ |
| Make a monthly report | On | No início de cada mês, um relatório de uma página do mês anterior é salvo para cada apresentador que entrou ao vivo. |
| Tell me about unusual lives | On | Depois de uma live: um recorde, um grande presenteador de volta após uma pausa, ou uma live bem abaixo do seu normal. |
| Raise the live goal when it is reached | Off | A meta do co-pilot sobe pelo passo abaixo cada vez que você a alcança. _(por conta)_ |
| Raise it by | 25 % | Quanto mais alta fica a próxima meta. _(por conta)_ |
| Never raise it past | 0 | 0 = sem limite. _(por conta)_ |
| Show take-home money | Off | Acrescenta o que sobra para você depois da parte da plataforma e da taxa da sua agência, ao lado do valor estimado. _(por conta)_ |
| Platform's share | 0.0 % | A parte do valor de um diamante que a plataforma retém. 0 se o valor do seu diamante já é o que você recebe. _(por conta)_ |
| Agency's fee | 0.0 % | Descontada do que sobra depois da parte da plataforma. _(por conta)_ |
| Show the forecast | On | Uma estimativa de diamantes para as horas que você planeja, em Analytics → Overview. |
| Hours I plan to go live | 10.0 h | A previsão é para este número de horas. _(por conta)_ |
| Base it on my last | 12 lives | Quantas lives recentes a estimativa usa. |
| Ideal length: lives needed | 2 lives | Um trecho de uma live só é avaliado quando pelo menos este número de lives durou tanto. |
| Ideal length: tailing off means | 40 % | O ritmo caiu quando fica abaixo desta parte do seu melhor trecho. |
| Hosts side by side: measures | auto | Deixe vazio para todas. Escolha entre: lives, hours, diamonds, value, rate, gifters, peak, viewers, comments, follows. |
| Rival to compare with | auto | O @username de outro apresentador que este app acompanha. Vazio = o apresentador acompanhado com quem você divide mais espectadores. _(por conta)_ |
| Posts: a live counts as following if within | 24 h | Horas entre um post e o início da live seguinte. |
| Posts: compare with my last | 10 lives | O seu normal é a taxa do meio de tantas lives anteriores. |
| Posts: a gap needs at least | 2 posts | Um intervalo entre postar e entrar ao vivo só é chamado de melhor com este número de posts. |
| Posts: your usual needs at least | 5 posts | Um post só é chamado de acima ou abaixo do seu normal quando pelo menos este número de outros posts tem uma leitura na mesma idade. |
| Posts: a best day or hour needs at least | 3 posts | Um dia ou uma hora só é apontado como o melhor momento para postar quando tem pelo menos este número de posts. |
| Posts: taking off means | 3.0 times usual | Um post recente está decolando quando suas visualizações chegam a este múltiplo do normal da conta na mesma idade. Menos alerta com mais frequência. _(por conta)_ |
| Best times: diamonds per viewer hour | On | Acrescenta esta medida ao mapa de calor Best times. |
| Message for a supporter gone quiet | Hi {name}, we have missed you in {host}'s lives. Hope to see you again soon! | Copiada para a área de transferência para você mesmo enviar. Você pode usar {name}, {username}, {host} e {days}. _(por conta)_ |

## Live helpers

| Setting | Default | Notes |
|---|---|---|
| Warn when the room is emptying | On | O co-pilot avisa quando os espectadores ou o chat caem rápido. |
| Warn at a fall of | 30 % | Que tamanho de queda de espectadores ou de chat conta como uma queda. |
| Measured over | 120 s | O intervalo de tempo em que a queda é medida. |
| Then stay quiet for | 300 s | Para que uma queda não avise de novo e de novo. |
| Watch | Viewers and chat | Se observa o número de espectadores, o ritmo do chat ou os dois. |
| Tell me when a top supporter arrives | On | Mostrado no co-pilot quando alguém dos segmentos abaixo entra na sua live. |
| Which supporters | Whale, Regular | Segmentos de Analytics → Gifters: Whale, Regular, New, Lapsed, One-time, Occasional. |
| Sound | No sound | Um som quando um grande apoiador chega, tocado neste PC. |
| Show the battle gap | On | Sob a barra da batalha: a diferença, a velocidade de pontuação de cada lado e o que você precisa para empatar. |
| Highlight the last | 30 s | Os segundos finais de uma batalha ficam destacados. |
| Scoring rate measured over | 30 s | As taxas de pontuação sob a barra da batalha são calculadas como média deste tempo. |
| Hide repeated messages | On | Uma mensagem repetida demais fica fora das listas do co-pilot. |
| Repeated at least | 3 times | Quantas vezes a mesma mensagem precisa aparecer antes de ser escondida. |
| Within | 60 s | As repetições precisam ocorrer dentro deste tempo. |
| My warn words | auto | Sua própria lista. O co-pilot marca um comentário que contenha uma delas. Não diz nada sobre as regras do TikTok. |
| Moderator view | Off | O co-pilot sem valores em dinheiro, para quem ajuda na sala. |
| Panels to show | alerts, questions, returning, first, goal | Qualquer destes: alerts, questions, returning, first, goal. |
| Digest after every live | On | Melhores momentos, maiores quedas, novos grandes presenteadores e algumas sugestões, salvo quando uma live termina. |
| Top moments to list | 5 | Quantos dos melhores momentos da live o resumo lista. |
| Drop-offs to list | 3 | Quantas das maiores quedas de espectadores o resumo lista. |
| A drop-off is a fall of | 20 % | Espectadores caindo esta parte de um minuto para o seguinte. |
| Top gifters to check for new faces | 5 | O resumo cita qualquer novato entre este número de grandes presenteadores. |
| Overlays for OBS | Off | Serve cinco páginas de fonte de navegador somente neste PC: barra de meta, ranking de presenteadores, presentes recentes, resultado de enquete e vencedor de sorteio. _(reiniciar)_ |
| Port | 8765 | As páginas ficam em http://127.0.0.1:<port>/ neste PC. _(reiniciar)_ |
| Leaderboard rows | 5 | Quantos presenteadores o overlay do ranking mostra. |
| Recent gifts shown | 6 | Quantos dos últimos presentes o overlay de presentes recentes mostra. |
| Gift-tier triggers | Off | Escreve uma linha em Triggers/events.jsonl e no servidor de overlays quando um presente atinge um nível, para outras ferramentas. |
| Tiers (diamonds) | 100, 1000, 5000 | Um presente dispara o nível mais alto que alcança. |
| Remind me before a planned live | 15 min | Um alerta com esta antecedência de um horário do seu plano semanal (co-pilot → Before you go live). 0 = sem lembretes. |
| Speak alerts during a live | Off | Enquanto o co-pilot está aberto para uma live, o PC fala os eventos escolhidos abaixo. Nada é enviado à própria live. |
| Mute voice alerts for now | Off | Silencia a fala e os sons sem mudar as suas escolhas. O botão de alto-falante do co-pilot faz o mesmo. |
| A gift arrives | Say it | O que acontece quando chega um presente do tamanho abaixo ou maior: quem enviou e o nome são falados, ou toca um som curto. |
| Only gifts worth at least | 100 diamonds | Presentes menores ficam em silêncio, para uma sequência de rosas não falar por cima de você. |
| A top supporter arrives | Say it | Quando alguém dos segmentos escolhidos (Supporter arrives, acima) entra: 'Maya is here', ou um som curto. |
| A new follower | Nothing | Quando alguém segue durante a live. Desligado por padrão: numa live movimentada é muita fala. |
| A question in chat | Nothing | Quando um comentário termina com ponto de interrogação, ele é lido em voz alta. Desligado por padrão. |
| Voice volume | 80 % | Quão alta é a voz. Os sons usam o volume do seu sistema. |
| Voice speed | 0 | 0 é a velocidade normal da voz. Menos é mais lento, mais é mais rápido. |
| Voice | auto | O nome de uma voz instalada. Vazio = a voz padrão do seu sistema. Escolha em uma lista em Voice alerts, no co-pilot. |
| Pause between lines | 1.5 s | Silêncio deixado depois de cada linha falada, para os alertas nunca se misturarem. |
| Lines that may wait | 5 | Quando há mais linhas que isto esperando, a mais antiga é descartada, para uma chuva de presentes nunca falar por minutos. |

## Live co-pilot

| Setting | Default | Notes |
|---|---|---|
| Goal | Diamonds | O que a barra de progresso na janela do co-pilot conta durante uma live. |
| Goal target | 1000 | O número que você quer alcançar em uma live. 0 esconde a barra de meta. |
| Question stays open for | 180 s | Quanto tempo uma pergunta sem resposta fica no co-pilot antes de sair. |
| Window opacity | 92 % | Quão transparente é a janela do co-pilot, para você mantê-la sobre outros apps. |
| Text size | 13 px | Tamanho do texto na janela do co-pilot. |
| Open when my account goes live | Off | Abre o co-pilot automaticamente quando a conta abaixo entra ao vivo. |
| My account | auto | Seu próprio @username. O co-pilot trata esta conta como o apresentador. |

## Weekly digest

| Setting | Default | Notes |
|---|---|---|
| Make a weekly digest | On | Uma vez por semana, gera um resumo de uma página com crescimento, melhor live, grandes apoiadores e melhor horário. |
| Day | Monday | Em que dia o resumo semanal é gerado. |
| Time | 09:00 | Em que horário do dia o resumo semanal é gerado. |
| Send headline to phone | On | Também envia os números principais ao seu celular, se os alertas no celular estiverem ligados. |
| Open the digest when it is ready | Off | Abre a página do resumo no seu navegador assim que ele é gerado. |

## Posts

| Setting | Default | Notes |
|---|---|---|
| Track posts | On | Observa novos vídeos e posts de fotos. _(por conta)_ |
| Auto-download new posts | On | Salva cada novo post no seu PC assim que ele aparece. _(por conta)_ |
| Download existing posts at first check | Off | Também salva os posts que já existiam quando você adicionou a conta. _(por conta)_ |
| Track stories | On | Observa novos stories. _(por conta)_ |
| Auto-download stories | On | Salva os stories no seu PC antes que desapareçam após 24 horas. _(por conta)_ |
| Posts examined per check | 30 | Quantos dos posts mais novos olhar a cada verificação. 30 é bastante, a menos que alguém poste muito. |
| yt-dlp format | bv*+ba/b | Avançado: que qualidade de vídeo o downloader escolhe. Deixe como está, a menos que saiba que precisa mudar. |
| gallery-dl fallback for photo posts | On | Usa uma segunda ferramenta de download para slideshows de fotos quando a primeira não consegue. |
| Download timeout | 600 s | Desiste de um download se ele demorar mais que isto. |
| Download sub-folder | {handle} | Como os downloads são organizados em pastas, por exemplo uma pasta por conta. |
| Latest posts shown for an account | 12 posts | Quantos posts o Overview de uma conta mostra no início. Mais soma o mesmo número de novo. Cada conta pode ter o seu. _(por conta)_ |
| Track post performance | On | Registra as visualizações e curtidas de cada post recente ao longo do tempo, para você ver como ele cresceu. _(por conta)_ |
| Sample views and likes every | 3600 s | Com que frequência as visualizações e curtidas são anotadas. Elas são lidas durante a verificação normal de posts. _(por conta)_ |
| Track each post for | 14 days | Posts mais antigos que isto deixam de ser amostrados. |

## Notifications

| Setting | Default | Notes |
|---|---|---|
| Alerts on | On | Off: sem pop-ups e sem alertas no celular. Cada conta pode ser desligada por si; a atividade dela continua registrada. _(por conta)_ |
| Windows toasts | On | Mostra notificações pop-up neste PC. |
| Toast sound | On | Toca um som a cada pop-up. |
| Which sound | Windows default | O som que um alerta toca. Cada conta pode ter o seu, para você saber quem é sem olhar. _(por conta)_ |
| My own sound file | auto | Um arquivo .wav para tocar quando 'My own sound file' é escolhido. Cada conta pode ter o seu. _(por conta)_ |
| ntfy push to phone | Off | Envia alertas ao seu celular com o app gratuito ntfy. Escaneie o código QR acima para configurar. |
| ntfy server | https://ntfy.sh | O serviço ntfy a usar. Deixe como ntfy.sh, a menos que você mantenha o seu. |
| ntfy topic | auto | O nome do seu canal privado para alertas no celular. Quem o souber pode lê-los, então mantenha em segredo. |
| ntfy access token | auto | Só é necessário se você mantém o seu próprio servidor ntfy protegido por senha. |
| Attach cover/avatar images | On | Acrescenta a foto de perfil ou a capa do vídeo aos alertas no celular. |
| Discord alerts for a team | Off | Envia os alertas marcados em Events a um canal do Discord. Todos naquele canal podem lê-los. |
| Discord webhook link | auto | Cole o link do webhook das configurações do canal (Integrations, Webhooks). Mantenha-o privado: ele permite que qualquer pessoa poste ali. |
| Telegram alerts for a team | Off | Envia os alertas marcados em Events a um chat do Telegram por meio do seu próprio bot. Todos naquele chat podem lê-los. |
| Telegram bot token | auto | O token que o BotFather deu para o seu bot. Mantenha-o privado: ele permite que qualquer pessoa envie como o bot. |
| Telegram chat ID | auto | O número do chat ou grupo em que o bot posta (o de um grupo começa com -), ou um @channelname público. |
| Do not disturb | Off | Silencia todos os alertas. Tudo continua registrado em Activity. |
| Quiet hours | Off | Liga o horário de silêncio, por exemplo durante a noite. |
| Quiet from | 23:00 | Quando o horário de silêncio começa. |
| Quiet until | 07:30 | Quando o horário de silêncio termina. |
| During quiet hours | Deliver silently | O que acontece durante o horário de silêncio: os alertas chegam em silêncio, ficam retidos, ou só as lives passam. |
| Toast 'Mute' button duration | 60 min | Por quanto tempo o botão Mute de um pop-up silencia os alertas. |

### Per-event notifications

| Event | Windows toast | Phone (ntfy) | ntfy priority |
|---|---|---|---|
| Account went live | On | On | 4 |
| Live ended | Off | Off | 2 |
| New post | On | On | 3 |
| A post is taking off | On | On | 3 |
| New story | On | On | 3 |
| Guest joined a watched host | On | Off | 3 |
| Watched account is a guest elsewhere | On | On | 4 |
| Watched person spotted in a live audience | On | On | 3 |
| Keyword said in a live chat | On | Off | 3 |
| Nickname changed | On | On | 3 |
| Bio changed | On | Off | 2 |
| Avatar changed | On | Off | 2 |
| Follower milestone | On | Off | 2 |
| Recording finished | On | Off | 2 |
| Post downloaded | Off | Off | 1 |
| Repeated errors / account unreachable | On | Off | 3 |
| TT HostKit update available | On | Off | 2 |
| Weekly digest ready | On | On | 3 |
| A record live (most diamonds or viewers yet) | On | On | 3 |
| A top gifter is back after a gap | On | Off | 3 |
| A live far below your usual | Off | Off | 2 |
| Monthly report ready | On | Off | 2 |
| Digest after a live ready | On | Off | 2 |
| A live was not recorded, or only in part | On | On | 4 |
| A planned live is about to start | On | On | 4 |

## Phone app

| Setting | Default | Notes |
|---|---|---|
| Phone app | Off | Serve um TT HostKit do tamanho de um celular aos celulares que você pareia escaneando um código. Só no seu próprio Wi-Fi; desligado por padrão. |
| Let the phone make changes | On | On: um celular pareado pode pausar, verificar, gravar e adicionar contas. Off: ele só pode olhar. Ele nunca pode apagar. |
| Port | 8787 | A porta em que o app do celular é servido. O Windows pode pedir uma vez para liberá-la em redes privadas: diga sim. |
| Pairing key | auto | O segredo dentro do código de pareamento. Qualquer pessoa no seu Wi-Fi que o tenha pode abrir o app do celular, então mantenha-o privado. |
| Show notes about viewers in the phone app | Off | On: as notas sobre espectadores aparecem no app do celular para todos os pareados. Off: ficam só neste PC. |
| View-only people may write notes | Off | On: quem tem só visualização também pode escrever notas sobre espectadores e notas de passagem de turno. Essas pessoas continuam sem poder alterar mais nada. |

## Capture

| Setting | Default | Notes |
|---|---|---|
| Screenshot shortcut | Ctrl+Shift+S | Funciona em todas as janelas do app. Vazio = sem atalho. |
| Copy each screenshot to the clipboard | On | Pronta para colar em um chat ou em um editor. |
| Screenshots folder | auto | Vazio = <data>/Screenshots. Uma pasta por conta dentro dela. |
| Record shortcut | Ctrl+Shift+R | Inicia e para uma gravação da janela da frente. Vazio = sem atalho. |
| Record sound | On | O que o PC está tocando (a live ou o replay como você ouve) entra na gravação. |
| Recording shape | As the window | Um formato fixo encaixa a janela dentro daquele quadro. |
| Save the last | 30 s | Quanto de uma live o atalho 'Save the last seconds' recorta da gravação em andamento. |
| Save the last seconds shortcut | Ctrl+Shift+L | Vazio = sem atalho. |
| Card size | 9:16 vertical, 1080x1920 (TikTok, Reels, Shorts) | O formato dos cartões para compartilhar e dos cartões animados. |
| Show the TikTok safe-zone guide | Off | Marca onde ficam os botões e a legenda do próprio TikTok, no modo de apresentação e nas prévias dos cartões. Nunca em um arquivo salvo. |
| Presentation mode shortcut | Ctrl+Shift+P | Vazio = sem atalho. Esc sempre sai do modo de apresentação. |
| Text size in presentation mode | 125 % | Texto maior se lê melhor em um celular. 100 % é o tamanho normal. |
| Stamp captures with the brand | On | Acrescenta uma faixa fina com a foto do apresentador, o @ e o seu crédito sob capturas de tela, imagens de painéis e gravações daquele apresentador. _(por conta)_ |
| Brand colour | #7C6CFF | Uma cor como #RRGGBB. Usada nos cartões e na faixa. _(por conta)_ |
| Second brand colour | #22D3EE | Uma cor como #RRGGBB. _(por conta)_ |
| Editor's credit | auto | Por exemplo: Edit by @yourname. Mostrado pequeno nos cartões e na faixa. _(por conta)_ |
| Hashtags for captions | #tiktoklive #live | Acrescentadas a toda legenda redigida. _(por conta)_ |

## TikTok account

| Setting | Default | Notes |
|---|---|---|
| Use my sign-in for checks | Off | Deixa as verificações e os downloads verem o que a sua conta pode ver. Off é o mais seguro: o TikTok pode limitar contas usadas por ferramentas. |

## Network

| Setting | Default | Notes |
|---|---|---|
| Proxy | auto | Deixe vazio se a sua VPN cobre o PC inteiro. Só preencha se você usa um app de proxy. _(reiniciar)_ |
| Browser impersonation | Chrome | Qual navegador o app finge ser quando fala com o TikTok. Chrome funciona melhor. |
| Pause checks while offline | On | Se o TikTok não pode ser alcançado (por exemplo, a VPN está desligada), pausa as verificações em vez de acumular erros. |
| Offline retry | 20 s | Enquanto está offline, com que frequência testar se o TikTok voltou a ser alcançável. |

## Storage

| Setting | Default | Notes |
|---|---|---|
| Data folder | auto | Pasta principal dos dados do app. Deixe vazio para o local padrão do Windows. _(reiniciar)_ |
| Downloads folder | auto | Onde vão os posts e stories salvos. Deixe vazio para mantê-los na pasta de dados. _(reiniciar)_ |
| Recordings folder | auto | Onde vão as lives gravadas. Escolha um disco grande se você grava muito. _(reiniciar)_ |
| Chat logs folder | auto | Onde vão os chats de lives salvos. _(reiniciar)_ |
| Keep logs for | 14 days | Os arquivos de log antigos são apagados depois de tantos dias. |
| Keep cache for | 30 days | Os arquivos temporários (imagens, prévias) são limpos depois de tantos dias. |
| Keep activity for | 365 days | As entradas de Activity mais antigas que isto são removidas. |
| Clean up automatically | Off | Aplica as regras abaixo sozinho algumas vezes por dia. Off: nada abaixo é removido até você limpar manualmente. |
| Keep recordings for | 0 days | As gravações mais antigas que isto vão para a Lixeira. 0 as mantém para sempre. |
| Most space for recordings | 0 GB | Quando as gravações ocupam mais espaço que isto, as mais antigas saem primeiro. 0 significa sem limite. |
| Keep saved posts for | 0 days | Os posts e stories salvos mais antigos que isto vão para a Lixeira. 0 os mantém para sempre. |
| Keep chat and gifts of lives for | 0 days | As lives mais antigas perdem o chat e os presentes, então saem de Replay, Search e Insights. 0 os mantém para sempre. |
| Keep clips for | 0 days | Os clipes e vídeos de melhores momentos mais antigos que isto vão para a Lixeira. 0 os mantém para sempre. |
| Keep exports for | 0 days | Os arquivos exportados mais antigos que isto vão para a Lixeira. 0 os mantém para sempre. |
| Keep screenshots and app recordings for | 0 days | As capturas de tela, gravações do app e cartões mais antigos que isto vão para a Lixeira. 0 os mantém para sempre. |
| Keep follower history for | 0 days | Os pontos do gráfico de seguidores mais antigos que isto são removidos. 0 mantém todo o histórico. |
| Keep post view samples for | 0 days | As leituras de visualizações de posts mais antigas que isto são removidas. 0 mantém todas. |
| Keep "no longer listed" followers for | 0 days | As pessoas que saíram de uma lista de seguidores são esquecidas depois de tanto tempo. 0 as mantém para sempre. |
| Keep remembered viewers for | 0 days | Os espectadores não vistos em uma live por tanto tempo são esquecidos. 0 os mantém para sempre. |

## Updates

| Setting | Default | Notes |
|---|---|---|
| Check GitHub for app updates | On | Procura uma versão mais nova do TT HostKit uma vez por dia. |
| Install app updates automatically | Off | Instala novas versões sozinho. Off: você é consultado antes. Nunca atualiza no meio de uma gravação. |
| Include pre-releases | Off | Também oferece versões de teste antes de ficarem prontas. Deixe desligado para ter estabilidade. |
| Auto-update tools | On | Mantém as ferramentas de download atualizadas. O TikTok muda com frequência, então isso mantém tudo funcionando. |
| Check every | 24 h | Com que frequência procurar atualizações. |
| Update yt-dlp | On | Mantém o downloader de vídeo atualizado. |
| Update gallery-dl | On | Mantém o downloader de fotos atualizado. |
| Update TikTokLive | Within 7.x only | Mantém a ferramenta de chat de live atualizada. 'Within 7.x' evita grandes mudanças que poderiam quebrar recursos. |
