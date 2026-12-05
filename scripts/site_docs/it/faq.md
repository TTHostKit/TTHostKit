# FAQ: come faccio…?

Risposte brevi, raggruppate per quello che vuoi fare. Ognuna dice dove cliccare.

Tre cose funzionano quasi ovunque e conviene impararle per prime:

1. **La freccia e i tre puntini** a fine riga: la freccia apre la riga, i puntini aprono il suo menu. Anche il clic destro apre lo stesso menu.
2. **Ctrl+K** porta a qualsiasi account, spettatore, follower, pagina o azione scrivendo poche lettere.
3. **Passa il mouse** su qualsiasi pulsante o impostazione per un suggerimento di una riga.

## Indice

1. [Per iniziare](#1-getting-set-up)
2. [Account](#2-accounts)
3. [Avvisi](#3-alerts)
4. [Guardare una diretta](#4-watching-a-live)
5. [Registrazione](#5-recording)
6. [Battle e giochi](#6-battles-and-games)
7. [Rivedere una diretta passata](#7-replaying-a-past-live)
8. [Persone: gifter, spettatori e follower](#8-people-gifters-viewers-and-followers)
9. [Numeri per gli host](#9-numbers-for-hosts)
10. [Cercare](#10-searching)
11. [Post e storie](#11-posts-and-stories)
12. [Clip, reel ed esportazioni](#12-clips-reels-and-exports)
13. [Muoversi nell'app](#13-getting-around)
14. [Spazio, pulizia e privacy](#14-storage-clean-up-and-privacy)
15. [Aggiornamenti](#15-updates)
16. [Quando qualcosa non va](#16-when-something-is-wrong)
17. [Sull'app](#17-about-the-app)
18. [Catturare e condividere](#18-capturing-and-sharing)
19. [Statistiche e report](#19-analytics-and-reports)
20. [Aiuti per la diretta e strumenti per gli host](#20-live-helpers-and-host-tools)
21. [Lavorare in team](#21-working-with-a-team)

---

## 1. Per iniziare

### Come la installo?
Il modo più facile: scarica [TTHostKit-Setup.exe](https://github.com/tthostkit/tthostkit/releases/latest/download/TTHostKit-Setup.exe), aprilo e premi **Install**. Windows mostra un avviso blu perché il file non è firmato con un certificato a pagamento: clicca **More info**, poi **Run anyway**.

Oppure incolla questo in PowerShell e premi Invio:

```powershell
irm https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.ps1 | iex
```

Installa l'app, mette un'icona sul desktop e nel menu Start, e la avvia. Vedi [Per iniziare](getting-started.md).

### Posso usarla su un Mac?
Sì, come **beta che non è ancora stata provata su un vero Mac**. È compilata e testata solo sulle macchine Mac di GitHub, quindi segnala cosa trovi. Apri **Terminal**, incolla questa riga e premi Invio:

```sh
curl -fsSL https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.sh | sh
```

Mette TT HostKit nella cartella Applicazioni del tuo utente, dove la trovano Launchpad e Spotlight. Non chiede nessuna password e non installa altro. Esegui di nuovo la stessa riga per aggiornare. Per rimuoverla, aggiungi ` -s -- --uninstall` alla fine della riga; registrazioni, dati e impostazioni restano.

Cosa cambia su un Mac:

- Sta nella **barra dei menu** in alto sullo schermo, non in un'area di notifica.
- Gli avvisi hanno titolo, testo e suono, ma niente pulsanti né immagine, e il Mac li elenca sotto "Script Editor". Il primo avviso può chiederti di consentire le notifiche.
- Per registrare serve **ffmpeg**, che non viene installato per te. Con Homebrew: `brew install ffmpeg`.
- Le registrazioni dell'app stessa contengono solo l'audio dei lettori di dirette, replay e post.
- La prima volta che registri l'app, il Mac chiede di lasciare che TT HostKit registri lo schermo: consentilo in System Settings → Privacy & Security → Screen Recording, poi avvia di nuovo la registrazione.
- La versione è per Mac Intel. Un Mac con chip Apple la esegue tramite Rosetta, che Apple offre di installare.
- **Start with Windows** si chiama **Start at login**.

### Ho due icone "TT HostKit" sul Desktop, oppure l'icona non fa nulla. Perché?
Il tuo Desktop è condiviso tra i tuoi PC da OneDrive. Un'icona creata su un PC punta ai file di quel PC, quindi sull'altro non fa nulla. Dalla versione 2.0.6 il programma di installazione lascia stare l'icona dell'altro PC e ne crea una per ogni PC, chiamata **TT HostKit (nome del PC)**. Usa quella con il nome di questo PC, oppure la voce del menu Start, che non è mai condivisa.

### Mi serve un account TikTok?
No. Tutto funziona sulle pagine pubbliche senza accedere. Accedere è facoltativo; vedi [Come accedo a TikTok?](#how-do-i-sign-in-to-tiktok)

### Come la faccio partire con Windows?
Settings → General → **Start with Windows**. **Start minimised to tray** decide se si apre la finestra o se parte in silenzio nell'area di notifica. Funziona anche nella copia del Microsoft Store.

### Come la tengo attiva quando chiudo la finestra?
Settings → General → **Close button hides to tray**. Se è disattivata, chiudere la finestra chiude l'app. Per uscire dall'area di notifica, clicca con il tasto destro sull'icona e scegli **Quit**.

### Come passo dal tema scuro a quello chiaro?
Clicca **Light** o **Dark** in fondo alla barra laterale, oppure scegli Settings → General → **Theme**.

### Posso usare l'app nella mia lingua?
Sì, se è una delle 26: inglese, gujarati, nepalese, arabo, bengalese, cinese (semplificato), cinese (tradizionale), olandese, filippino, francese, tedesco, hindi, indonesiano, italiano, giapponese, coreano, malese, polacco, portoghese, russo, spagnolo, thai, turco, ucraino, urdu e vietnamita. Scegli la lingua in uno di tre posti:

1. la prima schermata della configurazione, la prima volta che l'app si avvia;
2. Settings → General → **Language**;
3. clic destro sull'icona nell'area di notifica → **Language**.

L'app cambia subito, senza riavvio, e l'app per il telefono la segue. Arabo e urdu sono impaginati da destra a sinistra. Date, numeri e plurali seguono la lingua. Una finestra già aperta per conto suo, come un replay o il co-pilot, mostra la nuova lingua quando la riapri. Vedi [Lingua](user-guide.md#language) nella guida utente.

### Come torno all'inglese?
Premi il pulsante **English** accanto all'elenco delle lingue (Settings → General, o la prima schermata della configurazione). È sempre scritto in inglese, con un globo sopra. Oppure clic destro sull'icona nell'area di notifica → **Language** → **English**, la prima voce.

### Una traduzione è sbagliata. Come la correggo?
Le traduzioni sono state fatte da una macchina e non sono ancora state riviste da un madrelingua di ogni lingua, quindi le correzioni sono benvenute. Due modi:

1. [Apri una segnalazione](https://github.com/tthostkit/tthostkit/issues) con la lingua, il testo com'è mostrato dall'app, dove si trova e cosa dovrebbe dire.
2. Correggila tu: ogni lingua è un solo file, `tthostkit/locale/<code>.json`, dove ogni testo inglese ha accanto la sua traduzione. Correggi il testo e apri una pull request. [L'app in altre lingue](translating.md#8-translating-a-language) ha i passaggi e le regole, come lasciare ogni `{placeholder}` così com'è.

### Perché alcuni testi sono ancora in inglese?
Alcune cose restano in inglese o come sono arrivate, di proposito:

1. **Chat, nomi, nomi dei regali e titoli delle dirette** sono mostrati come li invia TikTok. L'app non traduce ciò che hanno scritto le persone, e le tue note restano come le hai scritte.
2. **Alcuni pulsanti del sistema**, come Yes, No e Cancel, restano in inglese.
3. **Le parole chiave che scrivi.** Dove un'impostazione ti chiede di scrivere una parola chiave da un elenco che mostra, la parola chiave è la parola inglese mostrata: l'app capisce solo quelle.
4. **I nomi** TT HostKit, TikTok, Discord, Telegram, ntfy e ffmpeg, e i nomi di file e cartelle.
5. **Il sito web, questo aiuto e il programma di installazione** sono solo in inglese.
6. **Voci vecchie.** Un avviso già presente in Activity resta nella lingua in cui è stato scritto.

Se un'intera frase dell'app è in inglese mentre il resto è tradotto, quella traduzione manca o è stata rifiutata perché difettosa: per favore [segnalalo](https://github.com/tthostkit/tthostkit/issues).

### Come nascondo o fisso la barra laterale?
Clicca la puntina in cima alla barra laterale. Se non è fissata, si riduce alle icone e si apre quando ci passi sopra il mouse.

### Ci sono troppe impostazioni. Quali contano?
Apri Settings → **Essentials**: le due dozzine che servono alla maggior parte delle persone, in una sola pagina. Tutto il resto è nella sua sezione sotto **Advanced**. La casella di ricerca guarda ogni impostazione e ti dice quante ne ha trovate.

### Come nascondo le parti dell'app che non uso mai?
Settings → Essentials → **Show these areas**. Disattiva Browse, Analytics, Search, Activity, Recordings o il co-pilot della diretta e escono dal menu. Non viene cancellato nulla; riattivali quando vuoi.

### Come rivedo la configurazione del primo avvio?
Settings → Essentials → **Run setup again**, in fondo alla pagina. Cambia le stesse impostazioni della pagina Settings.

### TikTok funziona per me solo tramite una VPN. C'è qualcosa da impostare?
Collega la VPN e l'app la usa. Se usi invece un proxy, inseriscilo in Settings → Network → **Proxy**. Quando TikTok non è raggiungibile la barra laterale dice **Offline** e i controlli aspettano invece di fallire.

### Come accedo a TikTok?
1. Vai in Settings → **TikTok account** e premi **Sign in to TikTok**.
2. Accedi sulla pagina di TikTok, che si apre dentro l'app. L'app non vede né salva mai la tua password.
3. Facoltativo: attiva **Use my sign-in for checks** così download e controlli usano la tua sessione.

Esci di nuovo dallo stesso posto.

---

## 2. Account

### Come vedo un solo account ovunque?
Sceglilo nel selettore di account in cima a qualsiasi pagina, accanto a Back. Da quel momento ogni pagina mostra solo quell'account, finché non premi la **✕** accanto al selettore o scegli **All accounts**. Gli avvisi arrivano comunque per ogni account. Vedi [Un account, o tutti](user-guide.md#one-account-or-all-of-them).

### Come aggiungo un account da seguire?
1. Apri **Accounts** e premi **Add account**.
2. Incolla un @username o un link di profilo. Puoi incollarne diversi insieme.

Sono accettati solo nomi utente e link di profilo TikTok. Mentre incolli, la casella dice quali account aggiungerà e quali pezzi non sono un nome utente. Il primo controllo è silenzioso: i post esistenti vengono annotati, non annunciati.

### Come tengo un account in cima a ogni elenco?
Aprilo e premi **Pin**, oppure clic destro → **Pin to the top of every list**. Gli account fissati vengono per primi in ogni elenco di account. **Unpin** dagli stessi posti.

### Come aggiungo qualcuno che vedo in un elenco?
Clic destro su di lui ovunque (un gifter, un follower, un ospite, un nome in chat) e scegli **Start watching this account**.

### Come smetto di seguire un account?
1. Per metterlo in pausa, apri l'account e disattiva **Monitoring**, oppure clic destro e scegli **Pause monitoring**.
*Modificato nella 2.3.1 (5 dicembre 2026): il cestino ora si trova sotto **More** → **Stop watching and remove…** nell'account.*

2. Per rimuoverlo, apri l'account e premi l'icona del cestino. La finestra conta i suoi file salvati; spunta **Also remove its library** e vanno nel Cestino. Una cartella con registrazioni segnate Keep for ever resta dov'è.

### Come controllo un account subito?
Aprilo e premi **Check now**, oppure clic destro e scegli **Check now**. **F5** controlla ogni account.

### Come do a un account impostazioni tutte sue?
*Modificato nella 2.3.1 (5 dicembre 2026): **Overrides** ora si trova sotto **More** nell'account, qui e nelle risposte qui sotto.*

Apri l'account e premi **Overrides**. Puoi impostare orari di controllo, registrazione, download e avvisi propri. Le impostazioni segnate **per account** nella pagina Settings sono quelle che puoi sovrascrivere.

### Come vedo lo storico dei follower di un account?
Apri l'account. La scheda **Overview** ha il grafico dei follower; scegli 24 ore, 7 giorni, 30 giorni o tutto.

### Perché un account mostra "Issue"?
Aprilo e leggi la riga sotto i pulsanti. Le cause più comuni sono un nome utente sbagliato, un account diventato privato o rimosso, oppure TikTok che limita i controlli per un po'. Vedi [Quando qualcosa non va](#16-when-something-is-wrong).

---

## 3. Avvisi

### Come disattivo gli avvisi per un solo account?
Accounts → scegli l'account → **Overrides** → **Notifications** → porta **Alerts on** su Custom e disattivalo. Quell'account compare comunque in Activity; smette solo i pop-up e gli avvisi sul telefono.

### Come do a un account un suono di avviso tutto suo?
Accounts → scegli l'account → **Overrides** → **Notifications**. Porta **Which sound** su Custom e scegli un suono di Windows, **My own sound file** (un .wav che scegli sotto) o **No sound**. **Hear its alert** in alto lo riproduce. Il suono per tutti gli altri è in Settings → Notifications.

### Come ricevo gli avvisi sul telefono?
1. Installa la app gratuita **ntfy** dal Play Store o dall'App Store.
2. In Settings → **Notifications**, inquadra il codice QR con il telefono e tocca Subscribe.
3. Attiva **ntfy push to phone** e premi **Send test to phone**.

Se il test non arriva, vedi [Avvisi sul telefono: quando qualcosa non va](phone.md#phone-alerts-when-something-is-wrong).

### Posso usare TT HostKit sul telefono?
Sì, sul Wi-Fi di casa. Settings → **Phone app** → attiva **Phone app**, poi inquadra il codice con la fotocamera del telefono e apri il link. Il browser del telefono mostra chi è in diretta, ogni diretta salvata con registrazione e chat, i gifter e le statistiche, e può avviare una registrazione. Non si installa nulla e nulla va su internet. La guida passo per passo è [TT HostKit sul telefono](phone.md#part-2-the-phone-app).

### L'app per il telefono è un'app separata? Posso aprirla su un tablet o su un altro computer?
È un compagno dell'app sul tuo PC, non un'app separata: il PC osserva e registra, e il compagno lo mostra. È una pagina web servita dal tuo PC, quindi qualsiasi browser moderno della tua rete di casa può aprirla. Un tablet inquadra il codice come un telefono. Su un altro computer, premi **Copy link** in Settings → Phone app, mandati il link e aprilo lì. Vedi [Aprirla su un tablet o un altro computer](phone.md#open-it-on-a-tablet-or-another-computer).

### Come abbino un telefono?
1. Settings → **Phone app** → attiva **Phone app**. Se Windows Firewall lo chiede, consentilo sulle reti **Private**.
2. Metti il telefono sullo stesso Wi-Fi del PC.
3. Inquadra con la fotocamera del telefono il codice in quella pagina e tocca il link.

Per metterla nella schermata Home: in Chrome tocca **⋮** → **Add to Home screen**; in Safari tocca **Share** → **Add to Home Screen**.

### Il mio telefono non riesce ad aprire l'app per il telefono. Perché?
Quasi sempre una di tre cose: il telefono è sui dati mobili o su un Wi-Fi ospiti invece che sul Wi-Fi del PC; Windows Firewall la blocca (consenti **Python** sulle reti **Private**); oppure una VPN sul PC la nasconde alla tua rete di casa (attiva "allow local network access" della VPN). Ogni caso, con la sua soluzione, è in [L'app per il telefono: quando qualcosa non va](phone.md#the-phone-app-when-something-is-wrong).

### Qualcun altro può aprire la mia app per il telefono?
Solo con una chiave di abbinamento, e solo dalla tua rete. La tua chiave è dentro il codice che inquadri: non condividerne una foto. Se potrebbe essere trapelata, premi **New key** in Settings → Phone app: cambia solo il tuo codice, quindi i telefoni abbinati con quello inquadrano il nuovo, e le persone che hai aggiunto mantengono i propri link. Per far entrare un aiutante, non dargli il tuo codice: [dagli un link tutto suo](#how-do-i-let-a-helper-use-the-phone-app). L'app per il telefono non può mai cancellare nulla, e con **Let the phone make changes** disattivato può solo guardare.

### Come rivedo una diretta sul telefono?
Nell'app per il telefono apri **Replays**, tocca una diretta segnata **Recorded** e premi play. Chat, regali e battle scorrono insieme al video; tocca qualsiasi riga, momento saliente o ospite per saltare lì. Le registrazioni salvate come MP4 si riproducono sul telefono.

### Come scelgo di cosa essere avvisato?
Settings → Notifications ha una riga per ogni tipo di evento, con un interruttore per i pop-up di Windows e uno per il telefono. Gli eventi sono: è andato in diretta, diretta terminata, nuovo post, nuova storia, ospite entrato, un account seguito è ospite altrove, una persona seguita individuata in un pubblico, una parola chiave detta in chat, nickname, bio o avatar cambiati, traguardo di follower, registrazione terminata, una diretta non registrata, un post che decolla, una diretta pianificata sta per iniziare, post scaricato, errori ripetuti, aggiornamento dell'app, riepilogo settimanale. Alcune righe sono sotto **Advanced** in quella pagina.

### Come silenzio gli avvisi per un po'?
Clicca **Quiet** in fondo alla barra laterale, oppure clic destro sull'icona nell'area di notifica e scegli **Do not disturb**. I controlli continuano; si fermano solo gli avvisi.

### Come ricevo un avviso quando una parola viene detta nella chat di una diretta?
Settings → Live → **Chat keywords to alert on**. Inserisci le parole separate da virgole, per esempio il tuo nome o "collab". Anche la virgola di una tastiera giapponese, cinese, araba o urdu funziona come quella normale.

### Come ricevo un avviso quando una persona precisa compare nella diretta di qualcuno?
Settings → **Guests & audience** → **Extra people to spot**. Inserisci i loro @username. Le persone che già segui vengono individuate in automatico. L'app vede le persone che scrivono in chat, regalano, mettono mi piace, seguono, condividono o compaiono in classifica; non può vedere per nome gli spettatori silenziosi, a meno che TikTok non segnali il loro ingresso.

### Come ricevo un avviso quando qualcuno entra in una diretta come ospite?
Gli ospiti degli host seguiti vengono rilevati in automatico. Per essere avvisato di ogni ospite, attiva Settings → Guests & audience → **Alert on every guest**.

### Come cambio la velocità con cui nota le cose?
*Corretto il 5 dicembre 2026: dalla versione 2.2.1 le dirette sono controllate ogni minuto per impostazione predefinita, non ogni 2 minuti come dice la riga seguente.*

Settings → **Monitoring**. Per impostazione predefinita le dirette sono controllate ogni 2 minuti, i profili ogni 15, i post ogni 20 e le storie ogni 30. Tempi più brevi su molti account rischiano che TikTok ti limiti.

Intorno all'ora del giorno in cui un account di solito va in diretta (da mezz'ora prima a un'ora dopo, in base alle sue dirette delle ultime quattro settimane) i controlli delle dirette vanno due volte più spesso, mai più spesso di ogni 30 secondi. Disattivalo con Settings → Monitoring → **Check more often near usual live times**. Un singolo controllo fallito di una diretta viene ritentato dopo 15 secondi; dopo errori ripetuti l'attesa più lunga è di 10 minuti. Mentre TikTok non è raggiungibile del tutto, l'app prova la connessione ogni 20 secondi.

**Dopo l'aggiornamento alla 2.2.1 i miei intervalli sono cambiati.** Dove le tue impostazioni avevano ancora i vecchi valori predefiniti (120 secondi per le dirette, 3600 secondi per l'attesa più lunga, 60 secondi per il test di connessione), sono passate ai nuovi una sola volta. Un valore che avevi scelto tu è stato lasciato com'era, e puoi rimettere i vecchi valori in Settings → Monitoring.

### Non ricevo pop-up su Windows. Perché?
Controlla Windows Settings → System → Notifications → TT HostKit, e disattiva Do Not Disturb o Focus. Poi premi **Test Windows toast** in Settings → Notifications.

---

## 4. Guardare una diretta

### Come guardo una diretta?
1. Apri **Live**. Chi è in diretta sta in cima all'elenco.
2. Clicca su uno. Il video si riproduce a sinistra con le schede a destra.

Un pulsante **Watch** compare anche nella Dashboard, nell'avviso e in ogni menu del clic destro mentre qualcuno è in diretta.

### Cosa sono le schede accanto al video?
| Scheda | Cosa mostra |
|---|---|
| Chat | Commenti, regali, follow e ingressi mentre accadono |
| Gifts | Ogni regalo, il più recente per primo |
| Top gifters | Tutti quelli che hanno regalato da quando l'app si è connessa, con diamanti, regali e quota |
| Ranking | La classifica di TikTok per la stanza |
| People | Tutti quelli visti nella stanza e cosa ha fatto ciascuno |
| Guests | Chi è sullo schermo con l'host |
| Stats | Spettatori ora, picco, spettatori totali, tempo, commenti, regali, diamanti, gifter, follow, mi piace |

### Come vedo i top gifter e i numeri completi di un'intera diretta registrata?
Apri il replay e scegli la scheda **Whole live**. Ha i numeri finali, la classifica completa dei gifter, come si sono distribuiti i regali, i regali più grandi, i tipi di regalo, battle, giochi e i chatter più attivi. Nella scheda **Top gifters**, passa da **Up to this moment** a **Whole live** per la classifica finale.

### Perché Top gifters è diverso da Ranking?
Misurano cose diverse. **Top gifters** è il conteggio dell'app dei diamanti dei regali che ha visto dopo essersi connessa. **Ranking** è la classifica di TikTok nei punti di TikTok, che può includere regali fatti prima che l'app entrasse. TikTok invia solo i primi pochi del momento; l'app tiene tutti quelli che ha messo in classifica.

### Posso vedere tutti quelli che stanno guardando?
Nessuno strumento può elencare ogni spettatore silenzioso. La scheda **People** elenca tutti quelli che TikTok segnala: chi scrive in chat, regala, mette mi piace, segue, condivide, entra o compare in classifica. Filtrala per Gifters, Chatters, Followed or shared, Likers o Only watched.

### Come cerco qualcuno dalla chat?
Clicca o fai clic destro sul suo nome in chat. Il menu offre il suo profilo, il suo Gifter profile, i suoi commenti e regali, e Start watching.

### Come segno un momento a cui tornare?
Premi **Mark** nel lettore, oppure **Ctrl+M**. I segni compaiono come momenti salienti di quella diretta.

### Come apro la sua pagina TikTok?
Premi **Profile**, oppure il pulsante a bussola nel lettore. Si apre nel browser dell'app (la pagina **Browse**).

### Come faccio aprire il lettore da solo quando qualcuno va in diretta?
Settings → Live → **Auto-open live viewer**. Usa Overrides per farlo solo per un account.

---

## 5. Registrazione

### Come faccio occupare meno spazio alle registrazioni?
Settings → Live → **Make recordings smaller**. Dopo la fine di una diretta l'app codifica di nuovo la registrazione al livello che scegli: Light, Balanced, Strong, Smallest, oppure Custom con i tuoi numeri. Usa il processore per un po' e non tocca mai una registrazione finché quella più piccola non è completa. Per farlo solo per un account, impostalo in Overrides → Live & recording di quell'account.

### Come tengo solo le ultime registrazioni di un account?
Settings → Live → **Recordings to keep per account**. 0 le tiene tutte. Con 5, la sesta più recente e quelle più vecchie vanno nel Cestino dopo ogni nuova registrazione. Ogni account può avere il suo numero in Overrides.

### Come registro una diretta?
Premi **Record** nel lettore. Il pulsante mostra chiaramente quando la registrazione è attiva. Premilo di nuovo per fermarla.

### Come registro ogni diretta in automatico?
Settings → Live → **Auto-record lives**. Per registrare solo alcuni account, lascialo disattivato e attivalo negli **Overrides** di ciascun account.

### Dove vanno le registrazioni?
`Recordings\<username>` dentro la tua cartella dati. Nell'app: la pagina **Recordings** elenca ogni registrazione di ogni account, e la scheda **Recordings** di un account elenca le sue. About → Locations mostra la cartella.

### Cosa mi serve per registrare?
ffmpeg. Se la registrazione non parte, esegui `winget install Gyan.FFmpeg`, oppure imposta il percorso in Settings → Live → **ffmpeg**.

La copia del Microsoft Store non installa mai ffmpeg da sola (le app dello Store non possono scaricare programmi), quindi su quella copia installalo una volta con la riga qui sopra.

### Come evito che le registrazioni riempiano il disco?
1. Settings → Live → **Maximum recording length** e **Stop recording below free space**.
2. [Data management](#how-do-i-free-up-space) può rimuovere le registrazioni più vecchie di un certo numero di giorni, o tenere le registrazioni sotto una certa dimensione.

### Posso riavviare l'app mentre sta registrando?
Sì. Uscire dall'area di notifica, o riavviare dopo un aggiornamento, termina prima il file della registrazione. Un nuovo file parte quando l'app si ricollega, e Replay unisce i due su un'unica linea temporale.

### Dove vedo tutte le registrazioni?
Apri **Recordings** nel menu (Ctrl+5): ogni registrazione di ogni account, la più recente per prima. Cerca per nome o data, oppure scegli un solo account. **Play** la apre con chat e regali.

### Come so se la registrazione funziona?
Recordings → **Status and missed lives**. La scheda dice **Recording**, **Armed** o **Not armed** in una frase, elenca quali account sono registrati da soli e perché gli altri no, e mostra lo spazio libero sul disco delle registrazioni.

### Come mi assicuro che una registrazione non venga mai cancellata?
Nella pagina **Recordings** selezionala e premi **Keep for ever** (è anche nel menu dei tre puntini, e nella scheda Recordings di un account). Nessuna pulizia la rimuove, né la chat e i regali della sua diretta, qualunque siano le regole, e "Recordings to keep per account" la salta. Cancellarla a mano ti chiede prima conferma, citandola per nome.

### Come so che una diretta non è stata registrata?
Ricevi un avviso che ne dice il motivo, per esempio il disco era pieno o ffmpeg non è stato trovato, e la diretta è elencata in **Recordings → Status and missed lives** e nella Dashboard. Anche una diretta registrata solo in parte è elencata, con ciò che manca.

### L'app era chiusa ieri sera. Mi sono perso una diretta?
L'app non può saperlo, quindi lo dice: gli account che registri ricevono una nota "may have been missed" con gli orari in cui era chiusa, in Recordings → Status and missed lives. Viene annotata solo quando l'app è rimasta assente per venti minuti o più, e non c'è nessun avviso.

### Come porto una registrazione sul telefono?
Nella pagina Recordings premi i tre puntini sulla registrazione → **Send to phone…** e inquadra il codice con un telefono abbinato all'app per il telefono, sullo stesso Wi-Fi. Si riproduce lì e il browser del telefono può salvarla. In quel codice non c'è nessuna chiave, quindi a un telefono non abbinato viene chiesto prima di abbinarsi. L'app per il telefono deve essere attiva.

---

## 6. Battle e giochi

### Come vedo il punteggio di una battle?
Apri la diretta. Quando l'host è in una battle compare sopra il video una barra del punteggio con entrambi i punteggi, il tempo rimasto e i migliori sostenitori di ogni lato. Mostra il risultato quando la battle finisce.

### E le battle a squadre?
La barra tratta ogni squadra come un lato, con il nome dei suoi host, con i totali di squadra e i punti di ogni host sotto. Con tre o più host o squadre diventa un elenco in classifica. TikTok dà il nome degli host quando inizia una battle, quindi se entri a battle in corso un host senza nome compare come "Host" con la fine del suo id finché non inizia la battle successiva.

### Cos'è la classifica in una diretta con più ospiti?
Quando più persone sono sullo schermo, TikTok dà punti a ciascuna. L'app li mostra come classifica sopra il video: tutti quelli sullo schermo, il migliore per primo, con l'host segnato.

### I punteggi vengono salvati?
Sì, con la chat, dalla versione 1.4.0 (battle) e 1.5.0 (punti con più ospiti). Replay li mostra nel momento che viene riprodotto, e la scheda **Stats** di una diretta passata elenca le sue battle e i suoi giochi. Le dirette salvate da versioni più vecchie non hanno punteggi salvati.

---

## 7. Rivedere una diretta passata

### Come rivedo una diretta passata?
1. Apri **Live** e scegli l'account (gli account offline sono elencati sotto quelli in diretta).
2. Scegli **Past lives** e apri la diretta: premi la freccia a fine riga, oppure fai doppio clic.
3. La scheda **Replay** riproduce la registrazione con chat e regali che scorrono insieme.

Puoi anche aprire una registrazione dalla pagina **Recordings**, oppure fare clic destro su una diretta passata e scegliere **Replay with chat and gifts**.

### Cosa posso fare in Replay?
1. Clicca su una riga qualsiasi per portare lì il video.
2. Usa la linea temporale: il viola è registrato, i segni gialli sono i regali più grandi, i blu sono ospiti che entrano, i rossi segnano l'inizio o la fine di una battle. Avvicinati a un segno per leggere cosa è; clicca per saltare appena prima. La legenda sotto la barra dà il nome ai colori.
3. Usa le stesse schede di una diretta. Ognuna mostra la diretta com'era nel momento riprodotto, quindi Top gifters e Ranking si riempiono man mano che la registrazione va avanti.
4. Filtra la chat per tipo, oppure cercaci.
5. Cambia la velocità fino a 4×. **Space** avvia e mette in pausa; **Left** e **Right** si spostano di 10 secondi.

### E se la diretta non è stata registrata?
Replay funziona lo stesso. Scorre chat e regali con il loro tempo, senza video.

### Dov'è l'elenco dei top gifter di un'intera diretta?
Apri la diretta passata e clicca la scheda **Gifts** accanto a Replay. **Top gifters** è la prima tabella. Dentro Replay, la scheda **Top gifters** mostra la classifica fino al momento riprodotto.

### Come salto subito a un regalo, un ospite o un momento saliente?
Fai doppio clic nella scheda **Gifts**, **People** o **Stats** della diretta passata. Replay si apre in quel momento.

### Come vedo i numeri di una diretta passata?
La scheda **Stats** della diretta passata: tempo in diretta, picco di spettatori, commenti, diamanti, guadagni stimati, nuovi follower, un grafico minuto per minuto, battle, giochi e momenti salienti.

---

## 8. Persone: gifter, spettatori e follower

### Come scopro tutto su un gifter?
Clic destro su di lui in qualsiasi elenco e scegli **Gifter profile**. Mostra:

1. il suo segmento (whale, regular, new, lapsed, one-time, occasional) e se i suoi regali stanno crescendo o calando;
2. diamanti, valore stimato, posizione e quota, dirette in cui ha regalato, media per diretta e regalo più grande;
3. quando in una diretta di solito regala, e quanto durante le battle o con un ospite sullo schermo;
4. una tabella diretta per diretta e i suoi regali preferiti.

Scegli **All time**, 90, 30 o 7 giorni, oppure **One live** in alto; ogni numero ne segue la scelta.

### Come vedo chi sono i miei sostenitori più grandi?
Analytics → Gifters → **Gifters** elenca ogni gifter con segmento e andamento; filtra per segmento o cerca per nome. Gifters → **Supporters** elenca tutti quelli che hanno regalato o scritto in chat.

### Come vedo chi regala di più e chi sta sparendo?
Analytics → Gifters → Gifters ha gli elenchi **Rising**, **Slipping away** e **New gifters**, e **Who comes back**: dei gifter alla prima volta di ogni diretta, quanti hanno regalato di nuovo.

### Come trovo i sostenitori che hanno smesso di venire?
Analytics → Gifters → Supporters → **Gone quiet** elenca i migliori sostenitori che hanno perso le tue dirette recenti. Imposta quante in Settings → Insights & clips → **Gone quiet after**.

### Come tengo una nota privata su uno spettatore?
Analytics → Gifters → Supporters → apri lo spettatore e scrivi nella casella delle note. Le note restano sul tuo PC, a meno che attivi **Show notes about viewers in the phone app** (Settings → Phone app); allora tutti gli abbinati all'app per il telefono possono leggerle. La casella dice quale caso è: "Private note (only on this PC)" oppure una nota che gli abbinati possono leggere.

### Come vedo i follower e i seguiti di un account?
Apri l'account e scegli **Followers** o **Following**. L'elenco ne mostra 100 alla volta con **Show more**, e **Search** raggiunge tutto l'elenco. **No longer listed** mostra le persone che se ne sono andate.

### Come esporto i follower in un foglio di calcolo?
Apri l'account → Followers (o Following) → **Export CSV**.

### Perché l'elenco dei follower contiene meno persone di quante dice il profilo?
TikTok consegna solo una parte di un elenco grande, e una parte diversa ogni volta. L'app tiene tutti quelli che le sono stati consegnati. Per questo nessuno viene segnato "no longer listed" a meno che sia tornata quasi tutta la lista.

### Come apro il profilo TikTok di qualcuno?
Clic destro su di lui e scegli **View profile** (dentro l'app) oppure **Open profile in web browser**. Il doppio clic su un follower o su uno spettatore in classifica fa lo stesso.

### Come vedo tutto ciò che una persona ha detto o inviato?
Clic destro su di lui e scegli **Find their comments and gifts**. Search si apre su quella persona in ogni diretta salvata.

---

## 9. Numeri per gli host

Tutto qui è calcolato dalle dirette a cui l'app era connessa. Segui il tuo account per avere i tuoi numeri.

### Come vedo come vanno le mie dirette in generale?
Analytics → Host → **Scorecard**. Dà le conclusioni in frasi semplici, otto numeri chiave con la variazione recente rispetto a prima, un grafico diretta per diretta con nove misure tra cui scegliere, ogni diretta in una tabella, la fedeltà del pubblico e il tuo record di battle.

### Come vedo il report di una diretta?
Analytics → Host → **Broadcasts** → clicca la diretta; il suo report compare sotto. Oppure aprilo da Live → Past lives.

### Come vedo che regali ricevo?
Analytics → Gifters → **Gifts**: totali e valore, top gifter, tipi di regalo, regali più grandi, dimensioni dei regali, quando arrivano i regali, serie e segmenti dei gifter.

### Come vedo quale diretta o post ha portato follower?
Analytics → Audience → **Followers**. Ogni guadagno o perdita è attribuito all'ultima diretta o post che lo precede. L'elenco dei follower viene riletto circa una volta al giorno, quindi un cambiamento è noto solo entro quel tempo.

### Come vedo come sta andando un post?
Analytics → **Posts**. Scoreboard confronta ogni post con il tuo solito, e **Post by post** mostra la curva di un post. Visualizzazioni e mi piace sono campionati nel tempo, quindi le curve si costruiscono dal giorno in cui inizi.

### Come vedo quali ospiti aiutano?
Analytics → Audience → **Guests** confronta il tempo sullo schermo di ogni ospite con il resto della stessa diretta, e mostra il pubblico condiviso tra gli host che segui.

### Come trovo il mio momento migliore per andare in diretta?
Analytics → Host → **Best times**: una mappa di calore settimana per ora. Un'ora ha bisogno di almeno 10 minuti di diretta per contare.

### Come uso il co-pilot durante la mia diretta?
Premi **Co-pilot** in Analytics, oppure il pulsante a occhio nel lettore. Una piccola finestra resta in primo piano e mostra domande senza risposta, sostenitori che tornano, chi scrive per la prima volta e il tuo obiettivo. Clicca una domanda quando hai risposto. Imposta il tuo obiettivo in Settings → **Live co-pilot**.

### Come ricevo il riepilogo settimanale?
Premi **Weekly digest** in Analytics per farlo adesso. Viene fatto anche nel giorno e all'ora in Settings → **Weekly digest**, e il titolo può andare sul telefono.

---

## 10. Cercare

### Come trovo un commento, un regalo o una persona in qualsiasi diretta salvata?
Apri **Search**. Scrivi le parole, poi restringi:

1. per tipo: chat, regali, follow, ospiti o battle;
2. per account e per periodo;
3. per persona (**From**);
4. per dimensione del regalo (**Gifts from N diamonds**).

Fai doppio clic su un risultato per rivedere quel momento preciso. **Export CSV** salva i risultati.

### Come trovo i regali più grandi in tutte le mie dirette?
Search → **Gifts** → imposta **Gifts from 500 diamonds** (o qualsiasi dimensione).

### Come cerco ciò che l'app ha notato, non ciò che è stato detto?
Apri **Activity** e usa i suoi filtri e la casella di ricerca. Clic destro su una voce per **Replay this moment of the live**.

### Come salto subito a un account o a una pagina?
Premi **Ctrl+K** e scrivi. Trova account, spettatori, follower, pagine e azioni.

---

## 11. Post e storie

### Come salvo i nuovi post in automatico?
È attivo per impostazione predefinita: Settings → Posts → **Auto-download new posts** e **Auto-download stories**. Le storie spariscono dopo 24 ore, quindi ogni storia trovata viene salvata.

### Come salvo i post che esistevano prima che aggiungessi l'account?
Settings → Posts → **Download existing posts at first check**, prima di aggiungere l'account. Per un account già aggiunto, clic destro su un post qualsiasi e scegli **Download all not yet saved**.

### Come salvo o apro un post?
Clic destro su di esso per **Open**, **Save a copy to…**, **Show in folder**, **Download now**, **Open in browser tab** e **Copy link**.

### Come guardo un post dentro l'app?
Apri **Browse**, scegli l'account e clicca un video. Si riproduce nel pannello a destra.

### Dove sono i post salvati?
`Downloads\<username>` nella tua cartella dati, oppure nella scheda **Posts & stories** dell'account.

### Come è andato un post rispetto al mio solito?
Analytics → Posts → **Scoreboard** elenca ogni post con visualizzazioni, mi piace e tasso di mi piace, e le sue visualizzazioni dopo 1 ora, 24 ore e 7 giorni, ognuna segnata sopra, sotto o nella media. Il tuo solito è il valore centrale dei 20 altri post più recenti dell'account alla stessa età. Vedi [Post: scoreboard, crescita e momento migliore](user-guide.md#posts-scoreboard-growth-and-best-time).

### Perché un post mostra – invece delle visualizzazioni dopo 1 ora o 24 ore?
L'app annota le visualizzazioni di ogni post recente circa ogni ora e calcola il numero tra le due letture attorno a quel momento. Se non era in funzione allora, o il post era già vecchio quando hai aggiunto l'account, non c'è nessuna lettura abbastanza vicina, quindi mostra – e non tira a indovinare.

### Perché niente è segnato sopra o sotto?
Un post è confrontato con almeno 5 altri post che hanno una lettura alla stessa età. Finché l'account non ne ha così tanti, lo scoreboard mostra i numeri senza un verdetto. Cambia il 5 in Settings → Goals & reports → Analytics.

### Un post sta ancora crescendo o è finito?
Analytics → Posts → **Growth**. Un post è finito quando le sue ultime 24 ore di letture hanno aggiunto meno del 2% alle sue visualizzazioni. La vista mostra anche quanto ci hanno messo i post finiti a raggiungere il 95% delle visualizzazioni, e una curva per ciascuno dei post più nuovi.

### Cos'è l'avviso "post is taking off"?
Un post tra 1 ora e 3 giorni di età ha almeno 3 volte le visualizzazioni che i tuoi post hanno di solito alla stessa età. Ricevi l'avviso una sola volta per post, sul PC e sul telefono. Disattivalo, o disattivalo per un solo account, in Settings → Notifications → **A post is taking off**. Cambia il 3 in Settings → Goals & reports → Analytics → **Posts: taking off means**.

### Qual è il momento migliore per pubblicare?
Analytics → Posts → **Best time to post** confronta il giorno della settimana e l'ora di pubblicazione con le visualizzazioni a 24 ore. Un giorno o un'ora migliore viene indicato solo quando almeno due hanno 3 post ciascuno; prima dice "not enough posts yet". Mostra cosa è andato bene finora, non cosa lo ha causato.

---

## 12. Clip, reel ed esportazioni

### Come ritaglio una clip da una diretta?
Analytics → Host → Broadcasts → scegli la diretta → premi **Clip** accanto a un momento saliente. La diretta deve essere stata registrata. Imposta l'anticipo e la coda in Settings → Insights & clips.

### Le clip con didascalie usano quello che ho detto?
No. In un replay, **Clip with captions…** imprime la chat salvata di quel tratto, fino a dieci minuti. L'app non ha il riconoscimento vocale. Servono una registrazione e ffmpeg.

### Come faccio un reel dei momenti salienti?
Analytics → Host → Broadcasts → scegli la diretta → **Highlight reel**. Ritaglia i momenti migliori in un unico video verticale. Imposta la durata e le didascalie in Settings → Insights & clips.

### Cosa posso esportare da una diretta?
Analytics → Host → Broadcasts → **Export**: il report della diretta (HTML), un elenco di capitoli, i marcatori dei momenti salienti (CSV), i marcatori di DaVinci Resolve (EDL), la chat come sottotitoli (SRT) e chat e regali (CSV).

### Come esporto un elenco?
Clic destro su qualsiasi elenco o tabella dell'app e scegli **Export this list (CSV)**. Viene salvato l'intero elenco, comprese le righe dietro "Show more". **Copy this list** lo mette negli appunti, pronto da incollare in un foglio di calcolo. Anche le tabelle di Top gifters, Ranking, People e Whole live hanno un pulsante **Export**.

### Come esporto chat e regali di un replay?
In Replay, clic destro sull'elenco Chat o sull'elenco Gifts → **Export this list (CSV)**. Ogni riga ha il tempo dall'inizio della diretta, data e ora, chi, cosa e i diamanti. L'elenco Chat esporta ciò che il suo filtro e la sua ricerca stanno mostrando.

### Dove vanno le esportazioni?
La cartella `Exports` nella tua cartella dati. L'app apre la cartella quando un'esportazione finisce.

---

## 13. Muoversi nell'app

### Cosa fa il clic destro?
| Clic destro su | Ottieni |
|---|---|
| Un account | Watch, record, past lives, details, posts, followers, insights, gift analysis, profile, copy username, check now, pause |
| Una persona | View profile, open in web browser, copy username, Gifter profile, supporter history, i suoi commenti e regali, start watching |
| Una diretta passata | Replay, numeri, regali, persone, finestra propria, esportazioni, mostra la registrazione |
| Una registrazione | Riproduci con chat e regali, il tuo lettore video, mostra nella cartella, invia al telefono, keep for ever, elimina |
| Una voce di attività | Rivedi quel momento, regali e persone della diretta, apri il post o il file, più la persona e l'account |
| Un post o una registrazione | Apri, salva, scarica, mostra nella cartella |

### Cosa sono la freccia e i tre puntini a fine riga?
La freccia apre la riga: riproduce la registrazione, apre la diretta o salta a quel momento. Il doppio clic e Invio fanno lo stesso. I tre puntini aprono il menu della riga, lo stesso che apre il clic destro. Un solo clic seleziona soltanto la riga. Negli elenchi chat e regali di Replay un clic salta a quel momento.

### Quali sono le scorciatoie da tastiera?
| Tasti | Fa |
|---|---|
| Ctrl+K | Vai a qualsiasi cosa |
| Ctrl+1 to Ctrl+9 | Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings (il menu dall'alto) |
| Ctrl+0 | About |
| Ctrl+Shift+G | Logs (anche un pulsante nella pagina About) |
| F5 | Controlla subito ogni account |
| Ctrl+M | Segna questo momento in una diretta |
| Space, Left, Right | In Replay: avvia o metti in pausa, indietro o avanti di 10 secondi |
| Ctrl+W | Nascondi la finestra |
| Esc | Chiudi una finestra di Replay o di profilo |

### Cosa c'è nel menu dell'area di notifica?
Clic destro sull'icona per: apri l'app, chi è in diretta, post recenti, controlla tutto ora, metti in pausa il monitoraggio, non disturbare, apri i download, impostazioni, lingua ed esci.

### Un elenco si ferma a 100 persone. Come vedo le altre?
Premi **Show more** sotto l'elenco per i 100 successivi.

### Come ordino un elenco?
Clicca l'intestazione di una colonna. Clicca di nuovo per invertire, e una terza volta per l'ordine originale. Viene ordinato l'intero elenco, comprese le righe dietro "Show more".

### Come allargo una colonna o un pannello?
Trascina il bordo dell'intestazione di una colonna; fai doppio clic per adattarla. Trascina lo spazio tra due pannelli (l'elenco e ciò che apre) per ridimensionarli; l'app ricorda dove li hai lasciati.

### Come vedo cosa c'è dietro un numero?
Clic destro sulla riga → **Details**. Su una persona: ogni suo regalo, commento e follow nella diretta o nelle dirette mostrate. Su un tipo di regalo: chi lo ha inviato. Su una fascia di dimensione dei regali, un momento saliente o una battle: tutto ciò che contiene. Fai doppio clic su una riga in Details per riprodurre quel momento.

---

## 14. Spazio, pulizia e privacy

### Dove sono i miei file?
About → Locations elenca ogni cartella. La cartella dati predefinita è `%LOCALAPPDATA%\TTHostKit\Data`; cambiala in Settings → Storage. Le impostazioni stanno in `%APPDATA%\TTHostKit\settings.json`.

### Come libero spazio?
1. Apri About → **Manage data** (oppure Ctrl+K e scrivi "manage").
2. Spunta un tipo di dati e di' quanto vecchio può diventare. Puoi anche limitare lo spazio che occupano le registrazioni.
3. Leggi **Would be removed**, poi premi **Clean up now**.

I file vanno nel Cestino. I file temporanei, i log e le voci del database vengono cancellati definitivamente. I file in scrittura non vengono mai toccati.

### Come pulisco in automatico?
In **Manage data**, imposta le regole, premi **Save these rules** e attiva **Automatic clean-up**. È disattivata finché non la attivi, e rimuove solo ciò che dicono le tue regole salvate.

### Come pulisco un solo account?
In Manage data, scegli l'account sotto **Apply to**.

### Come cancello le chat salvate?
Apri l'account → **Chat logs**, selezionane una o più e premi Delete, oppure usa il menu per rimuovere quelle vecchie o tutte. Vanno nel Cestino. Rimuovere la chat di una diretta la toglie da Replay, Search e Analytics.

### Uno spettatore mi ha chiesto di rimuovere i suoi dati. Come faccio?
1. Clic destro su di lui in qualsiasi elenco (chat, gifter, sostenitori, follower, ospiti, risultati di ricerca), oppure premi i tre puntini sulla sua riga, e scegli **Erase this person's data…**.
2. Leggi cosa l'app conserva su di lui: le sue righe di chat e i regali, il suo posto negli elenchi degli ospiti e nelle classifiche, la sua voce nell'elenco dei follower, la tua nota su di lui con le versioni precedenti, la sua immagine salvata.
3. Premi **Erase**.

Viene cancellato definitivamente, non spostato nel Cestino. Le righe di tutti gli altri restano esattamente come erano. Se la finestra dice che una diretta è ancora in corso, cancella di nuovo dopo la fine di quella diretta: la chat di una diretta in corso non viene toccata.

**Do not store this person again** è spuntato per te. Con questo l'app lo esclude da ogni diretta, elenco e avviso successivo. Per riconoscerlo conserva un contrassegno cifrato del suo TikTok ID, non il suo nome. Continua a comparire nel lettore della diretta mentre una diretta è in corso; di questo non viene salvato nulla.

### Cosa resta quando cancello una persona?
1. Registrazioni, clip, schermate e card. Da un video o da un'immagine non si può togliere una sola persona; cancella il file se la mostra.
2. I file che hai esportato. La finestra ti dice quanti file in `Exports` la nominano.
3. Ciò che altre persone hanno scritto su di lei in chat.
4. I totali di una diretta, come i suoi diamanti e commenti. Sono semplici numeri.
5. Qualsiasi cosa già inviata: un report, un avviso su Discord o Telegram, un file creato per un altro PC.

Anche le copie del database in `Backups` vengono pulite: quelle giornaliere, e quelle tenute quando hai importato un file da un altro PC (con "before-import" o "replaced" nel nome).

Una persona viene trovata dal suo TikTok ID, quindi qualcun altro con lo stesso nome visualizzato non viene mai toccato. Un account che segui non viene cancellato in questo modo: [rimuovi l'account](#how-do-i-stop-watching-an-account) invece.

### Come memorizzo di nuovo una persona cancellata?
Clic destro su di lei (nel lettore di una diretta in cui è presente) e scegli **Store this person's data again…**. Ciò che è stato cancellato non torna.

### Cosa viene salvato per ogni diretta?
Ogni commento, regalo, follow e condivisione; i mi piace per persona; i cambi di ospiti; i punteggi di battle e giochi; la classifica di TikTok; il numero di spettatori nel tempo; e tutti quelli visti nella stanza. Le persone che entrano una a una non vengono salvate a meno che attivi Settings → Live → **Log viewer joins**.

### Qualcosa lascia il mio PC?
Solo queste cose:

1. richieste a TikTok;
2. il nome utente di una diretta a cui ci si collega, al servizio di firma (Euler Stream) che la libreria della chat usa per aprire la chat;
3. richieste a GitHub per i controlli degli aggiornamenti, e al Python package index quando l'app o i suoi strumenti di download si aggiornano;
4. gli avvisi che scegli di inviare a ntfy;
5. gli avvisi che scegli di inviare al tuo canale Discord o alla tua chat Telegram. Entrambi sono disattivati finché non li configuri.

Non c'è telemetria. L'app per il telefono è servita dal tuo PC alla tua rete e non invia nulla a internet. Un report, una lista di ringraziamenti o un file per un altro PC esce solo quando lo invii tu. La [pagina sulla privacy](https://tthostkit.github.io/privacy.html) ha la dichiarazione completa.

### Come sposto tutto su un nuovo PC?
Settings → Storage → Move to another PC. Crea un file sul vecchio PC, copialo, importalo sul nuovo e riavvia. Copia una volta sola; non è una sincronizzazione.

### L'importazione si fonde con ciò che c'è sul PC?
No. Sostituisce account, dirette, post, attività e persone presenti, dopo aver tenuto una copia del vecchio database in Backups. Registrazioni, file di chat e post già presenti non vengono mai cancellati né sovrascritti.

### Cosa c'è nel file che sposto, ed è privato?
Il database, le tue impostazioni, le immagini degli account seguiti e ciò che hai spuntato: chat, post, registrazioni. È un normale file zip senza password, e contiene nomi, commenti e regali di altre persone e le tue note sugli spettatori. Tienilo privato e cancellalo dopo lo spostamento. La tua chiave di abbinamento del telefono, le impostazioni dell'app per il telefono e l'elenco delle persone che possono collegarsi non ci sono mai dentro; le chiavi degli avvisi solo se le spunti. Importare un file lascia gli abbinamenti del telefono di quel PC com'erano.

---

## 15. Aggiornamenti

### Come aggiorno l'app?
About → **Check for updates**, poi **Install update**. I tuoi dati e le tue impostazioni restano. L'app può anche controllare da sola: Settings → Updates.

### Come so che un aggiornamento è quello vero?
L'app lo controlla per te. L'elenco dei checksum di ogni versione è firmato con la chiave del progetto; l'app rifiuta un aggiornamento il cui elenco non è firmato con essa, poi controlla il download rispetto all'elenco. Se uno dei due controlli fallisce, non viene installato nulla. Questo vale dalla versione 2.2.0: le versioni più vecchie controllano solo il checksum. Il file di installazione che scarichi tu non è controllato da nulla; puoi confrontarlo a mano con `SHA256SUMS.txt`. Vedi [Aggiornamento](updating.md).

### Come aggiorno gli strumenti di download?
About → **Update download tools**. Questo risolve la maggior parte dei problemi che compaiono dopo che TikTok cambia il suo sito.

### Ho installato dal Microsoft Store. Come si aggiorna?
Dallo Store, come qualsiasi app dello Store. Nella copia dello Store il controllo degli aggiornamenti dell'app e gli aggiornamenti degli strumenti di download (yt-dlp, gallery-dl) sono disattivati, e About dice **Updates come from the Microsoft Store**: le regole dello Store non permettono a un'app di scaricare nuovo codice, e i file di un'app dello Store non si possono modificare. I nuovi strumenti di download arrivano con ogni aggiornamento dello Store.

### Posso passare dalla copia dello Store a quella di questo sito?
Sì. Entrambe tengono impostazioni, registrazioni e statistiche nelle stesse cartelle, quindi ognuna trova ciò che ha salvato l'altra. Rimuovere la copia dello Store non le cancella. La copia dello Store è firmata da Microsoft, quindi Windows non mostra nessun avviso blu quando la installi.

### Come vedo cosa è cambiato?
Leggi il [changelog](../CHANGELOG.md) oppure la [pagina delle versioni](https://github.com/tthostkit/tthostkit/releases).

---

## 16. Quando qualcosa non va

### Come controllo che tutto funzioni?
About → **Test with TikTok**. Controlla ogni account, si collega a una diretta se ce n'è una in corso e registra per un breve tempo. Serve che TikTok sia raggiungibile.

### La barra laterale dice Offline. Cosa faccio?
TikTok non è raggiungibile. Collega la VPN o controlla il proxy. L'app riprova da sola e continua quando TikTok risponde.

### Dice che TikTok sta limitando i controlli. Cosa significa?
Per ora TikTok risponde senza dati, di solito perché dalla tua connessione sono arrivate troppe richieste. L'app mette a riposo quei controlli, più a lungo ogni volta, e riprova da sola. Dirette, chat e registrazione di solito continuano a funzionare. Allungare i tempi di controllo in Settings → Monitoring aiuta.

### Un ospite compare come un numero. Perché?
TikTok invia gli ospiti come id utente. Il nome si compila quando scrivono in chat, mettono mi piace o compaiono in classifica, e viene ricordato per le dirette successive.

### Dove vedo cosa sta facendo l'app?
About → **Open logs**, oppure **Ctrl+Shift+G** da qualsiasi punto. I file sono in `Logs` nella tua cartella dati; **Open log folder** in About la apre.

### Come reimposto le mie impostazioni?
Chiudi l'app, rinomina `%APPDATA%\TTHostKit\settings.json` e riavvia l'app. I tuoi dati non vengono toccati.

### Dove segnalo un problema?
[Apri una segnalazione](https://github.com/tthostkit/tthostkit/issues/new/choose) con la versione da About, cosa hai fatto, cosa è successo e le ultime righe del log. Togli i nomi utente che non vuoi rendere pubblici. Altre soluzioni sono in [Risoluzione dei problemi](troubleshooting.md).

---

## 17. Sull'app

### Può seguire gli account privati?
No. Un account privato viene segnalato come privato, e di esso non si può leggere nulla.

### La cifra in denaro è esatta?
No. Moltiplica i diamanti per il valore che imposti, come stima. Il pagamento di TikTok a un creator è diverso.

### I numeri coprono un'intera diretta?
Coprono ciò che l'app ha visto mentre era connessa. Tutto ciò che è prima del suo ingresso, o mentre era disconnessa, manca.

### È affiliata a TikTok?
No. È uno strumento indipendente. Usalo con responsabilità, e rispetta i diritti e la privacy dei creator.

---

## 18. Catturare e condividere

### Come faccio una schermata dell'app?
Premi **Ctrl+Shift+S** in qualsiasi finestra dell'app, oppure clicca **Capture** in fondo alla barra laterale → **Screenshot**. La finestra in primo piano viene salvata come PNG in `Screenshots/<account>` e copiata negli appunti.

### Come registro l'app con l'audio?
Premi **Ctrl+Shift+R**, oppure Capture → **Record**. Un piccolo badge rosso con un timer e un pulsante di stop compare sopra la barra del titolo; non è nella registrazione. Premi di nuovo la scorciatoia o il pulsante di stop per finire. L'MP4 è salvato accanto alle schermate. L'audio è ciò che il PC sta riproducendo; disattivalo con Capture → **Record sound**.

### Come registro nel formato di TikTok?
Capture → **Recording shape** → 9:16. Per un'immagine che riempia il fotogramma, attiva prima **Presentation mode**.

### Cos'è la modalità presentazione?
Capture → **Presentation mode**, oppure **Ctrl+Shift+P**. La barra laterale sparisce, il testo diventa più grande e la finestra diventa 9:16, quindi una registrazione ha già il formato di TikTok ed è leggibile su un telefono. **Esc** la chiude.

### Come catturo un solo pannello?
Clic destro su qualsiasi tabella (Top gifters, un grafico, la scorecard) → **Save as image** o **Record this**. Nient'altro sullo schermo finisce nel risultato.

### Come faccio una card di ringraziamento per i miei top gifter?
Analytics → Host → Broadcasts → scegli la diretta → **Export** → **Share card** → **Top gifters card**. L'immagine viene salvata, mostrata in anteprima e copiata negli appunti insieme a una didascalia già scritta. I gifter compaiono con le loro foto profilo.

### Quali altre card ci sono?
**Battle result**, **Live recap** e **Milestone** (un traguardo di follower, o un nuovo record di picco di spettatori). **Animated card** crea brevi video: una gara di classifica, un conteggio crescente dei diamanti e un replay del punteggio di una battle.

### Come ottengo tutto per un post in un colpo solo?
Export → **End-of-live pack**. Una cartella con la card del riepilogo, la card dei top gifter, le didascalie e, se la diretta è stata registrata, il reel dei momenti salienti.

### Come cambio la dimensione delle card?
Settings → Capture → **Card size**: 9:16 per TikTok, Reels e Shorts, 1:1 per un post nel feed, 16:9 per YouTube.

### Come metto i miei colori e il mio credito su tutto?
Settings → Capture → **Brand kit**: due colori, il credito del tuo editor e gli hashtag per le didascalie. Ogni account può avere il suo (Accounts → l'account → le sue impostazioni). Schermate, immagini dei pannelli e registrazioni di quell'host ricevono una sottile striscia con la foto dell'host, il nome utente e il tuo credito.

### Cos'è la guida della zona sicura di TikTok?
Segna dove stanno i pulsanti e la didascalia di TikTok su un video verticale. Attivala dal menu Capture o in un'anteprima di card. È solo una guida e non finisce mai in un file salvato. Le zone sono approssimative: TikTok non pubblica cifre esatte.

### Come salvo il momento appena accaduto in una diretta?
Premi **Ctrl+Shift+L** (Capture → **Save the last 30 seconds**). Ritaglia gli ultimi 30 secondi dalla registrazione già in corso in `Clips/<account>`. La diretta deve essere in registrazione; l'app lo dice quando non lo è. La durata è in Settings → Capture.

### Da dove vengono le immagini dei gifter?
L'app salva l'immagine di ogni gifter quando arriva il suo regalo. Per le dirette salvate prima della versione 1.9.0 prova il link di TikTok di allora; quei link scadono dopo pochi giorni, quindi i gifter più vecchi possono mostrare un'iniziale.

---

## 19. Statistiche e report

### Com'è organizzata la pagina Analytics?
Sei prospettive in alto: **Overview**, **Host**, **Posts**, **Gifters**, **Audience** e **Reports**, ognuna con le sue viste sotto. Ogni vista ha la stessa forma: la domanda, la risposta in una o due frasi, i numeri principali, un grafico, poi le tabelle.

### Da dove comincio in Analytics?
Scegli una prospettiva. Si apre su un **Summary**: le risposte principali di quella prospettiva, un grafico, e ogni vista elencata con ciò che dice. Premi **See more** o **Open** per leggere una vista per intero.

### Alcuni pulsanti di Analytics mancano in una finestra piccola. Dove sono finiti?
In **More** alla fine della barra (confronto, il valore di un diamante, Goal), le schede in **More views** alla fine della riga delle schede, e le prospettive in **More lenses**. Non viene rimosso nulla: allarga la finestra e tornano nella riga.

### Come guardo un periodo, o ne confronto due?
Scegli il periodo accanto alle prospettive (tutto il tempo, gli ultimi 7, 30 o 90 giorni, questo mese, il mese scorso, quest'anno, oppure **Custom dates…** per due date qualsiasi). **Compared with the period before** aggiunge la variazione di ogni numero rispetto al periodo appena precedente. Ogni vista della pagina segue entrambi.

### Come vedo i regali in un periodo, per un account o per tutti?
Analytics → Gifters → **Over time**. Scegli il periodo sulla barra. Ottieni diamanti, valore, regali e gifter per giorno, settimana o mese (**Steps** cambia il taglio), il top gifter di ogni intervallo, e chi ha regalato nel periodo. **All accounts together** somma ogni account, e le due tabelle in fondo affiancano ogni account che hai aggiunto. Conta i regali che l'app ha visto mentre era connessa a ogni diretta.

### Come imposto quanto vale un diamante?
Clicca il pulsante del valore del diamante sulla barra di Analytics (in una finestra stretta è sotto **More**). Imposta il valore e il simbolo della valuta, per ogni account o solo per quello mostrato. Gli stessi due sono in Settings → Insights & clips. Ogni cifra in denaro dell'app li usa. È una stima: il vero pagamento di TikTok varia.

### Come imposto un obiettivo mensile?
Analytics → **Goal**. Imposta diamanti e nuovi follower per il mese. Overview → **Goals** mostra poi a che punto sei, dove finirà il mese a questo ritmo e quante dirette in più servono.

### Chi dovrei cercare di riconquistare?
Analytics → Gifters → **Win back**: gifter abituali che hanno perso le ultime tre dirette o più, in ordine di quanto regalavano. **Lifecycle** mostra quanto restano i gifter e quando tendono a smettere.

### Quando arrivano i regali, e quanto valgono le battle?
Gifters → **Gift timing** mostra la parte migliore di una diretta e quanto è arrivato durante le battle o con un ospite sullo schermo. Host → **Battles** confronta i diamanti al minuto dentro e fuori dalle battle, per avversario, ed elenca i gifter che regalano solo nelle battle.

### Il mio pubblico cresce o se ne va?
Audience → **Loyalty**: delle persone viste per la prima volta in una settimana, quante sono tornate nelle settimane dopo. **Funnel** mostra quanti spettatori scrivono in chat, seguono e regalano. **New followers** mostra quante persone che hanno seguito sono tornate.

### Cosa dovrei ripetere, e quanto dovrei restare in diretta?
Host → **What to repeat** mette in classifica le tue dirette per giorno, ora del giorno, durata e se c'era una battle o un ospite. **Length** mostra dove i diamanti al minuto calano.

### Di cosa parla la gente in chat?
Host → **Chat topics**: le parole più usate (da almeno due persone) e le domande fatte, con ciò che sale rispetto al periodo precedente.

### Come confronto più host?
Reports → **Hosts side by side**: una riga per ogni host seguito con le stesse misure, ognuno con il suo valore del diamante.

### Come ottengo un report da inviare?
Per un periodo: Reports → **Make the report** apre un report di una pagina per l'account e il periodo sulla barra; **Save as PDF** lo salva come PDF. Un report mensile viene fatto anche da solo a inizio mese (Settings → Goals & reports). Per una sola diretta, vedi [Come invio all'host un report di una diretta?](#how-do-i-send-the-host-a-report-of-one-live)

### Cosa sono gli avvisi sulle dirette insolite?
Dopo una diretta l'app ti dice se è stata un record, molto sotto il tuo solito, o se ha riportato un top gifter dopo una pausa. Scegli quali ricevere in Settings → Notifications.

### Fin dove arrivano questi dati, e cosa non coprono?
Coprono ogni diretta salvata nel periodo. I numeri coprono solo ciò che l'app ha visto mentre era connessa. Loyalty e New followers hanno bisogno di dirette in almeno due settimane diverse prima di dire qualcosa.

### Come ringrazio chi ha regalato nella mia ultima diretta?
Analytics → Gifters → **Thank-you list**. Elenca i migliori donatori, chi ha regalato per la prima volta, chi è tornato e i nuovi follower della diretta più recente, con tre pulsanti **Copy**: un breve testo per una didascalia, uno più lungo per un commento fissato e i soli @handle. Anche **Supporters to thank** nella Dashboard ha una copia rapida. L'app non pubblica nulla; lo incolli tu.

### Quanto ho guadagnato ogni mese?
Analytics → Reports → **Income by month**: dirette, ore, diamanti e il loro valore stimato per ogni mese, con la quota della piattaforma e la commissione dell'agenzia se il netto è attivato. Salvalo come foglio di calcolo o come pagina da stampare. È una stima dai regali che l'app ha visto, non il pagamento di TikTok; l'ultima colonna conta le dirette che l'app ha visto solo in parte.

### Posso portare i miei numeri da TikTok Studio?
Sì, da un file. Scarica un CSV o XLSX dalle pagine di analisi di TikTok Studio, poi Analytics → Audience → From TikTok Studio → **Import from TikTok Studio…**. Controlla l'anteprima: l'app è stata scritta senza un esempio dei file di TikTok, quindi mostra ogni colonna e chiede cos'è ciascuna prima di salvare qualsiasi cosa. I numeri importati sono segnati come importati, e **Remove imported numbers…** li toglie di nuovo. Vedi la [guida](user-guide.md#numbers-from-tiktok-studio).

---

## 20. Aiuti per la diretta e strumenti per gli host

### Perché i follower di un account non si sincronizzano, e come vedo cosa sta facendo?
Apri l'account → Followers. La riga sotto il conteggio dice cosa sta succedendo: lettura in corso (con un indicatore, un conteggio che sale e una barra di avanzamento), quando è prevista la prossima lettura, o perché sta aspettando (TikTok non è raggiungibile, TikTok sta limitando le letture degli elenchi, il monitoraggio è in pausa, l'elenco è disattivato o privato). Gli elenchi vengono riletti una volta al giorno per impostazione predefinita; **Sync** legge adesso. La barra laterale e l'intestazione dell'account mostrano lo stesso mentre un controllo è in corso.

### Come vengo avvisato quando la stanza si svuota?
Il pannello **Alerts** del co-pilot avvisa quando gli spettatori o il ritmo della chat calano di una certa quota in un certo tempo. Settings → Live helpers → Drop alerts imposta la quota, il tempo, il periodo di silenzio dopo un avviso, e se tenere d'occhio gli spettatori, la chat o entrambi.

### Come so quando arriva un grande sostenitore?
Il co-pilot lo dice una volta quando qualcuno dei segmenti che hai scelto entra o scrive per la prima volta, con un suono facoltativo. Settings → Live helpers → Supporter arrives. TikTok non invia ogni ingresso in una stanza grande, quindi un arrivo può comparire al suo primo commento o regalo.

### Cos'è la riga sotto la barra della battle?
Il distacco, quanto velocemente segna ciascun lato e cosa ti serve al minuto per pareggiare. I secondi finali sono evidenziati. Settings → Live helpers → Battles imposta la durata di quella finestra.

### Cosa ottengo dopo ogni diretta?
Un riepilogo: i momenti migliori, i maggiori cali di spettatori, chiunque di nuovo tra i tuoi top gifter e fino a cinque suggerimenti. È salvato in Exports e compare in Activity. Settings → Live helpers → After a live.

### Come metto una barra obiettivo, una classifica o i regali recenti in OBS?
Settings → Live helpers → **Overlays for OBS**, poi riavvia l'app. Apri `http://127.0.0.1:8765/` per gli indirizzi (barra obiettivo, classifica, regali recenti, sondaggio e vincitore) e aggiungine uno come sorgente Browser. Funzionano solo su questo PC e usano i tuoi colori del marchio.

### Come vedo cosa mi resta dopo la piattaforma e la mia agenzia?
Settings → Goals & reports → Take-home: imposta la quota della piattaforma e la commissione dell'agenzia. Analytics → Overview mostra poi il netto accanto al valore stimato.

### L'obiettivo della diretta può salire da solo?
Sì. Settings → Goals & reports → "Raise the live goal when it is reached", con il passo e un limite facoltativo.

### Come scrivo a un sostenitore che è diventato silenzioso?
Clic destro su di lui → **Copy a message for them**. Il tuo modello viene compilato e copiato; incollalo dove vuoi inviarlo. L'app non invia nulla.

### I post spingono la diretta successiva, e quale distanza funziona meglio?
Analytics → Posts → **Posts and lives** confronta la diretta dopo ogni post con il tuo solito, e mostra quale distanza tra la pubblicazione e l'andare in diretta è andata meglio, con quanti post lo sostengono.

### Come mi confronto con un altro host?
Analytics → Reports → **Rival**. Scegli il rivale in Settings → Goals & reports, oppure lascialo vuoto per l'host seguito con cui condividi più spettatori. Elenca anche i suoi gifter che non sono mai stati visti nelle tue dirette.

### Cos'è la previsione?
Analytics → Overview → **Forecast** stima i diamanti per le ore in cui prevedi di andare in diretta, dalle tue dirette recenti, con un intervallo probabile. È una stima, non una promessa.

### Come nascondo lo spam e segnalo parole nel co-pilot?
Settings → Live helpers → Spam and warn words. Un messaggio ripetuto troppo spesso viene tenuto fuori dagli elenchi. "My warn words" è il tuo elenco; non dice nulla sulle regole di TikTok.

### Cos'è la vista moderatore?
Il co-pilot senza cifre in denaro, per chi aiuta nella stanza. Puoi anche scegliere quali pannelli mostra.

### L'app può leggere i regali ad alta voce mentre sono in diretta?
Sì, finché il co-pilot è aperto per quella diretta. Clicca il pulsante dell'altoparlante nel co-pilot. Scegli cosa viene letto e il regalo più piccolo che merita una riga. Si sente solo sul tuo PC; nulla viene inviato alla diretta. Chiudi il co-pilot e si ferma. Un PC senza voce installata riproduce invece brevi suoni.

### Come faccio un giveaway equo?
Co-pilot → Giveaway. Imposta la regola, leggila ad alta voce e premi Draw. Il vincitore è scelto dalla fonte casuale sicura del computer. "Copy proof" dà l'ora, la regola, quanti hanno partecipato e il vincitore. Una nuova estrazione viene registrata come nuova estrazione.

### L'app può pubblicare un sondaggio o un vincitore in chat?
No. L'app legge soltanto una diretta. La scheda Poll mostra una riga da dire ad alta voce, poi conta un voto per persona dalla chat, finché il co-pilot resta aperto con il sondaggio in corso.

### Come vengo avvisato prima di una diretta pianificata?
Menu del co-pilot → **Before you go live…**, oppure il pulsante **Before you go live** nella pagina Live dell'account → Weekly plan. Aggiungi i tuoi orari. L'avviso arriva 15 minuti prima; cambialo accanto a "Remind me". Arriva solo mentre l'app è in esecuzione.

### Altri strumenti possono reagire ai regali grandi?
Settings → Live helpers → Gift-tier triggers. Una riga viene scritta in `Triggers/events.jsonl` nella cartella dati quando un regalo raggiunge un livello, e inviata a `/api/events` quando gli overlay sono attivi. Solo su questo PC.

---

## 21. Lavorare in team

### Come faccio usare l'app per il telefono a un aiutante?
Settings → Phone app → **People who can connect**. Scrivi il suo nome, scegli **Full access** o **View only**, e premi **Add a person**. Vengono mostrati una volta un link e un codice: lui inquadra il codice, oppure gli mandi il link. Deve essere sulla stessa rete del PC. Non dare a nessuno il tuo codice. Vedi [Condividila con gli aiutanti](phone.md#share-it-with-helpers-a-link-for-each-person).

### Cosa può vedere un aiutante in sola visualizzazione?
Tutto ciò che vede una persona con accesso completo: dirette, chat, regali, sostenitori, registrazioni, statistiche e note di passaggio. View only limita ciò che una persona può cambiare, non ciò che può vedere. Non può mettere in pausa, registrare, aggiungere un account o, a meno che tu lo permetta, scrivere note.

### Chi può leggere le mie note sugli spettatori?
Solo tu, sul PC, finché non attivi Settings → Phone app → **Show notes about viewers in the phone app**. È disattivato per impostazione predefinita. Una volta attivo, tutti gli abbinati all'app per il telefono possono leggerle, e chi ha accesso completo può scriverle. Le note di passaggio su un account sono diverse: tutti gli abbinati possono sempre leggerle.

### Come fermo un aiutante?
Settings → Phone app → People who can connect → il cestino accanto al suo nome. Il suo link smette di funzionare e un telefono che ha aperto viene scollegato in pochi secondi. Nessun altro è toccato. **New link** gli dà un link nuovo e chiude quello vecchio.

### Come invio all'host un report di una diretta?
Apri la diretta passata e premi **Report** (oppure Analytics → Host → Broadcasts → Export → **Report to send to the host…**). Save HTML dà un file che si apre in qualsiasi browser e si stampa in PDF; Copy text dà lo stesso per un'app di chat. Nomina gli spettatori e i loro regali, quindi invialo solo a chi deve vederlo.

### Gli avvisi possono andare al Discord o al Telegram del mio team?
Sì, con il tuo webhook Discord o il tuo bot Telegram: Settings → Notifications → Alerts for a team. Incolla il link di un webhook Discord, oppure il token di un bot Telegram e l'ID della chat, attivalo e invia un test. Scegli quali avvisi vanno lì nella tabella Events.

### Cosa invia un avviso Discord o Telegram, e chi lo vede?
Solo il testo degli avvisi che hai spuntato: l'account, cosa è successo e a volte il nome o le parole di uno spettatore. Va a Discord o Telegram, e chiunque sia in quel canale o in quella chat può leggerlo. Non viene inviato nulla mentre il canale è disattivato.

### Il link del mio webhook Discord o il token del bot Telegram è al sicuro nell'app?
È conservato nel file delle impostazioni su questo PC, digitato nascosto e mai scritto nel log. L'app lo invia solo agli indirizzi di Discord e Telegram. Trattalo come una password; se trapela, elimina il webhook o revoca il token.

### Su cosa dovrebbe accordarsi un team?
Chi può vedere i nomi e i regali degli spettatori, dove vengono inviati report e avvisi, e chi cancella i file dopo l'uso. Un breve elenco è in [Privacy quando lo usa un team](phone.md#part-3-privacy-when-a-team-uses-it).
