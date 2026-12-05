# Solução de problemas

## Comece aqui: três verificações que resolvem a maioria dos problemas

1. **Olhe os Logs.** About → **Open logs** (ou Ctrl+Shift+G) diz o que falhou e por quê, em palavras simples. Os arquivos ficam em `<data folder>\Logs`.
2. **Olhe a parte de baixo da barra lateral.** Ela diz se o app está acompanhando, em pausa, offline ou sendo limitado pelo TikTok.
3. **Confira a versão.** **About** mostra a versão e tem o botão de atualização. Muitas falhas já estão corrigidas na versão mais nova.

Ache o seu problema abaixo, pelo lugar onde ele acontece. Cada linha diz o que você vê, por quê e o que fazer.

- [Instalar e iniciar](#installing-and-starting)
- [Idioma](#language)
- [Conectar ao TikTok](#connecting-to-tiktok)
- [Alertas no PC](#alerts-on-the-pc)
- [Alertas no celular](#alerts-on-your-phone)
- [O app do celular](#the-phone-app)
- [Gravação](#recording)
- [Assistir e replay](#watching-and-replay)
- [Pessoas, listas e números](#people-lists-and-numbers)
- [Armazenamento](#storage)
- [Atualizar](#updating)
- [No Mac](#on-a-mac)
- [Redefinir as configurações](#reset-the-settings)
- [Relatar um problema](#report-a-problem)

## Instalar e iniciar

| O que você vê | Por quê | O que fazer |
|---|---|---|
| Uma caixa azul: **Windows protected your PC** | O instalador não é assinado com um certificado pago, então o Windows avisa sobre ele como sobre qualquer programa novo de um desenvolvedor pequeno | Clique em **More info** e depois em **Run anyway**. Você pode conferir o arquivo antes: veja "Check your download" na [página de download](https://tthostkit.github.io/download.html). |
| A linha do PowerShell baixou tudo e depois nada foi configurado | Uma cópia antiga da linha de instalação não conseguia rodar a configuração em um PC com a política de scripts padrão do Windows | Rode a mesma linha de novo: agora ela inicia a configuração de um jeito que essa política permite, e diz claramente se uma etapa falhar. |
| A instalação parece travada por minutos | A primeira instalação baixa as partes em que o app roda | Deixe. Ela precisa da internet e geralmente leva alguns minutos. |
| O app não inicia | Os arquivos ou pacotes dele estão danificados | Rode o instalador de novo; ele repara o app e mantém seus dados e configurações. Depois olhe `Logs\tthostkit.log`. |
| O ícone da Desktop não faz nada, ou há dois | Sua Desktop é compartilhada entre PCs pelo OneDrive e o ícone foi criado em outro PC | Use o ícone chamado **TT HostKit (this PC's name)**, ou a entrada do menu Iniciar. Desde a versão 2.0.6 o instalador dá a cada PC o seu próprio ícone. |
| O app abre mas não mostra contas nem dados | Ele está lendo outra pasta de dados | Settings → Storage → **Data folder**: vazio significa o padrão. Aponte de volta para a pasta que contém os seus dados e reinicie. |
| Uma página que eu usava sumiu do menu | Ela foi escondida com **Show these areas** | Settings → Essentials → **Show these areas**: ligue de novo. Nada foi apagado. |
| Logs não está no menu | Foi para dentro de About | About → **Open logs**, ou Ctrl+Shift+G. |
| Ctrl+número abre uma página diferente de antes | Os números seguem o menu, que ganhou Recordings | Ctrl+1 a Ctrl+9 são Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings; Ctrl+0 é About. |
| A janela fecha mas o app continua em execução | É a configuração **Close button hides to tray** | Clique com o botão direito no ícone da bandeja → **Quit**, ou desligue a configuração em Settings → General. |

## Idioma

| O que você vê | Por quê | O que fazer |
|---|---|---|
| O app está em um idioma que não consigo ler | Um idioma foi escolhido por engano, ou o app adotou o idioma do PC | Clique com o botão direito no ícone da bandeja → a entrada com o globo que termina em "· Language" → **English**, a primeira da lista. Ou abra Settings → General: o botão marcado **English** ao lado da primeira configuração é sempre escrito em inglês. O app muda na hora. |
| As letras aparecem como caixas vazias | O PC não tem fonte para essa escrita. O Windows 11 tem uma para cada idioma do app; um Windows mais antigo pode não ter | Volte ao inglês como na linha acima. Adicionar o idioma em Windows Settings → Time & language pode instalar as fontes dele; depois escolha-o de novo. [Relate](#report-a-problem) com o idioma e a sua versão do Windows. |
| Parte do texto continua em inglês | Chat, nomes e nomes de presentes aparecem como o TikTok os envia; alguns botões do sistema (Yes, No, Cancel) e as palavras-chave digitadas ficam em inglês; a ajuda e o site só existem em inglês | Esperado. Uma frase inteira do app em inglês é uma tradução que falta: [relate](#report-a-problem). Veja [Why is some text still in English?](faq.md#why-is-some-text-still-in-english) |
| Uma tradução está errada ou soa estranha | As traduções foram feitas por máquina e ainda não foram lidas por falantes nativos | [Relate](#report-a-problem), ou corrija você mesmo: veja [A translation is wrong. How do I fix it?](faq.md#a-translation-is-wrong-how-do-i-fix-it) |
| Uma janela ficou no idioma antigo depois que eu mudei | Uma janela aberta por conta própria (um replay, o co-pilot, o visualizador de live) mantém o texto dela | Feche essa janela e abra de novo. |
| Um alerta antigo em Activity está em outro idioma | Os alertas são guardados no idioma em que foram feitos | Esperado. Os novos alertas usam o novo idioma. |
| O app do celular está em um idioma diferente do PC | Um idioma foi escolhido nesse celular | No celular: More → Language → **Same as the PC**. |
| Uma configuração ignora a palavra que digitei | Onde uma configuração lista palavras-chave para digitar, ela entende só as palavras em inglês mostradas | Digite a palavra em inglês mostrada na ajuda de uma linha da configuração. |

## Conectar ao TikTok

| O que você vê | Por quê | O que fazer |
|---|---|---|
| A barra lateral diz **Offline - TikTok unreachable** | A VPN está desligada, ou o TikTok está bloqueado na sua rede | Conecte a VPN, ou defina um proxy em Settings → Network. As verificações voltam sozinhas. |
| Uma conta mostra **Issue** | Nome de usuário errado, a conta foi apagada ou banida, ou um bloqueio temporário | Abra a conta para ler o último problema e pressione **Check now**. Se o nome de usuário mudou, adicione a conta de novo com o novo nome. |
| Todas as contas falham nas verificações de perfil ou de posts | O TikTok mudou o site dele | About → **Update download tools** e depois reinicie. Se continuar, [relate](#report-a-problem). |
| A barra lateral ou uma conta diz **TikTok is limiting checks** | O TikTok está respondendo sem dados por enquanto, geralmente depois de muitas requisições da sua conexão | Nada a fazer: essas verificações descansam 15 minutos, depois mais tempo, e voltam sozinhas. Um descanso é lembrado se você reinicia o app, então reiniciar não o encurta. Lives, chat e gravação geralmente continuam funcionando. Se continuar acontecendo, aumente os intervalos em Settings → Monitoring. |
| Muitas requisições, ou páginas de verificação de robô | Os intervalos são curtos demais para o número de contas | Aumente os intervalos em Settings → Monitoring. |
| **Add account** diz "Not a username" | Só @usernames e links tiktok.com/@name são aceitos | Cole o nome de usuário (letras, dígitos, _ e ., de 2 a 24 caracteres) ou o link do perfil. Um link para um vídeo ou um link de compartilhamento não serve. |
| Uma conta diz que **is private now** | O dono a tornou privada | Nada pode ser lido enquanto ela é privada. O app continua verificando em silêncio e segue em frente se ela voltar a ser pública. |

## Alertas no PC

| O que você vê | Por quê | O que fazer |
|---|---|---|
| Nenhum pop-up | O Não Perturbe ou o Foco do Windows está ligado, ou os pop-ups estão desligados para este app | Windows Settings → System → Notifications → **TT HostKit**: On. No app, confira Settings → Notifications e se **Quiet** na parte de baixo da barra lateral não está ligado. |
| Nenhum pop-up para uma conta | Os alertas estão desligados para essa conta | Abra a conta → as configurações dela → **Alerts on**. |
| Os pop-ups chegam mas sem som | **Toast sound** está desligado, ou o som está definido como nenhum | Settings → Notifications → **Toast sound** e **Which sound**. |
| Meu próprio arquivo de som não toca | O arquivo foi movido ou não é um .wav | Escolha-o de novo em Settings → Notifications → **My own sound file**. Um arquivo ausente volta para o som do Windows. |
| Nada chega à noite | Quiet hours | Settings → Notifications → **Quiet**. |
| Os alertas de voz não dizem nada | O co-pilot está fechado, os alertas de voz estão desligados ou silenciados, ou o PC não tem voz instalada | Os alertas de voz funcionam só enquanto o co-pilot está aberto para aquela live. Clique no botão de alto-falante do co-pilot. Sem voz instalada, escolha sons, ou adicione uma voz nas configurações de fala do Windows. |
| Nada chega no Discord ou no Telegram | O canal está desligado, o link ou o token está errado, ou aquele alerta não está marcado | Settings → Notifications → **Alerts for a team** → **Send a test message**. Depois marque o alerta na coluna do Discord ou do Telegram da tabela Events, em Advanced. Do not disturb, quiet hours e o "Alerts on" de uma conta também retêm esses alertas. |

## Alertas no celular

O guia completo, com a configuração, é [TT HostKit no seu celular](phone.md#part-1-phone-alerts).

| O que você vê | Por quê | O que fazer |
|---|---|---|
| O teste nunca chega | O celular não está inscrito neste canal | Settings → Notifications: escaneie o código de novo no app ntfy, ligue **ntfy push to phone**, pressione **Send test to phone**. |
| O teste chega, os alertas reais não | A chave do celular daquele evento está desligada | Settings → Notifications: ligue a coluna do celular para os eventos que você quer. |
| Os alertas chegam atrasados no Android | O celular coloca o ntfy para dormir para economizar bateria | Android Settings → Apps → ntfy → Battery → **Unrestricted**. |
| Os alertas pararam depois de **New topic** | O celular ainda escuta o canal antigo | Escaneie o novo código. |

## O app do celular

O guia completo, com o pareamento, é [TT HostKit no seu celular](phone.md#part-2-the-phone-app).

| O que você vê | Por quê | O que fazer |
|---|---|---|
| A página nunca carrega no celular | Redes diferentes, o firewall ou uma VPN | Mesmo Wi-Fi do PC (não dados móveis, não uma rede de convidados). Permita **Python** em redes **Private** no Firewall do Windows. Se o PC usa uma VPN, ligue o "allow local network access" dela. |
| **Pair this phone** aparece | Este celular não tem chave, ou a chave foi mudada | Escaneie o código em Settings → Phone app. |
| Funcionava ontem, hoje não | O PC está em repouso, o app está fechado ou o endereço do PC mudou | Acorde o PC, abra o app, escaneie o código de novo. |
| Settings diz que **could not start on this port** | Outro programa usa a porta | Settings → Phone app → **Port**: tente 8788. |
| Um ajudante vê **View only** e nenhum botão | Ele foi adicionado com acesso só para ver | Settings → Phone app → People who can connect → **Full access** ao lado do nome dele. |
| As notas sobre espectadores não aparecem no celular | Elas ficam no PC até você compartilhá-las | Settings → Phone app → Advanced → **Show notes about viewers in the phone app**. Todos os pareados poderão então lê-las. |
| **Send to phone** diz "Not ready to send" | O app do celular está desligado ou não está em execução | Settings → Phone app: ligue-o e pareie o celular uma vez. |
| Uma gravação não toca no celular | Não é um MP4, ou o celular não consegue decodificá-la | Settings → Live → **Recording format** → MP4 para as próximas gravações. Toque esta no PC. |

## Gravação

| O que você vê | Por quê | O que fazer |
|---|---|---|
| A gravação não inicia | Falta o ffmpeg | Rode `winget install Gyan.FFmpeg` no PowerShell, ou defina o caminho dele em Settings → Live. No Mac: `brew install ffmpeg`. |
| A gravação não inicia na cópia da Microsoft Store | A cópia da Store nunca instala o ffmpeg por conta própria | Rode `winget install Gyan.FFmpeg` uma vez no PowerShell e inicie o app de novo. |
| As lives não são gravadas sozinhas | Auto-record está desligado | Settings → Live → **Auto-record lives**, ou ligue-o para uma conta nas configurações dessa conta. Recordings → **Status and missed lives** diz quais contas são gravadas e por que as outras não são. |
| Não sei se uma live foi gravada | O app mantém uma lista | Recordings → **Status and missed lives** lista toda live que não foi gravada ou foi só em parte, com o motivo, e os horários em que o app não pôde olhar. |
| "May have been missed" aparece na lista, mas ninguém estava ao vivo | O app só sabe que não pôde olhar por vinte minutos ou mais | Nada a fazer. Ele diz quando o app não estava acompanhando, não que uma live aconteceu. |
| Uma gravação para depois de algumas horas | O tamanho máximo de gravação foi atingido | Settings → Live → **Maximum recording length**. Pode ser definido por conta. |
| As gravações antigas somem | **Recordings to keep per account** está definido, ou uma regra de limpeza as remove | Settings → Live: 0 mantém todas. About → Manage data mostra as regras de limpeza. Marque uma gravação como **Keep for ever** na página Recordings e nada a remove. |
| **Clip with captions…** não está lá, ou diz que o ffmpeg não consegue | A live não tem gravação, ou este ffmpeg não tem o filtro de legendas | Os clipes precisam de uma gravação daquele trecho. Instale o ffmpeg completo: `winget install Gyan.FFmpeg`. |
| As gravações são muito grandes | Elas são mantidas exatamente como o TikTok as enviou | Settings → Live → **Make recordings smaller**. O app encolhe cada uma depois da live. |
| Uma live não foi gravada e Logs mostra um erro de uma versão antiga | A cópia instalada está desatualizada | About → atualize, ou rode o instalador mais novo. |

## Assistir e replay

| O que você vê | Por quê | O que fazer |
|---|---|---|
| O visualizador mostra **Can't play this stream** | O endereço da transmissão expirou, ou a live terminou | Feche o visualizador e abra de novo. |
| O replay tem chat mas não tem vídeo | Aquela live, ou aquela parte dela, não foi gravada | Ligue a gravação automática para guardar o vídeo no futuro. Chat, presentes e números são salvos para toda live em que o app entra (Settings → Live → **Auto-connect to live chat**). |
| Um convidado aparece como **Guest #123456** | O TikTok informa os convidados só por números | O nome é preenchido quando ele conversa no chat, curte ou aparece no ranking, e daí em diante em toda live. |
| A barra da batalha mostra **Host 1234**, não um nome | O app entrou no meio da batalha; o TikTok dá os nomes dos apresentadores quando uma batalha começa | Os nomes aparecem quando a próxima batalha começa e são lembrados para aquela live. |
| Nenhum placar de batalha ou de jogo no replay de uma live antiga | Os placares não eram salvos antes das versões 1.4.0 (batalhas) e 1.5.0 (pontos de vários convidados) | As lives salvas desde então os têm. |
| A janela pisca na primeira vez que Browse abre | Uma versão antiga | Atualize: isso foi corrigido na 2.0.3. |

## Pessoas, listas e números

| O que você vê | Por quê | O que fazer |
|---|---|---|
| A lista de seguidores é menor que a contagem do perfil | O TikTok entrega só parte de uma lista grande, cerca de 10.000 pessoas | Esperado. O app guarda todos que recebeu e não marca ninguém como saído, a menos que quase a lista inteira tenha voltado. |
| Uma lista para em 100 linhas | As listas longas carregam 100 por vez | Pressione **Show more** sob a lista. |
| Os valores em dinheiro parecem errados | O valor de um diamante é uma estimativa que você pode definir | Settings → Insights & clips → **Value of one diamond** e **Currency symbol**. Cada conta pode ter o seu. |
| Uma tela de análise diz que não há nada para mostrar | Não há lives no período escolhido | Escolha um período maior no alto de Analytics. |
| Faltam botões ou abas de Analytics | A janela é estreita | Eles estão em **More**, **More views** ou **More lenses** no fim de cada linha. |
| Um arquivo do TikTok Studio importa os números errados | O app adivinhou uma coluna errada; os nomes das colunas do TikTok variam | **Remove imported numbers…**, importe de novo e defina cada coluna você mesmo na prévia. |
| Um painel está espremido até virar uma fresta | Um divisor antigo salvo | Arraste o espaço entre os painéis. Desde a 2.2.0 um painel espremido não é mais lembrado. |

## Armazenamento

| O que você vê | Por quê | O que fazer |
|---|---|---|
| O disco está enchendo | As gravações se acumulam | About → **Manage data**: remova gravações mais antigas que um número de dias, ou limite o tamanho total delas. Veja também **Make recordings smaller** e **Recordings to keep per account**. |
| Removi uma conta mas os arquivos dela continuam | A caixa **Also remove its library** ficou desmarcada quando ela foi removida | Os arquivos estão na pasta de dados em Recordings, Downloads e ChatLogs, em uma pasta com o nome da conta. Apague essas pastas, ou adicione a conta de novo e remova-a com a caixa marcada. |
| Uma mensagem diz que o **database was restored from a backup** | O arquivo que guarda as listas (contas, lives, atividade) foi danificado, por exemplo por uma queda de energia ou um disco cheio | Nada a fazer. A cópia diária mais nova foi colocada no lugar e o arquivo danificado foi guardado ao lado. Gravações e arquivos de chat são separados e não são afetados; o que foi listado depois da cópia daquele dia falta nas listas. |
| Quero uma cópia mais antiga do banco de dados | O app guarda uma por dia durante uma semana | Feche o app. Na pasta de dados, `Backups` contém um arquivo para cada dia, com a data no nome (`tthostkit-<date>.sqlite3`; uma cópia feita antes da versão 2.2 começa com um nome mais antigo e funciona igual). Copie a que você quer sobre `tthostkit.sqlite3` na pasta de dados e inicie o app. |
| `Backups` contém um par de arquivos terminados em `-wal` e `-shm` que eu não fiz | Outra cópia do app, iniciada enquanto via uma pasta de dados vazia, deixou os arquivos auxiliares dela ao lado do seu banco de dados | Nada a fazer. Desde a versão 2.2.1 o app move esses arquivos auxiliares para `Backups` e abre o seu banco de dados sem eles, porque abrir os dois juntos poderia esvaziá-lo. Nada é apagado, e os arquivos auxiliares do seu próprio banco de dados são deixados em paz. |
| O banco de dados se chama `tthostkit.sqlite3` e o log `tthostkit.log`, não os nomes antigos | A versão 2.2 os renomeou | O app renomeia os arquivos antigos na primeira inicialização depois da atualização. Se um arquivo estiver em uso nesse momento, ele tenta de novo na próxima inicialização; nada se perde nesse meio tempo. |
| Quero tudo em outro disco | A pasta de dados pode ser movida | Feche o app, mova a pasta e depois defina Settings → Storage → **Data folder** para o novo lugar. |
| Quero tudo em outro PC | Existe uma ferramenta para isso | Settings → Storage → **Move to another PC**. Ela copia uma vez e substitui as listas no outro PC; não mescla. |
| Depois de importar um arquivo de outro PC, as listas antigas sumiram | Importar substitui contas, lives, posts, atividade e pessoas | O banco de dados de antes está em `Backups` na pasta de dados, com "replaced" no nome. Feche o app e copie-o sobre `tthostkit.sqlite3` para voltar. Gravações e arquivos de chat não foram tocados. |

## Atualizar

| O que você vê | Por quê | O que fazer |
|---|---|---|
| O botão de atualização falha | O download foi interrompido ou não bateu com o checksum, ou um pacote não pôde ser instalado | Nada se perde: uma atualização que falha coloca a versão antiga de volta. Tente de novo, ou rode o instalador mais novo. |
| "This release is not signed with the project's key; nothing was installed" | O app confere a assinatura de cada atualização e esta não tem nenhuma, ou tem uma errada | Nada foi instalado e nada se perde. Tente de novo mais tarde. Se continuar, não instale essa versão à mão: [relate](#report-a-problem). |
| O app voltou à versão antiga depois de atualizar | A nova versão não conseguiu iniciar neste PC, então o app desfez a atualização | Ele não instalará essa versão de novo sozinho por uma semana. Veja o motivo em Logs e [relate](#report-a-problem); **Install and restart** na página About tenta de novo quando você escolher. |
| O app ainda mostra a versão antiga | Ele não reiniciou | Clique com o botão direito no ícone da bandeja → **Quit** e abra o app de novo. |

## No Mac

A versão para Mac é uma beta que ainda não foi testada em um Mac de verdade. Veja [Can I use it on a Mac?](faq.md#can-i-use-it-on-a-mac)

| O que você vê | Por quê | O que fazer |
|---|---|---|
| "No Mac download for this chip yet" | Essa versão não tem arquivos para Mac | Use a versão mais nova; os arquivos para Mac estão incluídos desde a 2.0.6. |
| O app não abre em um Mac com Apple silicon | A build é para Intel e precisa do Rosetta | No Terminal: `softwareupdate --install-rosetta` |
| A gravação não inicia | O ffmpeg não está instalado | No Terminal: `brew install ffmpeg` (o Homebrew está em brew.sh). |
| Gravar o app falha, ou a imagem fica preta | O Mac não foi autorizado a gravar a tela | System Settings → Privacy & Security → Screen Recording → permita o TT HostKit e inicie de novo. |
| Um .dmg baixado é bloqueado | Ele não é assinado | Instale com a linha do Terminal. |
| O app fechou sozinho ao sair do modo de apresentação | Corrigido na 2.2.3 | Atualize para a versão mais nova. Isso só foi visto em verificações automáticas no Mac. |

## Redefinir as configurações

Feche o app, renomeie `%APPDATA%\TTHostKit\settings.json` (no Mac: `~/Library/Application Support/TTHostKit/settings.json`) e inicie o app de novo. Suas contas, gravações e histórico não estão nesse arquivo e não são tocados.

## Relatar um problema

[Abra um issue](https://github.com/tthostkit/tthostkit/issues/new/choose) e inclua:

1. a versão do app, em **About**;
2. Windows ou Mac, e a versão;
3. o que você fez, o que esperava e o que aconteceu em vez disso;
4. as últimas 50 linhas de `Logs\tthostkit.log`. Remova os nomes de usuário que você não quer tornar públicos.
