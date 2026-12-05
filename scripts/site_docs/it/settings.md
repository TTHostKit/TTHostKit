# Riferimento delle impostazioni

Ogni impostazione si trova nella pagina **Settings** e si salva appena la cambi. Questa pagina è generata da `tthostkit/settings_schema.py`.

Le impostazioni **per singolo account** si possono modificare per un solo account in **Accounts → Overrides**. **Riavvio** significa che la modifica vale dopo il riavvio dell'app.

## General

| Setting | Default | Note |
|---|---|---|
| Language | auto | La lingua dell'app. Il pulsante English accanto la riporta sempre all'inglese. |
| Theme | Dark | Colori scuri o chiari. 'Follow Windows' segue l'impostazione di Windows. |
| Sidebar | Pinned open | Pinned tiene il menu aperto. Auto-hide lo riduce a icone e lo apre quando ci passi sopra. |
| Sidebar side | Follow the language | Mette il menu a sinistra o a destra. 'Follow the language' lo mette a destra per arabo e urdu, a sinistra per le altre lingue. |
| Back and Forward bar | On | Mostra da dove vieni, con Indietro e Avanti in alto a destra. Funzionano anche Alt+Sinistra, Alt+Destra e i tasti laterali del mouse. |
| Start with Windows | On | Apre TT HostKit automaticamente quando accedi a Windows, così non perdi mai una diretta. |
| Start minimised to tray | On | Quando parte con Windows, resta in attesa nella barra di sistema senza aprire una finestra. |
| Close button hides to tray | Off | On: la X nasconde la finestra nell'icona della barra di sistema e continua a osservare. Off: la X chiude del tutto l'app. |
| Ask before quitting | Off | Chiede 'Sei sicuro?' prima di uscire, così non smetti di osservare per sbaglio. |
| Log level | Info | Quanto dettaglio finisce nella pagina Logs. Lascia Info, a meno che tu debba segnalare un problema. |
| Browse | On | Mostra Browse nel menu. Disattivalo se non guardi mai TikTok dentro l'app; non viene cancellato nulla. |
| Analytics | On | Mostra Analytics nel menu. Disattivalo se registri soltanto le dirette; non viene cancellato nulla. |
| Search | On | Mostra Search nel menu. Disattivalo se non cerchi mai nelle chat e tra le persone; non viene cancellato nulla. |
| Activity | On | Mostra Activity nel menu. Disattivalo se non leggi l'elenco degli eventi; vengono comunque conservati. |
| Recordings | On | Mostra Recordings nel menu. Disattivalo se non registri le dirette; i file già salvati restano. |
| Live co-pilot | On | Mostra i pulsanti Co-pilot in Analytics e nel visualizzatore della diretta. Disattivalo se non vai mai in diretta tu stesso; non viene cancellato nulla. |

## Monitoring

| Setting | Default | Note |
|---|---|---|
| Profile check interval | 900 s | Ogni quanto controllare il profilo di ogni persona per nuovi follower e cambi di nome, bio e foto. _(per singolo account)_ |
| Posts check interval | 1200 s | Ogni quanto cercare nuovi video e post con foto. _(per singolo account)_ |
| Stories check interval | 1800 s | Ogni quanto cercare nuove storie. Le storie spariscono dopo 24 ore, quindi ogni 30 minuti basta. _(per singolo account)_ |
| Follower / following list interval | 86400 s | Ogni quanto rileggere gli elenchi di follower e di seguiti. Sono grandi, quindi una volta al giorno è ragionevole. _(per singolo account)_ |
| Live check interval | 60 s | Ogni quanto controllare se qualcuno è andato in diretta. Più breve significa avvisi più rapidi ma più traffico. _(per singolo account)_ |
| Check more often near usual live times | On | Intorno all'ora in cui un account di solito va in diretta, i controlli sono due volte più frequenti (mai sotto i 30 secondi). _(per singolo account)_ |
| Jitter | 20 % | Aggiunge un po' di casualità a ogni orario di controllo, così l'app si comporta meno da robot. |
| Stagger between accounts | 8 s | Distanzia i primi controlli quando l'app parte, invece di controllare tutti insieme. |
| Concurrent requests | 3 | Quanti controlli possono girare nello stesso momento. Meno è più leggero per la tua connessione. |
| Request timeout | 30 s | Quanto aspettare la risposta di TikTok prima di rinunciare a quel controllo. |
| Backoff base | 60 s | Dopo un controllo fallito, aspetta questo tempo prima di riprovare. L'attesa raddoppia a ogni nuovo errore. |
| Backoff ceiling | 600 s | L'attesa massima tra un tentativo e l'altro quando qualcosa continua a fallire. |
| Alert after consecutive failures | 5 | Ti avvisa quando un account ha fallito questo numero di controlli di fila. |
| Follower milestone step | 1000 | Avvisa quando i follower superano un numero tondo, per esempio ogni 1.000. Imposta 0 per disattivare. _(per singolo account)_ |
| Minimum gap between history points | 600 s | Ogni quanto si salva un punto nel grafico dei follower quando nulla è cambiato. Le variazioni si salvano sempre. |

## Live

| Setting | Default | Note |
|---|---|---|
| Auto-connect to live chat | On | Quando qualcuno va in diretta, entra in silenzio nella chat (senza accesso) per registrare commenti, regali e ospiti. _(per singolo account)_ |
| Auto-open live viewer | Off | Apre automaticamente la finestra del visualizzatore nel momento in cui qualcuno va in diretta. _(per singolo account)_ |
| Auto-record lives | Off | Registra automaticamente ogni diretta in un file video sul tuo PC. _(per singolo account)_ |
| Viewer starts muted | On | Il visualizzatore si apre senza audio. Clicca l'altoparlante per riattivarlo. |
| Viewer volume | 60 % | Volume iniziale del visualizzatore. |
| Stream quality | Best available | Qualità video per guardare e registrare. Più bassa usa meno internet e meno spazio su disco. |
| Save chat logs | On | Conserva una copia di chat, regali e ospiti di ogni diretta, così puoi leggerla dopo. _(per singolo account)_ |
| Log viewer joins | Off | Registra anche tutti quelli che entrano nella diretta. Utile per notare le persone, ma rende i registri molto più grandi. |
| Chat lines kept in viewer | 2000 | Quanti messaggi di chat il visualizzatore tiene a schermo. Quelli più vecchi scorrono via. |
| Reconnect attempts | 5 | Se la connessione alla diretta cade mentre l'host è ancora in onda, prova a riconnettersi questo numero di volte. |
| End-of-live grace | 90 s | Dopo la caduta della connessione, aspetta questo tempo prima di decidere che la diretta è davvero finita. |
| Chat keywords to alert on | auto | Parole o nomi da cercare nelle chat delle dirette, separati da virgole. Ricevi un avviso quando ne viene detta una. _(per singolo account)_ |
| Keyword alert cooldown | 120 s | Dopo un avviso per parola chiave, non avvisa più per la stessa parola nella stessa diretta per questo tempo. |
| ffmpeg | auto | Lo strumento gratuito che registra le dirette. Lascia vuoto e l'app lo trova da sola. |
| Recordings to keep per account | 0 recordings | Si conservano solo le registrazioni più recenti di ogni account; le più vecchie vanno nel Cestino. 0 le conserva tutte. _(per singolo account)_ |
| Make recordings smaller | Off: keep as recorded | Quando una diretta finisce, codifica di nuovo la registrazione perché occupi meno spazio. Usa il processore del PC per un po'. _(per singolo account)_ |
| Custom: quality number | 29 | Per Custom. 18 è quasi come registrato, 40 è molto piccolo e sfocato. Da 26 a 32 va bene per la maggior parte delle dirette. _(per singolo account)_ |
| Custom: picture size | Keep the size | Per Custom. Rimpicciolisce l'immagine stessa, cosa che fa risparmiare più spazio. _(per singolo account)_ |
| Encode with | H.265: smallest | H.265 dà il file più piccolo. H.264 è più grande ma si riproduce ovunque, anche su telefoni e editor vecchi. |
| Recording format | MP4 (remux after) | Tipo di file delle registrazioni. MP4 si riproduce ovunque. TS è il file grezzo ed è il più sicuro se il PC si blocca. |
| Maximum recording length | 6.0 h | Ferma una registrazione dopo questo tempo, così una diretta dimenticata non riempie il disco. _(per singolo account)_ |
| Stop recording below free space | 5.0 GB | Ferma la registrazione se il disco si avvicina a questo livello di pieno. |
| Warn when free space is below | 10.0 GB | Lo stato della registrazione avvisa quando l'unità delle registrazioni ha meno spazio libero di così, prima che la registrazione debba fermarsi. |

## Guests & audience

| Setting | Default | Note |
|---|---|---|
| Detect guests in watched rooms | On | Mostra chi si unisce all'host sullo schermo nelle dirette con più ospiti. _(per singolo account)_ |
| Alert on every guest | Off | Avvisa per ogni ospite. Off: avvisa solo quando qualcuno che osservi si unisce come ospite. |
| Resolve guest names | On | Assegna un nome agli ospiti confrontandoli con le persone viste in chat o nelle dirette precedenti. |
| Audience spotting | On | Osserva le chat delle dirette in cerca delle persone che ti interessano e ti avvisa quando compaiono. |
| Spot watched accounts in audiences | On | Riconosce anche gli account del tuo elenco Accounts quando compaiono nella diretta di un altro. |
| Extra people to spot | auto | Altri @username da cercare nelle dirette, separati da virgole. Non serve osservarli. |
| Spot alert cooldown per person/room | 1800 s | Dopo aver notato qualcuno, aspetta questo tempo prima di avvisare di nuovo su di lui nella stessa diretta. |

## Followers & following

| Setting | Default | Note |
|---|---|---|
| Cache follower and following lists | On | Conserva una copia di chi segue ogni account e di chi segue lui, così puoi cercare e vedere i cambiamenti. _(per singolo account)_ |
| Cache followers | On | Include l'elenco delle persone che lo seguono. _(per singolo account)_ |
| Cache following | On | Include l'elenco delle persone che lui segue. _(per singolo account)_ |
| Most people kept per list | 20000 | Smette di leggere un elenco dopo questo numero di persone. Gli elenchi enormi richiedono molto tempo e molte richieste. _(per singolo account)_ |
| Pause between pages | 1.5 s | Breve pausa tra una pagina e l'altra di un elenco, per non sovraccaricare TikTok. |

## Insights & clips

| Setting | Default | Note |
|---|---|---|
| Value of one diamond | 0.005 | Più o meno quanto vale un diamante regalato, usato per la stima dei guadagni. I pagamenti reali variano. _(per singolo account)_ |
| Currency symbol | $ | Il simbolo di valuta mostrato accanto alle stime dei guadagni. _(per singolo account)_ |
| Clip lead-in | 15 s | Quanto video tenere prima di un momento saliente quando crei una clip. |
| Clip lead-out | 20 s | Quanto video tenere dopo un momento saliente quando crei una clip. |
| Clip export | Instant, lossless | Instant è veloce e mantiene la qualità piena ma può partire un secondo prima. Frame-accurate è esatto ma più lento. |
| Chat subtitle display time | 4.0 s | Quanto resta a schermo ogni messaggio di chat nei sottotitoli di chat esportati. |
| Gone quiet after | 3 lives | Un sostenitore importante è segnalato come 'gone quiet' dopo aver saltato questo numero di tue dirette di fila. |
| Follower attribution window | 172800 s | Un follower nuovo o perso viene attribuito all'ultima diretta o all'ultimo post entro questo tempo prima. |
| Highlight reel length | 60 s | Più o meno quanto deve durare il montaggio automatico dei momenti salienti. |
| Captions on reel moments | On | Mostra una breve didascalia su ogni momento del montaggio, per esempio 'Gift burst'. |
| Vertical reel (9:16) | On | Rende il montaggio verticale (9:16) per TikTok, Reels e Shorts. Off mantiene la forma della registrazione. |

## Goals & reports

| Setting | Default | Note |
|---|---|---|
| Monthly diamond goal | 0 | Analytics mostra il tuo ritmo rispetto a questo obiettivo. 0 = nessun obiettivo. Ogni account può avere il suo. _(per singolo account)_ |
| Monthly follower goal | 0 | Nuovi follower da ottenere in un mese. 0 = nessun obiettivo. Ogni account può avere il suo. _(per singolo account)_ |
| Make a monthly report | On | All'inizio di ogni mese, per ogni host che è andato in diretta, si salva un report di una pagina sul mese precedente. |
| Tell me about unusual lives | On | Dopo una diretta: un record, un top gifter che torna dopo una pausa o una diretta molto sotto la tua media. |
| Raise the live goal when it is reached | Off | L'obiettivo del co-pilot sale del passo indicato sotto ogni volta che lo raggiungi. _(per singolo account)_ |
| Raise it by | 25 % | Di quanto è più alto il prossimo obiettivo. _(per singolo account)_ |
| Never raise it past | 0 | 0 = nessun limite. _(per singolo account)_ |
| Show take-home money | Off | Aggiunge ciò che ti resta dopo la quota della piattaforma e la commissione della tua agenzia, accanto al valore stimato. _(per singolo account)_ |
| Platform's share | 0.0 % | La parte del valore di un diamante che trattiene la piattaforma. 0 se il valore del diamante è già ciò che ricevi. _(per singolo account)_ |
| Agency's fee | 0.0 % | Si preleva da ciò che resta dopo la quota della piattaforma. _(per singolo account)_ |
| Show the forecast | On | Una stima dei diamanti per le ore che pianifichi, in Analytics → Overview. |
| Hours I plan to go live | 10.0 h | La previsione riguarda questo numero di ore. _(per singolo account)_ |
| Base it on my last | 12 lives | Quante dirette recenti usa la stima. |
| Ideal length: lives needed | 2 lives | Un tratto di diretta viene valutato solo quando almeno questo numero di dirette è durato così a lungo. |
| Ideal length: tailing off means | 40 % | Il ritmo è calato quando resta sotto questa quota del tuo tratto migliore. |
| Hosts side by side: measures | auto | Lascia vuoto per tutte. Scegli tra: lives, hours, diamonds, value, rate, gifters, peak, viewers, comments, follows. |
| Rival to compare with | auto | L'@username di un altro host che questa app osserva. Vuoto = l'host osservato con cui condividi più spettatori. _(per singolo account)_ |
| Posts: a live counts as following if within | 24 h | Ore tra un post e l'inizio della diretta successiva. |
| Posts: compare with my last | 10 lives | Il tuo livello abituale è il ritmo mediano di questo numero di dirette precedenti. |
| Posts: a gap needs at least | 2 posts | Un intervallo tra pubblicazione e diretta è definito migliore solo con almeno questo numero di post. |
| Posts: your usual needs at least | 5 posts | Un post è definito sopra o sotto il tuo livello abituale solo quando almeno questo numero di altri post ha una misura alla stessa età. |
| Posts: a best day or hour needs at least | 3 posts | Un giorno o un'ora è definito il momento migliore per pubblicare solo quando ha almeno questo numero di post. |
| Posts: taking off means | 3.0 times usual | Un post recente sta decollando quando le sue visualizzazioni raggiungono questo multiplo del livello abituale dell'account alla stessa età. Più basso avvisa più spesso. _(per singolo account)_ |
| Best times: diamonds per viewer hour | On | Aggiunge questa misura alla mappa di calore Best times. |
| Message for a supporter gone quiet | Hi {name}, we have missed you in {host}'s lives. Hope to see you again soon! | Copiato negli appunti perché tu lo invii da solo. Puoi usare {name}, {username}, {host} e {days}. _(per singolo account)_ |

## Live helpers

| Setting | Default | Note |
|---|---|---|
| Warn when the room is emptying | On | Il co-pilot avvisa quando spettatori o chat calano in fretta. |
| Warn at a fall of | 30 % | Quanto deve essere grande il calo di spettatori o chat per contare come un calo. |
| Measured over | 120 s | L'intervallo di tempo su cui si misura il calo. |
| Then stay quiet for | 300 s | Così un solo calo non avvisa più e più volte. |
| Watch | Viewers and chat | Se osservare il numero di spettatori, il ritmo della chat o entrambi. |
| Tell me when a top supporter arrives | On | Mostrato sul co-pilot quando qualcuno dei segmenti qui sotto entra nella tua diretta. |
| Which supporters | Whale, Regular | Segmenti di Analytics → Gifters: Whale, Regular, New, Lapsed, One-time, Occasional. |
| Sound | No sound | Un suono quando arriva un sostenitore importante, riprodotto su questo PC. |
| Show the battle gap | On | Sotto la barra della battle: il divario, quanto velocemente segna ciascun lato e cosa serve per pareggiare. |
| Highlight the last | 30 s | Gli ultimi secondi di una battle sono evidenziati. |
| Scoring rate measured over | 30 s | I ritmi di punteggio sotto la barra della battle sono mediati su questo tempo. |
| Hide repeated messages | On | Un messaggio ripetuto troppo spesso viene escluso dagli elenchi del co-pilot. |
| Repeated at least | 3 times | Quante volte lo stesso messaggio deve comparire prima di essere nascosto. |
| Within | 60 s | Le ripetizioni devono avvenire entro questo tempo. |
| My warn words | auto | Il tuo elenco. Il co-pilot segnala un commento che ne contiene una. Non dice nulla sulle regole di TikTok. |
| Moderator view | Off | Il co-pilot senza cifre di denaro, per chi aiuta nella stanza. |
| Panels to show | alerts, questions, returning, first, goal | Uno qualsiasi tra: alerts, questions, returning, first, goal. |
| Digest after every live | On | Momenti migliori, cali più grandi, nuovi top gifter e qualche suggerimento, salvati quando una diretta finisce. |
| Top moments to list | 5 | Quanti dei momenti migliori della diretta elenca il riepilogo. |
| Drop-offs to list | 3 | Quanti dei cali di spettatori più grandi elenca il riepilogo. |
| A drop-off is a fall of | 20 % | Spettatori che calano di questa quota da un minuto al successivo. |
| Top gifters to check for new faces | 5 | Il riepilogo nomina chiunque sia nuovo tra questo numero di top gifter. |
| Overlays for OBS | Off | Serve cinque pagine come sorgente browser solo su questo PC: barra obiettivo, classifica dei gifter, regali recenti, risultati del sondaggio e vincitore del giveaway. _(riavvio)_ |
| Port | 8765 | Le pagine sono su http://127.0.0.1:<port>/ su questo PC. _(riavvio)_ |
| Leaderboard rows | 5 | Quanti gifter mostra l'overlay della classifica. |
| Recent gifts shown | 6 | Quanti degli ultimi regali mostra l'overlay dei regali recenti. |
| Gift-tier triggers | Off | Scrive una riga in Triggers/events.jsonl e nel server degli overlay quando un regalo raggiunge un livello, per altri strumenti. |
| Tiers (diamonds) | 100, 1000, 5000 | Un regalo fa scattare il livello più alto che raggiunge. |
| Remind me before a planned live | 15 min | Un avviso con questo anticipo prima di una fascia del tuo piano settimanale (co-pilot → Before you go live). 0 = nessun promemoria. |
| Speak alerts during a live | Off | Mentre il co-pilot è aperto per una diretta, il PC dice a voce gli eventi scelti qui sotto. Nulla viene inviato alla diretta stessa. |
| Mute voice alerts for now | Off | Silenzia voce e suoni senza cambiare le tue scelte. Il pulsante dell'altoparlante sul co-pilot fa lo stesso. |
| A gift arrives | Say it | Cosa succede quando arriva un regalo pari o superiore alla soglia qui sotto: si dicono il mittente e il nome, oppure suona un breve suono. |
| Only gifts worth at least | 100 diamonds | I regali più piccoli restano in silenzio, così un flusso di rose non copre la tua voce. |
| A top supporter arrives | Say it | Quando entra qualcuno dei segmenti scelti (Supporter arrives, sopra): 'Maya is here', oppure un breve suono. |
| A new follower | Nothing | Quando qualcuno ti segue durante la diretta. Off per impostazione predefinita: in una diretta affollata è un parlare continuo. |
| A question in chat | Nothing | Quando un commento finisce con un punto interrogativo, viene letto ad alta voce. Off per impostazione predefinita. |
| Voice volume | 80 % | Quanto è alta la voce. I suoni usano il volume del sistema. |
| Voice speed | 0 | 0 è la velocità normale della voce. Più basso è più lento, più alto è più veloce. |
| Voice | auto | Il nome di una voce installata. Vuoto = la voce predefinita del sistema. Scegli da un elenco in Voice alerts del co-pilot. |
| Pause between lines | 1.5 s | Silenzio lasciato dopo ogni riga pronunciata, così gli avvisi non si sovrappongono mai. |
| Lines that may wait | 5 | Quando in attesa ci sono più righe di così, la più vecchia viene scartata, così una pioggia di regali non parla per minuti. |

## Live co-pilot

| Setting | Default | Note |
|---|---|---|
| Goal | Diamonds | Cosa conta la barra di avanzamento nella finestra del co-pilot durante una diretta. |
| Goal target | 1000 | Il numero che vuoi raggiungere in una diretta. 0 nasconde la barra dell'obiettivo. |
| Question stays open for | 180 s | Quanto resta sul co-pilot una domanda senza risposta prima di sparire. |
| Window opacity | 92 % | Quanto è trasparente la finestra del co-pilot, così puoi tenerla sopra altre app. |
| Text size | 13 px | Dimensione del testo nella finestra del co-pilot. |
| Open when my account goes live | Off | Apre automaticamente il co-pilot quando l'account indicato sotto va in diretta. |
| My account | auto | Il tuo @username. Il co-pilot considera questo account come l'host. |

## Weekly digest

| Setting | Default | Note |
|---|---|---|
| Make a weekly digest | On | Una volta a settimana crea un riepilogo di una pagina su crescita, diretta migliore, sostenitori principali e momento migliore. |
| Day | Monday | In quale giorno si crea il riepilogo settimanale. |
| Time | 09:00 | A che ora del giorno si crea il riepilogo settimanale. |
| Send headline to phone | On | Invia i numeri principali anche al telefono, se gli avvisi sul telefono sono attivi. |
| Open the digest when it is ready | Off | Apre la pagina del riepilogo nel browser non appena è pronta. |

## Posts

| Setting | Default | Note |
|---|---|---|
| Track posts | On | Osserva i nuovi video e i post con foto. _(per singolo account)_ |
| Auto-download new posts | On | Salva sul PC ogni nuovo post appena compare. _(per singolo account)_ |
| Download existing posts at first check | Off | Salva anche i post che c'erano già quando hai aggiunto l'account. _(per singolo account)_ |
| Track stories | On | Osserva le nuove storie. _(per singolo account)_ |
| Auto-download stories | On | Salva le storie sul PC prima che spariscano dopo 24 ore. _(per singolo account)_ |
| Posts examined per check | 30 | Quanti dei post più recenti guardare a ogni controllo. 30 bastano, a meno che qualcuno pubblichi molto. |
| yt-dlp format | bv*+ba/b | Avanzato: quale qualità video sceglie lo strumento di download. Lascialo com'è se non sai di doverlo cambiare. |
| gallery-dl fallback for photo posts | On | Usa un secondo strumento di download per le presentazioni di foto quando il primo non ci riesce. |
| Download timeout | 600 s | Rinuncia a un singolo download se dura più di così. |
| Download sub-folder | {handle} | Come i download vengono ordinati in cartelle, per esempio una cartella per account. |
| Latest posts shown for an account | 12 posts | Quanti post mostra all'inizio la Overview di un account. Di più ne aggiunge lo stesso numero. Ogni account può avere il suo. _(per singolo account)_ |
| Track post performance | On | Registra nel tempo visualizzazioni e Mi piace di ogni post recente, così vedi quanto è cresciuto in fretta. _(per singolo account)_ |
| Sample views and likes every | 3600 s | Ogni quanto si annotano visualizzazioni e Mi piace. Si leggono durante il normale controllo dei post. _(per singolo account)_ |
| Track each post for | 14 days | I post più vecchi di così non vengono più misurati. |

## Notifications

| Setting | Default | Note |
|---|---|---|
| Alerts on | On | Off: nessun pop-up e nessun avviso sul telefono. Ogni account si può disattivare da solo; la sua attività viene comunque registrata. _(per singolo account)_ |
| Windows toasts | On | Mostra notifiche pop-up su questo PC. |
| Toast sound | On | Riproduce un suono con ogni pop-up. |
| Which sound | Windows default | Il suono che riproduce un avviso. Ogni account può avere il suo, così sai chi è senza guardare. _(per singolo account)_ |
| My own sound file | auto | Un file .wav da riprodurre quando è scelto 'My own sound file'. Ogni account può avere il suo. _(per singolo account)_ |
| ntfy push to phone | Off | Invia gli avvisi al telefono con l'app gratuita ntfy. Inquadra il codice QR qui sopra per configurarla. |
| ntfy server | https://ntfy.sh | Il servizio ntfy da usare. Lascia ntfy.sh a meno che tu ne gestisca uno tuo. |
| ntfy topic | auto | Il nome del tuo canale privato per gli avvisi sul telefono. Chiunque lo conosca può leggerli, quindi tienilo segreto. |
| ntfy access token | auto | Serve solo se gestisci un tuo server ntfy protetto da password. |
| Attach cover/avatar images | On | Aggiunge la foto del profilo o la copertina del video agli avvisi sul telefono. |
| Discord alerts for a team | Off | Invia a un canale Discord gli avvisi selezionati in Events. Tutti i membri di quel canale possono leggerli. |
| Discord webhook link | auto | Incolla il link del webhook dalle impostazioni del canale (Integrations, Webhooks). Tienilo privato: permette a chiunque di scrivere lì. |
| Telegram alerts for a team | Off | Invia a una chat Telegram, tramite il tuo bot, gli avvisi selezionati in Events. Tutti i membri di quella chat possono leggerli. |
| Telegram bot token | auto | Il token che BotFather ti ha dato per il tuo bot. Tienilo privato: permette a chiunque di scrivere come il bot. |
| Telegram chat ID | auto | Il numero della chat o del gruppo in cui scrive il bot (quello di un gruppo inizia con -), oppure un @channelname pubblico. |
| Do not disturb | Off | Silenzia ogni avviso. Tutto viene comunque registrato in Activity. |
| Quiet hours | Off | Attiva le ore di silenzio, per esempio di notte. |
| Quiet from | 23:00 | Quando iniziano le ore di silenzio. |
| Quiet until | 07:30 | Quando finiscono le ore di silenzio. |
| During quiet hours | Deliver silently | Cosa succede durante le ore di silenzio: gli avvisi arrivano in silenzio, vengono trattenuti, oppure passano solo le dirette. |
| Toast 'Mute' button duration | 60 min | Per quanto tempo il pulsante Mute su un pop-up silenzia gli avvisi. |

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

| Setting | Default | Note |
|---|---|---|
| Phone app | Off | Serve una versione di TT HostKit a misura di telefono ai telefoni che abbini inquadrando un codice. Solo sul tuo Wi-Fi; disattivata per impostazione predefinita. |
| Let the phone make changes | On | On: un telefono abbinato può mettere in pausa, controllare, registrare e aggiungere account. Off: può solo guardare. Non può mai cancellare. |
| Port | 8787 | La porta su cui viene servita l'app per il telefono. Windows può chiedere una volta di consentirla sulle reti private: rispondi di sì. |
| Pairing key | auto | Il segreto dentro il codice di abbinamento. Chiunque sul tuo Wi-Fi lo abbia può aprire l'app per il telefono, quindi tienilo privato. |
| Show notes about viewers in the phone app | Off | On: le note sugli spettatori compaiono nell'app per il telefono a tutti gli abbinati. Off: restano solo su questo PC. |
| View-only people may write notes | Off | On: anche chi può solo guardare può scrivere note sugli spettatori e note di passaggio. Non può comunque cambiare nient'altro. |

## Capture

| Setting | Default | Note |
|---|---|---|
| Screenshot shortcut | Ctrl+Shift+S | Funziona in ogni finestra dell'app. Vuoto = nessuna scorciatoia. |
| Copy each screenshot to the clipboard | On | Pronto da incollare in una chat o in un editor. |
| Screenshots folder | auto | Vuoto = <data>/Screenshots. Dentro, una cartella per account. |
| Record shortcut | Ctrl+Shift+R | Avvia e ferma la registrazione della finestra in primo piano. Vuoto = nessuna scorciatoia. |
| Record sound | On | Ciò che il PC sta riproducendo (la diretta o il replay come lo senti) entra nella registrazione. |
| Recording shape | As the window | Una forma fissa adatta la finestra dentro quella cornice. |
| Save the last | 30 s | Quanta parte di una diretta taglia dalla registrazione in corso la scorciatoia 'Save the last seconds'. |
| Save the last seconds shortcut | Ctrl+Shift+L | Vuoto = nessuna scorciatoia. |
| Card size | 9:16 vertical, 1080x1920 (TikTok, Reels, Shorts) | La forma delle card da condividere e delle card animate. |
| Show the TikTok safe-zone guide | Off | Segna dove stanno i pulsanti e la didascalia di TikTok, in modalità presentazione e nelle anteprime delle card. Mai in un file salvato. |
| Presentation mode shortcut | Ctrl+Shift+P | Vuoto = nessuna scorciatoia. Esc esce sempre dalla modalità presentazione. |
| Text size in presentation mode | 125 % | Un testo più grande si legge meglio su un telefono. 100 % è la dimensione normale. |
| Stamp captures with the brand | On | Aggiunge una striscia sottile con la foto dell'host, il nome utente e il tuo credito sotto screenshot, immagini dei pannelli e registrazioni di quell'host. _(per singolo account)_ |
| Brand colour | #7C6CFF | Un colore come #RRGGBB. Usato su card e timbro. _(per singolo account)_ |
| Second brand colour | #22D3EE | Un colore come #RRGGBB. _(per singolo account)_ |
| Editor's credit | auto | Per esempio: Edit by @yourname. Mostrato in piccolo su card e timbro. _(per singolo account)_ |
| Hashtags for captions | #tiktoklive #live | Aggiunti a ogni didascalia preparata. _(per singolo account)_ |

## TikTok account

| Setting | Default | Note |
|---|---|---|
| Use my sign-in for checks | Off | Permette a controlli e download di vedere ciò che vede il tuo account. Off è più sicuro: TikTok può limitare gli account usati da strumenti. |

## Network

| Setting | Default | Note |
|---|---|---|
| Proxy | auto | Lascia vuoto se la tua VPN copre tutto il PC. Compilalo solo se usi un'app proxy. _(riavvio)_ |
| Browser impersonation | Chrome | Quale browser finge di essere l'app quando parla con TikTok. Chrome funziona meglio. |
| Pause checks while offline | On | Se TikTok non è raggiungibile (per esempio la VPN è spenta), mette in pausa i controlli invece di accumulare errori. |
| Offline retry | 20 s | Quando è offline, ogni quanto verificare se TikTok è di nuovo raggiungibile. |

## Storage

| Setting | Default | Note |
|---|---|---|
| Data folder | auto | Cartella principale dei dati dell'app. Lascia vuoto per la posizione standard di Windows. _(riavvio)_ |
| Downloads folder | auto | Dove vanno i post e le storie salvati. Lascia vuoto per tenerli nella cartella dei dati. _(riavvio)_ |
| Recordings folder | auto | Dove vanno le dirette registrate. Scegli un disco grande se registri molto. _(riavvio)_ |
| Chat logs folder | auto | Dove vanno le chat delle dirette salvate. _(riavvio)_ |
| Keep logs for | 14 days | I vecchi file di log vengono cancellati dopo questo numero di giorni. |
| Keep cache for | 30 days | I file temporanei (immagini, anteprime) vengono eliminati dopo questo numero di giorni. |
| Keep activity for | 365 days | Le voci in Activity più vecchie di così vengono rimosse. |
| Clean up automatically | Off | Applica da sola le regole qui sotto qualche volta al giorno. Off: non viene rimosso nulla di quanto segue finché non pulisci a mano. |
| Keep recordings for | 0 days | Le registrazioni più vecchie di così vanno nel Cestino. 0 le conserva per sempre. |
| Most space for recordings | 0 GB | Quando le registrazioni occupano più spazio di così, vanno via prima le più vecchie. 0 significa nessun limite. |
| Keep saved posts for | 0 days | I post e le storie salvati più vecchi di così vanno nel Cestino. 0 li conserva per sempre. |
| Keep chat and gifts of lives for | 0 days | Le dirette più vecchie perdono chat e regali, quindi escono da Replay, Search e Insights. 0 li conserva per sempre. |
| Keep clips for | 0 days | Le clip e i montaggi dei momenti salienti più vecchi di così vanno nel Cestino. 0 li conserva per sempre. |
| Keep exports for | 0 days | I file esportati più vecchi di così vanno nel Cestino. 0 li conserva per sempre. |
| Keep screenshots and app recordings for | 0 days | Screenshot, registrazioni dell'app e card più vecchi di così vanno nel Cestino. 0 li conserva per sempre. |
| Keep follower history for | 0 days | I punti del grafico dei follower più vecchi di così vengono rimossi. 0 conserva tutta la cronologia. |
| Keep post view samples for | 0 days | Le letture delle visualizzazioni dei post più vecchie di così vengono rimosse. 0 le conserva tutte. |
| Keep "no longer listed" followers for | 0 days | Le persone uscite da un elenco di follower vengono dimenticate dopo questo tempo. 0 le conserva per sempre. |
| Keep remembered viewers for | 0 days | Gli spettatori non visti in una diretta per questo tempo vengono dimenticati. 0 li conserva per sempre. |

## Updates

| Setting | Default | Note |
|---|---|---|
| Check GitHub for app updates | On | Cerca una versione più recente di TT HostKit una volta al giorno. |
| Install app updates automatically | Off | Installa da sola le nuove versioni. Off: ti viene chiesto prima. Non aggiorna mai durante una registrazione. |
| Include pre-releases | Off | Propone anche versioni di prova prima che siano finite. Lascia Off per stabilità. |
| Auto-update tools | On | Mantiene aggiornati gli strumenti di download. TikTok cambia spesso, quindi così tutto continua a funzionare. |
| Check every | 24 h | Ogni quanto cercare aggiornamenti. |
| Update yt-dlp | On | Mantiene aggiornato lo strumento che scarica i video. |
| Update gallery-dl | On | Mantiene aggiornato lo strumento che scarica le foto. |
| Update TikTokLive | Within 7.x only | Mantiene aggiornato lo strumento della chat delle dirette. 'Within 7.x' evita grandi cambiamenti che potrebbero rompere funzioni. |
