# Guida utente

Ogni pagina di TT HostKit, dall'alto in basso del menu. Per risposte passo per passo ("come faccio…?") vedi le [FAQ](faq.md).

## Indice

1. [Orientarsi](#getting-around)
2. [Dashboard](#dashboard)
3. [Live](#live)
4. [Browse](#browse)
5. [Accounts](#accounts)
6. [Recordings](#recordings)
7. [Activity](#activity)
8. [Analytics](#analytics)
9. [Il co-pilot della live e gli strumenti per una live](#the-live-co-pilot-and-tools-for-a-live)
10. [Search](#search)
11. [Catturare e condividere](#capture-and-share)
12. [Settings](#settings)
13. [L'app per il telefono](#the-phone-app)
14. [Lavorare in team](#working-with-a-team)
15. [About e Logs](#about-and-logs)
16. [Gestione dei dati](#data-management)
17. [Icona nella barra di sistema](#tray-icon)
18. [Scorciatoie da tastiera](#keyboard-shortcuts)
19. [Accedere a TikTok (facoltativo)](#signing-in-to-tiktok-optional)
20. [Cosa coprono e cosa non coprono i numeri](#what-the-numbers-do-and-do-not-cover)
21. [I dati di altre persone](#other-peoples-data)

## Orientarsi

### Il menu

Il menu a sinistra ha due gruppi. **Monitor**: Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search. **App**: Settings e About. Sopra, **Jump to…** trova qualsiasi cosa mentre scrivi.

In fondo alla barra laterale una scheda dice cosa sta facendo l'app (Watching, Someone is live, Recording, Paused, Offline o Do not disturb) e quanti account sono in diretta e in registrazione. Sotto ci sono quattro pulsanti:

| Pulsante | Cosa fa |
|---|---|
| **Pause** / **Resume** | Ferma e riavvia ogni controllo |
| **Capture** | Apre il menu Capture: screenshot, registrazione, modalità presentazione |
| **Quiet** | Non disturbare: i controlli continuano, gli avvisi si fermano |
| **Light** / **Dark** | Cambia il tema |

La puntina in alto nella barra laterale la tiene aperta oppure la lascia ridurre alle sole icone; ridotta, si apre scorrendo quando ci passi sopra il puntatore.

Puoi togliere dal menu le parti che non usi mai: vedi [Show these areas](#show-these-areas).

**Menu a sinistra o a destra.** Il pulsante accanto alla puntina in alto nel menu lo sposta dall'altra parte. La stessa scelta è Settings → General → **Sidebar side**: Left, Right oppure Follow the language (a destra per arabo e urdu, a sinistra per tutte le altre lingue). Si sposta subito, senza riavvio.

### Back e Forward

*Modificato nella 2.3.1 (5 dicembre 2026): la fila delle pagine precedenti non c'è più; un clic destro su **Back** mostra le pagine recenti. Quando è scelto un solo account, l'inizio della barra lo dice ("Showing @… only") con **Show all accounts**. L'impostazione della barra Back e Forward ora nasconde solo Back e Forward: l'interruttore dell'account resta sempre.*

Una barra in cima a ogni pagina mostra da dove vieni: le ultime pagine, poi la pagina attuale in grassetto. Clicca una pagina precedente per tornarci subito. **Back** e la freccia avanti sono in alto a destra. Ogni pagina torna come l'avevi lasciata: lo stesso account, la stessa scheda e lo stesso punto della pagina. **Alt+Left** e **Alt+Right**, e i pulsanti laterali indietro e avanti del mouse, fanno lo stesso (in Browse quei pulsanti vanno indietro e avanti nella pagina web). Settings → General → **Back and Forward bar** nasconde la barra; i tasti e i pulsanti del mouse funzionano comunque.

### Un account, o tutti

*Modificato il 5 dicembre 2026, dopo la 2.3.0: Activity, Recordings, Search e Analytics non hanno più una propria casella dell'account; l'interruttore in alto è l'unico. Finché indica All accounts, Analytics mostra accanto al titolo il nome dell'account che sta mostrando.*

L'**interruttore dell'account** in cima a ogni pagina, accanto a Back, dice di chi mostra i numeri l'app: **All accounts**, oppure un solo account. Sceglierne uno fa sì che ogni pagina lo segua: le schede e i contatori della Dashboard, Activity, Recordings, Search, l'elenco della pagina Live e Analytics. L'interruttore è evidenziato mentre è scelto un account, e la **✕** accanto torna a tutti gli account. Scegliere un account nella casella account di Activity, Recordings, Search o Analytics imposta anche l'interruttore. La pagina Accounts mantiene l'elenco completo e mostra l'account scelto. Gli avvisi arrivano comunque per ogni account. La scelta viene ricordata alla chiusura dell'app.

### Quattro abitudini che valgono ovunque

1. **La freccia e i tre puntini.** In una tabella, ogni riga ha in fondo una freccia che la apre e tre puntini che aprono il suo menu. Anche il doppio clic e Invio la aprono. Un solo clic seleziona soltanto la riga.
2. **Clic destro.** Ogni account, persona, live passata e voce di Activity ha un menu con tutti i modi per accedervi. È lo stesso menu che aprono i tre puntini.
3. **Ctrl+K.** "Jump to…" trova mentre scrivi qualsiasi account, spettatore, follower, pagina o azione.
4. **Passaggio del mouse.** Ogni pulsante e impostazione ha un suggerimento di una riga.

![Vai a qualsiasi cosa](images/dark_jump.png)

### Elenchi e tabelle

Gli elenchi lunghi mostrano 100 righe alla volta, con **Show more** sotto. Le pagine si riadattano a una finestra piccola: le file di pulsanti vanno a capo e i pannelli affiancati si impilano.

**Le persone hanno la loro foto** accanto al nome in ogni tabella, o la loro iniziale quando non è stata salvata alcuna foto. Le parole che classificano una riga, come "regular", "rising", "finished" o "above", sono disegnate come piccole etichette colorate. Un trattino (–) significa che l'app non ha un numero, non zero.

**Esporta qualsiasi elenco.** Fai clic destro su un elenco o una tabella e scegli **Export this list (CSV)** o **Copy this list**. Viene salvato l'elenco intero, non solo le righe visibili, nella cartella `Exports`. Molti elenchi hanno anche un pulsante **Export**.

**Il colore dice come sta un numero.** Una cifra che porta un giudizio è disegnata nel suo colore, e la parola resta sempre accanto: verde per sopra il solito, un aumento ("+12%") o un post che decolla, rosso per sotto il solito o un calo ("−8%"). Anche le schede numeriche della Dashboard e di Analytics hanno il bordo e il numero colorati: nella Dashboard, rosso quando un account è in diretta o un account non può essere controllato, ambra quando qualcos'altro richiede attenzione, verde quando tutto va bene e sono state fatte registrazioni; in Analytics, verde o rosso in base alla variazione rispetto al periodo precedente.

**Solo righe intere.** Una riga che non entra intera al bordo superiore o inferiore di una tabella o di un elenco non viene disegnata finché non entra, e la rotellina del mouse si ferma sul bordo di una riga. Una tabella più larga del suo pannello scorre di lato, e puntare una cella con il testo tagliato mostra il testo intero.

**Ordina e ridimensiona.** Clicca l'intestazione di una colonna per ordinare l'intero elenco (di nuovo per invertire, una terza volta per annullare). Trascina il bordo di un'intestazione per ridimensionare una colonna, e lo spazio tra due pannelli per ridimensionarli. L'app ricorda dove hai lasciato un divisore.

**Dettagli.** Clic destro su una riga → **Details** per vedere cosa c'è dietro i suoi numeri: i regali e i commenti di una persona, chi ha mandato un regalo, cosa è successo in un momento saliente, com'è andata una battle.

![Details: i regali di una persona in una live](images/dark_details.png)

### Account fissati

Apri un account e premi **Pin**, oppure fai clic destro su di esso ovunque → **Pin to the top of every list**. Un account fissato viene per primo in ogni elenco di account dell'app, con una piccola puntina accanto al nome. Fissa quanti ne vuoi; **Unpin** dagli stessi punti.

## Dashboard
![Dashboard](images/dark_dashboard.png)

La tua schermata iniziale. Ti saluta e in alto a destra ha **Customise**, **Add account** e **Check all**.

*Modificato nella 2.3.1 (5 dicembre 2026): **Needs attention** indica **All good** quando nulla richiede attenzione, e un clic su **Live right now**, **Recorded** o **New posts** apre Live, Recordings o Activity. **Check all** ora è un pulsante normale.*

**Quattro contatori** vengono per primi: in diretta adesso, registrate in 7 giorni, nuovi post in 7 giorni e quante cose richiedono la tua attenzione. Punta **Needs attention** per leggere quali sono.

Sotto di essi la pagina è un insieme di sezioni. Una sezione c'è solo quando ha qualcosa da mostrare.

| Sezione | Cosa mostra |
|---|---|
| **Live now** | Tutti quelli in diretta, ognuno con un pulsante **Watch**. Clic destro su una riga per il menu dell'account. |
| **Recorded and missed** | Le registrazioni più recenti con durata e dimensione; cliccane una per riprodurla con la sua chat. Sotto, ogni live degli ultimi 7 giorni che non è stata registrata, con il motivo. |
| **Last live against usual** | Per ogni account, i diamanti, il picco di spettatori e la durata della sua ultima live conclusa, segnati come sopra, sotto o nella norma. Clicca una riga per aprire quella live. |
| **This week** | I diamanti, e il netto incassato se l'hai attivato, per gli account che hanno ricevuto regali negli ultimi 7 giorni. |
| **Supporters to thank** | I principali donatori delle ultime live. **Copy thank-you list** copia i nomi come testo semplice. |
| **Space left** | Spazio libero sul disco che contiene i tuoi dati, con un avviso prima che la registrazione si fermi, e un pulsante **Manage data**. |
| **Follower trend** | Un grafico per un account su 24 ore, 7 giorni, 30 giorni o sempre. |
| **Recent activity** | Gli ultimi eventi. Clic destro su uno per rivedere il momento o aprire l'account; **View all** apre Activity. |

Il "solito" è il valore centrale delle dieci live precedenti di quell'account. Una live conta come sopra o sotto quando supera o scende sotto il solito del 40% o più, e con meno di tre live precedenti la sezione dice che non ce ne sono ancora abbastanza.

**Customise** nasconde le sezioni e ne cambia l'ordine: togli la spunta per nasconderne una, trascina oppure usa **Move up** e **Move down**. **Reset** in quella finestra riporta tutto com'era. La Home dell'app per il telefono mostra le stesse sezioni nello stesso ordine.

## Live
![Live](images/dark_live.png)

Due compiti in una pagina: guardare chi è in diretta adesso e rivedere le live passate.

### L'elenco a sinistra
Ogni account che osservi. **Live now** viene per primo, con da quanto tempo sono in diretta, quanti li guardano e un segno REC durante la registrazione. **Offline** segue, con quando ognuno è stato in diretta l'ultima volta e quante delle sue live sono salvate. Gli account fissati aprono ogni gruppo. Cerca in alto a destra; clic destro su un account per il suo menu.

### Guardare una live
Scegli un account in diretta. Il video si riproduce a sinistra e le schede stanno a destra. In una finestra stretta le schede si spostano sotto il video. Quando le schede hanno poco spazio i loro nomi si accorciano e poi restano solo i simboli; punta un simbolo per vederne il nome.

| Scheda | Cosa mostra |
|---|---|
| Chat | Commenti, regali, follow e ingressi mentre accadono. Clicca un nome per il menu di quella persona. |
| Gifts | Ogni regalo, dal più recente. |
| Top gifters | Tutti quelli che hanno regalato da quando l'app si è connessa: diamanti, regali e quota. |
| Ranking | La classifica della stanza di TikTok. TikTok invia i primi pochi attuali; l'app conserva tutti quelli che ha classificato. |
| People | Tutti quelli visti nella stanza e cosa ha fatto ciascuno. Filtra per ruolo o cerca per nome. |
| Guests | Chi è sullo schermo con l'host. I nomi compaiono quando TikTok o la chat li rivelano. |
| Stats | In visione ora, picco, spettatori totali, tempo in diretta, commenti, regali, diamanti, donatori, follow e like. |

![Barra della battle: una battle a squadre, uno contro uno, quattro lati e una battle conclusa](images/battle_bars.png)

Sopra il video:

1. **Barra della battle.** In una battle: i due punteggi, la ripartizione, il tempo rimasto e i principali sostenitori di ciascun lato, poi il risultato. In una battle a squadre ogni squadra è un lato, chiamato con i nomi dei suoi host, con i punti di ciascun host sotto. Tre o più lati appaiono come un elenco in classifica.
2. **Tabellone di gioco.** In una live con più ospiti: i punti di tutti quelli sullo schermo, dal migliore, con l'host segnato.

Comandi nell'intestazione del visualizzatore: muto e volume, **Record**, **Mark** (Ctrl+M) per segnare un momento, il co-pilot, apri in Browse e chiudi.

**Before you go live** nella pagina Live di un account apre la tua checklist e il piano settimanale. Vedi [Before you go live](#before-you-go-live).

### Live passate
![Live passate di un account](images/dark_live_past.png)

Scegli un account qualsiasi e scegli **Past lives** (è l'unica vista per un account offline). Ogni live salvata è una riga con data, durata, picco di spettatori, diamanti, donatori, commenti e se esiste una registrazione. Clicca un'intestazione per ordinare e usa la casella per trovare una live. Premi la freccia in fondo a una riga (oppure doppio clic, o Invio) per aprire la live, e i tre puntini per il suo menu.

![La scheda Stats di una live passata](images/dark_pastlive_stats.png)

Una live passata ha quattro schede:

1. **Replay.** La registrazione con tutto il resto che si muove a tempo. Vedi sotto.
2. **Stats.** Sei numeri chiave, un grafico minuto per minuto, le battle e i giochi di quella live e i momenti salienti.
3. **Gifts.** I principali donatori, i regali più grandi e i tipi di regalo per tutta la live.
4. **People.** Tutti quelli visti, i chatter più attivi, gli ospiti e i nuovi follower.

Apri un regalo, un ospite, una battle o un momento saliente in quelle schede (freccia, o doppio clic) per portare Replay a quel momento. **Report** crea una pagina su questa live da inviare all'host: vedi [Un report di una live da inviare](#a-report-of-a-live-to-send).

### Replay
![Replay con la chat che si muove a tempo](images/dark_replay.png)

Replay è organizzato come il visualizzatore della live, con le stesse sette schede nello stesso ordine. Ogni scheda mostra la live com'era nel momento riprodotto, quindi Top gifters, Ranking, Guests e Stats cambiano mentre la registrazione scorre, e la barra della battle e il tabellone di gioco appaiono sopra il video quando erano presenti.

1. **Timeline.** Il viola mostra i tratti registrati. I segni gialli sono i regali più grandi, i blu sono gli ospiti che entrano, il rosso segna l'inizio o la fine di una battle. Una legenda sotto la barra dà il nome a ogni colore con un conteggio. Punta vicino a un segno e una didascalia sopra la barra dice l'ora e cos'è; clicca per saltare lì. Un clic su un segno parte tre secondi prima, così lo vedi accadere. Clicca in qualsiasi altro punto per saltare a quel punto, oppure trascina.
2. **Scheda Chat.** Filtra per tutto, chat, regali, oppure follow, ospiti e battle. Cerca per parola o persona. Clicca una riga per saltare lì. **Follow the video** tiene l'elenco sul momento attuale.
3. **Comandi.** Riproduci, indietro e avanti di 10 secondi, velocità da 0,5× a 4×, volume e apri il file.
4. **Più registrazioni** della stessa live sono unite su un'unica timeline. Dove non c'è registrazione, la chat e i regali continuano senza video.
5. **Nessuna registrazione?** Replay scorre la chat e i regali con il loro orologio.

![La timeline di Replay: una didascalia su un segno e la legenda dei colori sotto la barra](images/dark_replay_timeline.png)

![I top gifter nel momento riprodotto](images/dark_replay_gifters.png)

**Whole live.** L'ultima scheda è quella che non si muove con il video. Copre la live dall'inizio alla fine:

1. Dieci numeri: tempo in diretta, picco e totale di spettatori, diamanti e il loro valore stimato, regali, donatori, commenti, nuovi follow e like.
2. **What stands out**: il principale donatore e la sua quota, quanto poche persone hanno dato metà dei diamanti, il regalo più grande, il minuto più intenso e quanto è stato dato durante le battle.
3. **Top gifters, whole live**: tutti quelli che hanno regalato, in classifica, con quota, regali, regalo più grande e primo regalo.
4. **How gifting was spread**: la quota dei primi 1, 5 e 10 donatori, i regali per dimensione e la quota data nei primi e negli ultimi dieci minuti.
5. **Biggest gifts**, **Gift types**, il grafico minuto per minuto, **Battles**, **Games on screen**, **Most active in chat** e **Highlights**.

Apri una riga per riprodurre quel momento. Nella scheda Top gifters, passa da **Up to this moment** a **Whole live**.

![L'intera live, dall'inizio alla fine](images/dark_replay_whole.png)

Replay resta veloce sulle live molto affollate: una con oltre 100.000 momenti salvati si apre in meno di un secondo.

### Una clip con sottotitoli
In un replay, **Clip with captions…** ritaglia un tratto della registrazione, fino a dieci minuti, come video verticale (1080×1920) con la chat di quel tratto impressa nel video e i regali come righe evidenziate. Scegli la posizione (in alto, al centro o in basso, lontano dai pulsanti di TikTok), la dimensione, un riquadro scuro dietro ogni riga e quante righe mostrare insieme.

Cosa non fa: i sottotitoli sono la chat, non ciò che è stato detto. L'app non trasforma il parlato in testo. Il pulsante c'è solo quando la live è stata registrata e serve ffmpeg. La registrazione stessa non viene modificata e una clip non sostituisce mai una più vecchia. Le clip sono salvate in `Clips/<account>` nella cartella dei dati.

![Crea una clip con sottotitoli: il tratto, la posizione e la dimensione](images/dark_clip_captions.png)

### Un report di una live da inviare

Apri una live passata e premi **Report**; in Analytics è Host → Broadcasts → **Export** → **Report to send to the host…**. Ottieni una pagina su quella live: quando è stata e quanto è durata, spettatori di picco e medi, diamanti e il loro valore stimato (e il netto incassato, quando è attivato), nuovi follower e commenti; chi ringraziare (principali donatori, persone che hanno regalato per la prima volta, sostenitori tornati); i regali più grandi, gli ospiti e i risultati delle battle; cosa ripetere; e come si è confrontata la live con il solito dell'account.

**Save HTML** la salva come un unico file che si apre in qualsiasi browser, anche su un telefono. Per fare un PDF, aprilo in un browser e stampalo. **Copy text** mette lo stesso report negli appunti come testo semplice per un'app di chat. **Summary card** crea l'immagine di riepilogo. Mentre **Digest after every live** è attivo (Settings → Live helpers, attivo per impostazione predefinita), il report viene anche salvato da solo nella cartella Exports dopo ogni live seguita dall'app, e l'avviso "After the live" ha un pulsante **Report** che lo apre.

Il report nomina gli spettatori e ciò che hanno regalato. Invialo solo a chi deve vederlo. L'app non lo invia a nessuno: lo fai tu. È creato da ciò che l'app ha visto mentre era connessa; dove c'è troppo poco per confrontare, dice "not enough yet".

![Un report di una live, pronto da inviare all'host](images/dark_live_report.png)

## Browse
Un vero browser TikTok dentro l'app, basato su Chromium. Gli account che osservi sono a sinistra; clicca uno per aprire il suo profilo, poi passa tra profilo, video e live. Clicca un video per riprodurlo nel pannello a destra, dove puoi anche salvarlo. La barra degli indirizzi accetta qualsiasi link di TikTok.

## Accounts
![Accounts](images/dark_accounts.png)

L'elenco a sinistra mostra ogni account con il suo andamento dei follower e una pillola per Live, Issue, Pending o Disabled. Gli account fissati vengono per primi. Clic destro su un account per il suo menu.

**Add account** accetta @username e link a profili TikTok, uno o molti, e nient'altro. Mentre incolli, la casella dice quali account aggiungerà e quali parti non sono un nome utente. Si possono osservare solo account pubblici e non si usa alcun login.

Per l'account selezionato:

1. **Intestazione:** nome, @username, bio, follower, seguiti, like e post, e **Pin**.
*Modificato nella 2.3.1 (5 dicembre 2026): i pulsanti sono **Watch live** (durante la diretta), **Check now**, **More** e l'interruttore **Monitoring**. **More** contiene **Browse their TikTok**, **Overrides…** e **Stop watching and remove…**; il cestino accanto all'interruttore non c'è più.*

2. **Pulsanti:** **Check now**, **Watch live** (mentre è in diretta), **Browse**, **Overrides**, l'interruttore **Monitoring** e il cestino.
3. **Overview:** la nota di passaggio, la cronologia dei follower e gli ultimi post.
4. **Posts & stories:** tutto ciò che è salvato. Clic destro per Open, Save a copy, Show in folder, Download now, Download all not yet saved, Open in browser tab e Copy link.
5. **Recordings:** le live registrate di questo account. Aprine una per rivederla con la sua chat e i regali. Le registrazioni di tutti gli account insieme sono nella pagina [Recordings](#recordings).
6. **Chat logs:** la chat salvata di ogni live connessa. Seleziona e premi Canc per rimuovere; vanno nel Cestino. La chat di una live la cui registrazione è segnata Keep for ever viene lasciata stare, salvo diversa indicazione.
7. **Followers** e **Following:** gli elenchi salvati, 100 alla volta, con ricerca, **Current** e **No longer listed**, **Sync** e **Export CSV**. L'elenco si adatta alla finestra.

**Overrides** dà a un account i suoi orari di controllo, la registrazione, i download e gli avvisi.

**La nota di passaggio** è una breve nota "per chi subentra": cosa è previsto, a cosa fare attenzione. Possono leggerla tutti quelli abbinati all'app per il telefono. Vedi [Lavorare in team](#working-with-a-team).

*Modificato nella 2.3.1 (5 dicembre 2026): un account si rimuove con **More** → **Stop watching and remove…**; il resto è come sotto.*

**Rimuovere un account** (il cestino) chiede prima conferma. La finestra si apre subito e conta i file dell'account in background; poi offre **Also remove its library** con il numero di file e la loro dimensione. Spuntala e i suoi post, storie, registrazioni, chat, clip ed esportazioni vanno nel Cestino. Una cartella che contiene registrazioni segnate Keep for ever resta dov'è, e così le cartelle condivise con un altro account.

## Recordings

![Recordings: ogni registrazione di ogni account in un unico elenco](images/dark_recordings.png)

Ogni registrazione di ogni account in un unico elenco, dalla più recente. Cerca per nome account o data (funziona anche un giorno della settimana), oppure scegli un account in alto. Le colonne sono account, data, durata, dimensione, stato e file.

| Per fare questo | Come |
|---|---|
| Riprodurre con la sua chat e i regali | **Play**, la freccia, doppio clic o Invio |
| Aprire nel tuo lettore video | I tre puntini → **Open in your video player** |
| Trovare il file | **Show in folder** |
| Proteggerla da ogni pulizia | **Keep for ever** |
| Riprodurla o salvarla su un telefono | I tre puntini → **Send to phone…** |
| Eliminarla | **Delete**, o il tasto Canc. Va nel Cestino dopo una domanda |

**Keep for ever.** Nessuna pulizia, manuale o automatica, rimuove una registrazione conservata, la chat e i regali della sua live o un'immagine creata da essa. Anche "Recordings to keep per account" la salta. Eliminare a mano una registrazione conservata la chiede prima per nome.

**Send to phone…** mostra un codice. Inquadralo con un telefono abbinato all'app per il telefono e sulla stessa rete Wi-Fi: la registrazione si riproduce lì e il browser del telefono può salvarla. Il codice non contiene alcuna chiave, quindi a un telefono non abbinato viene chiesto prima di abbinarsi. Serve che l'app per il telefono sia attiva (Settings → Phone app).

### Stato e live perse

La seconda scheda della pagina, e la striscia accanto alle schede, rispondono a "la registrazione funziona?".

**Recording status** dice **Recording**, **Armed** (le live verranno registrate da sole) o **Not armed**, in una frase, con lo spazio libero sul disco delle registrazioni. **Accounts** elenca ogni account come registrato da solo o no, con il motivo. Un problema, come ffmpeg mancante o un disco pieno, è mostrato con un pulsante che lo risolve.

**Missed lives** elenca tre tipi:

| Tipo | Significato | Avviso? |
|---|---|---|
| **Not recorded** | C'è stata una live e non è stata fatta alcuna registrazione, per esempio perché il disco era pieno, ffmpeg non è stato trovato o l'app non è riuscita a entrare | Sì |
| **Recorded in part** | La registrazione è iniziata tardi, si è interrotta o ha raggiunto la durata massima. La voce dice quanto manca | Sì |
| **May have been missed** | L'app non ha potuto controllare per venti minuti o più: era chiusa, il PC era in sospensione, i controlli erano in pausa, oppure TikTok non era raggiungibile o limitava i controlli | No, solo elencata |

Cosa non può fare: l'app non può sapere se qualcuno è andato in diretta mentre non era in esecuzione. "May have been missed" ti dice quando non stava controllando, non che ci sia stata una live. Un account con la registrazione disattivata è elencato come "Recording was off for this account", senza avviso.

![Recording status e l'elenco delle live perse](images/dark_recordings_status.png)

## Activity
La cronologia di tutto ciò che l'app ha notato. Filtra per tipo (Live, Posts, Profile, Guests & audience, System), per account, per periodo o per testo. Apri una voce con la sua freccia o con un doppio clic. I tre puntini, o un clic destro, danno **Replay this moment of the live**, i regali e le persone della live, il post o il file, e sottomenu per la persona e l'account coinvolti.

## Analytics

Per host ed editor. Tutto qui è calcolato dalle live a cui l'app era connessa, quindi osserva il tuo account per avere i tuoi numeri. Scegli l'account in alto a destra.

La pagina ha una barra a cui obbedisce ogni vista: il **periodo**, se **confrontare con il periodo precedente**, quanto **vale un diamante** e il **Goal** mensile dell'account. Sotto ci sono sei lenti.

| Lente | Viste |
|---|---|
| **Overview** | Overview, Goals, Forecast |
| **Host** | Broadcasts, Scorecard, What to repeat, Length, Best times, Battles, Chat topics |
| **Posts** | Scoreboard, Growth, Best time to post, Post by post, Posts and lives |
| **Gifters** | Over time, Gifters, Gifts, Gift timing, Lifecycle, Win back, Supporters, Thank-you list |
| **Audience** | Funnel, Loyalty, Followers, New followers, Guests, Shared audience, From TikTok Studio |
| **Reports** | Reports (report di una pagina, PDF, riepilogo dell'anno), Hosts side by side, Rival, Income by month |
| **Explore** | Analizza le live salvate come vuoi (vedi [Explore](#explore-slice-and-dice)) |

Ogni vista risponde a una domanda e ha la stessa forma: la risposta in una o due frasi, i numeri principali, un grafico, poi le tabelle. Le tabelle si ordinano, si esportano e aprono Details come tutte le altre.

![Panoramica di Analytics](images/dark_analytics_overview.png)

**Summary.** Ogni lente si apre sul suo **Summary**, la prima scheda della sua riga: le due o tre risposte principali di quella lente con il loro numero principale, un grafico e un elenco di ogni vista della lente con ciò che dice. **See more** sotto una risposta, o **Open** accanto a una vista, mostra quella vista per intero. Il riepilogo è calcolato in background, quindi la pagina si apre subito e lo dice mentre lavora.

![Il riepilogo di una lente: le risposte principali, un grafico e ogni vista della lente](images/dark_analytics_summary.png)

**In una finestra stretta** la barra e le schede restano su una riga ciascuna. Un comando che non entra passa in **More** in fondo alla barra; le schede che non entrano aspettano sotto **More views**, e le lenti sotto **More lenses**. Nulla viene rimosso.

**Il periodo** può essere sempre, gli ultimi 7, 30 o 90 giorni, questo mese, il mese scorso, quest'anno, oppure **Custom dates…** per due date qualsiasi.

**Host → Broadcasts** è l'elenco delle live: una riga per ogni live salvata con data, durata, picco di spettatori, diamanti, donatori, commenti e se c'è una registrazione. Clicca una riga per il suo report sotto; premi la freccia in fondo alla riga (oppure doppio clic, o Invio) per aprire la live con il suo replay, e i tre puntini per il suo menu. Lo stesso elenco è usato ovunque l'app elenchi live passate.

**Gifters → Over time** è il regalare nel corso del periodo, suddiviso in giorni, settimane o mesi (scelti per te, oppure scegli con **Steps**): diamanti, valore, regali, donatori e il principale donatore di ogni passo, poi chi ha dato nel periodo. Cambia **This account** in **All accounts together** per sommare ogni account. Sotto, ogni account che hai aggiunto è mostrato affiancato, passo per passo e in totale, ciascuno al proprio valore del diamante.

![I regali nel tempo](images/dark_analytics_giving.png)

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

Alcune delle viste e la domanda a cui ciascuna risponde:

| Vista | A cosa risponde |
|---|---|
| Host → Broadcasts | Com'è andata una live? Report, momenti salienti, clip, Replay, montaggio dei momenti salienti ed esportazioni. |
| Host → Scorecard | Come vanno le mie live in generale? Spunti, otto numeri chiave con variazione, un grafico live per live, ogni live in una tabella, la fedeltà del pubblico e il record delle battle. |
| Host → Best times | Quando vanno meglio le mie live? Una mappa di calore settimana per ora. |
| Gifters → Gifters | Chi regala e come sta cambiando? Ogni donatore con segmento e andamento, in crescita, in allontanamento, nuovi donatori e chi torna. |
| Gifters → Gifts | Cosa ricevo? Totali e valore, tipi di regalo, dimensioni, orari, serie e segmenti. |
| Gifters → Supporters | Chi si presenta? Tutti quelli che hanno regalato o chattato, con note e **Gone quiet**. |
| Audience → Followers | Quale live o post ha portato follower e quale è stato seguito da perdite? |
| Audience → Guests | Cosa è successo mentre ogni ospite era sullo schermo? Quali host condividono un pubblico? |
| Reports → Rival | Come mi confronto con un altro host che osservo? |

![Scorecard](images/dark_scorecard.png)

![Tabellone dei donatori](images/dark_gifters.png)

### Post: classifica, crescita e momento migliore

La lente **Posts** è costruita da ciò che il controllo dei post già salva: i conteggi pubblici di visualizzazioni e like di ogni post recente, annotati circa ogni ora per i suoi primi 14 giorni (Settings → Posts → Performance). Non viene recuperato nulla in più e le storie non sono contate.

| Vista | Cosa mostra |
|---|---|
| **Scoreboard** | Ogni post con visualizzazioni, like e tasso di like, e le sue visualizzazioni dopo 1 ora, 24 ore e 7 giorni. Ciascuno dei tre è segnato **above**, **below** o **usual**. |
| **Growth** | Se ogni post sta **still growing** o è **finished**, quando un post finito si è stabilizzato, come sta andando un post recente rispetto al tuo solito in questo momento, e una curva delle visualizzazioni dalla pubblicazione per i post più recenti. |
| **Best time to post** | Giorno della settimana e ora di pubblicazione rispetto alle visualizzazioni a 24 ore. |

**Commenti, condivisioni e coinvolgimento.** Le stesse letture ora annotano anche i commenti e le condivisioni di ogni post, dall'elenco che il controllo dei post già recupera. Lo Scoreboard li mostra in tre colonne in fondo alla tabella, **Comments**, **Shares** e **Engagement** (like, commenti e condivisioni sommati, divisi per le visualizzazioni, da 100 visualizzazioni), con una scheda per ciascuno sopra. Un post letto solo prima di questa versione mostra – per questi, mai 0.

![Scoreboard dei post: ogni post rispetto al solito dell'account](images/dark_analytics_scoreboard.png)

Come leggerle:

1. **Il tuo solito** è il valore centrale, alla stessa età, dei 20 altri post più recenti dell'account. Un post è detto sopra o sotto solo quando almeno 5 altri post hanno una lettura a quell'età; fino ad allora mostra solo il numero. Sopra è almeno 1,25 volte il solito, sotto al massimo 0,8 volte.
2. **Un trattino (–) significa sconosciuto.** Le letture sono distanziate di circa un'ora, quindi "views after 24 hours" è calcolato tra le letture da una parte e dall'altra. Quando nessuna lettura è abbastanza vicina, come per un post che era già vecchio quando hai aggiunto l'account o uno pubblicato mentre l'app era chiusa, l'app mostra – e non tira a indovinare.
3. **Finished** significa che le ultime 24 ore di letture hanno aggiunto meno del 2% alle visualizzazioni del post. Con meno di 24 ore di letture un post è **too new to say**.
4. **Il giorno migliore e l'ora migliore** sono indicati solo quando almeno due giorni (o ore) hanno 3 post ciascuno; altrimenti la vista dice "not enough posts yet". Giorno e ora sono quelli del tuo computer. Mostra quando i tuoi post sono andati bene, non perché.
5. **Il tasso di like** sono i like divisi per le visualizzazioni, mostrato da 100 visualizzazioni.

I tre numeri (5 post per un solito, 3 post per un giorno o un'ora, e il multiplo sotto) sono in Settings → Goals & reports → Analytics.

**Un post sta decollando.** Quando un post tra 1 ora e 3 giorni di età ha almeno 100 visualizzazioni e almeno 3 volte le visualizzazioni che i tuoi post hanno di solito alla stessa età, l'app ti avvisa una volta per quel post, sul PC e sul telefono, e lo aggiunge a Activity. Gli interruttori del pop-up e del telefono sono in Settings → Notifications → **A post is taking off**. Il multiplo si può impostare per account. L'avviso richiede una lettura recente, quindi arriva solo mentre l'app è in esecuzione.

Le stesse tre viste sono nell'app per il telefono sotto **Insights**: Posts, Post growth e Best time to post.

### Explore: analizzare in ogni modo

![Explore: i diamanti per giorno della settimana e fascia oraria, come mappa di calore](images/dark_insights_explore.png)

**Explore** risponde a domande che nessuna vista fissa pone. Scegli cosa contare (regali, commenti, follow, condivisioni o live), come sommarlo (conteggio, diamanti, valore, persone diverse, per live o quota del totale), cos'è ogni riga e, se vuoi, cos'è ogni colonna. L'account e il periodo sono quelli della barra, come in ogni altra vista.

| Righe e colonne possono essere | |
|---|---|
| Tempo | Giorno della settimana, fascia oraria (fasce di quattro ore), ora, giorno, settimana, mese, la live, minuti dall'inizio della live (a passi di dieci) |
| Persone e regali | Persona, segmento del donatore (whale, regular, new…), regalo, dimensione del regalo |
| Cosa stava succedendo | Durante una battle (sì o no), ospite sullo schermo (sì o no) |

1. **Due dimensioni appaiono come mappa di calore**: più scura è la cella, più grande è il numero, con i totali in fondo a ogni riga e colonna. Una dimensione appare come barre. **Show as** passa alla tabella semplice in qualsiasi momento.
2. **Clicca una cella, una barra, una riga o una colonna** e **Behind the numbers** elenca i regali, i commenti o i follow che la compongono. Doppio clic su uno per riprodurre quel momento in Replay; clic destro su una persona per il suo menu.
3. **Filtri**: durante le battle o fuori da esse, con un ospite o senza, regali di almeno tot diamanti, una persona, un regalo. **Clear filters** mostra di nuovo tutto.
4. **Confronto con il periodo precedente**: quando la barra confronta, il riepilogo dice come è cambiato il totale, e un'analisi per una dimensione che non è una data ottiene le colonne **Period before** e **Change**.
5. **Viste**: sei viste di partenza (quando arrivano i diamanti, regali nel corso di una live, chi regala nelle battle, tipi di regalo per mese, chat per fascia oraria, segmenti e ospiti) e le viste che salvi con **Save view**. Clic destro su una delle tue per rinominarla, sostituirla o eliminarla. L'analisi mostrata viene ricordata alla chiusura dell'app.
6. **Export** salva la tabella dell'analisi come file CSV.

"Stands out" indica la cella più grande quando è almeno una volta e mezza la cella centrale; dice dove guardare, non perché. Un fatto senza valore per una dimensione (un commento non ha un regalo) è elencato sotto –. Vengono contate solo le live salvate.

### Thank-you list

**Gifters → Thank-you list** viene creata dopo ogni live, per la live più recente nel periodo della barra. Elenca i principali donatori e ciò che hanno inviato, le persone che hanno regalato per la prima volta, i sostenitori tornati dopo aver saltato tre live o più, le persone che hanno regalato in tre o più live di fila, i nuovi follower e gli ospiti. Tre pulsanti **Copy** mettono negli appunti un testo pronto: uno breve per una didascalia, uno più lungo per un commento fissato e i soli @handle.

I nomi sono come li ha scritti ogni spettatore. "First time" e "back" sono giudicati rispetto alle live che l'app ha salvato, non rispetto a quelle che non ha registrato. L'app non pubblica nulla: incolli tu il testo dove vuoi.

### Income by month

**Reports → Income by month** somma ogni mese di un anno: live, ore in diretta, diamanti, il loro valore stimato al tuo valore del diamante e, quando **Show take-home money** è attivo (Settings → Goals & reports → Take-home), la quota della piattaforma, la commissione dell'agenzia e ciò che resta. Mostra l'anno in cui finisce il periodo della barra. **Save as a spreadsheet (CSV)** e **Save a page to print** scrivono la tabella nella cartella Exports con il valore del diamante, le quote, la valuta, la data e gli account indicati in cima.

Sono stime dai regali che l'app ha visto nelle live salvate. Non sono le cifre di pagamento di TikTok. Una live che l'app non ha registrato manca, e una live che ha visto solo in parte è parziale: l'ultima colonna conta le live di un mese in cui l'app ha perso la connessione, non ha sentito nulla per cinque minuti o più, o si è fermata prima della fine. L'app non può sapere quando è entrata in una live già iniziata.

![Income by month: una stima dai regali visti dall'app](images/dark_analytics_income.png)

### Numeri da TikTok Studio

**Audience → From TikTok Studio** mostra i numeri che il proprietario dell'account ha scaricato da TikTok, accanto a ciò che l'app ha misurato da sola. L'app non accede a TikTok per questo; scegli tu il file scaricato.

1. In TikTok Studio (sul web, con l'accesso come proprietario dell'account), apri le pagine delle statistiche. Ognuna ha un modo per scaricare i suoi dati per un intervallo di date, come file CSV o XLSX. TikTok sposta questi pulsanti di tanto in tanto, quindi cerca **Download data** o **Export** vicino all'intervallo di date.
2. In TT HostKit, apri Analytics → Audience → From TikTok Studio e premi **Import from TikTok Studio…**, poi scegli il file.
3. Controlla l'anteprima. Elenca ogni colonna del file, con esempi, e dice quali l'app conosceva per nome. Imposta cos'è una colonna sconosciuta, tienila con il suo nome o lasciala fuori. Se le date si potessero leggere in due modi (03/04 come 3 aprile o 4 marzo), scegli quale.
4. Premi **Import**. Prima di questo non viene salvato nulla. Importare di nuovo lo stesso file non cambia nulla; un file più recente sostituisce i numeri dei giorni che copre.

Leggi l'anteprima con attenzione. L'app è stata scritta senza un campione di file di TikTok, quindi i nomi di colonna che conosce sono ipotesi migliori possibili, e TikTok può chiamarli diversamente nella tua lingua o cambiarli. Per questo non viene salvato nulla finché non hai visto ogni colonna.

I file con una riga per giorno funzionano meglio. L'app legge il file sul tuo computer e non lo invia da nessuna parte, non calcola mai le formule che contiene e rifiuta i file troppo grandi o che non sono un semplice foglio di calcolo. I numeri importati sono sempre segnati come numeri importati da TikTok: l'app non li ha misurati e non può verificarli. **Remove imported numbers…** li toglie di nuovo per quell'account e non tocca nient'altro.

La Thank-you list, Income by month e i numeri di Studio sono anche nell'app per il telefono sotto **Insights** (l'importazione di un file si fa sul PC).

### Profilo del donatore
![Profilo del donatore](images/dark_gifter_profile.png)

Clic destro su un donatore qualsiasi e scegli **Gifter profile**. Una finestra mostra i regali di uno spettatore a un host: segmento, andamento, diamanti, valore, posizione e quota, live in cui ha regalato, regalo più grande, quando in una live di solito regala, regali durante le battle o con un ospite sullo schermo, regali preferiti e una tabella live per live. Passa tra **All time**, 90, 30 o 7 giorni e **One live**; dentro una live ottieni ogni regalo con un salto a quel momento.

### Su una trasmissione
Scegli una live sotto Host → Broadcasts:

1. **Replay** riproduce la registrazione con chat e regali.
2. **Highlight reel** ritaglia i momenti migliori in un unico video verticale. La live deve essere stata registrata.
3. **Clip**, accanto a ogni momento saliente, ritaglia quel momento con ffmpeg.
4. **Export** dà il report da inviare all'host, il report della trasmissione (HTML), l'elenco dei capitoli, il CSV dei marcatori, l'EDL per DaVinci Resolve, i sottotitoli della chat (SRT) e il CSV della chat, e le card da condividere.

### Pulsanti in cima ad Analytics
1. **Weekly digest** crea subito il riepilogo di una pagina di questa settimana. Viene creato anche nel giorno e all'ora indicati in Settings → Weekly digest.
2. **Co-pilot** apre il co-pilot, descritto di seguito.

## Il co-pilot della live e gli strumenti per una live

Il co-pilot è una piccola finestra sempre in primo piano per la tua live: domande senza risposta, sostenitori che sono tornati, persone nuove in chat, avvisi e il tuo obiettivo. Aprilo con **Co-pilot** in Analytics o con il pulsante a forma di occhio nel visualizzatore della live. Può aprirsi da solo quando il tuo account va in diretta (Settings → Live co-pilot).

Una cosa vale per tutto qui: **l'app legge soltanto una live. Non può scrivere in chat.** Le regole e i risultati li dici tu a voce.

Il pulsante del menu in alto sceglie quali pannelli mostrare; un pannello vuoto dice cosa apparirà al suo interno. La finestra ha tre schede: **Chat**, **Giveaway** e **Poll**.

![Il co-pilot con le schede Giveaway e Poll e il pulsante dell'altoparlante](images/copilot_tools.png)

### Before you go live

Aprilo da **Before you go live** nella pagina Live di un account, o dal menu del co-pilot.

1. **Checklist.** La tua lista da spuntare prima di iniziare. Le spunte si azzerano quando la live finisce.
2. **Weekly plan.** I tuoi slot di live della settimana. Ricevi un avviso prima di ogni slot, 15 minuti prima salvo che tu cambi **Remind me**, come pop-up sul PC e, se gli avvisi sul telefono sono attivi, sul telefono. Il piano dice se l'ultimo slot c'è stato.
3. **Suggested time.** Una volta salvate tre live, viene suggerito un orario dai tuoi Best times.

Cosa non fa: non avvia una live né pubblica nulla, e un promemoria arriva solo mentre l'app è in esecuzione. "No live was seen" significa che l'app non ne ha notata una; una live che non ha visto non viene contata.

### Avvisi vocali e sonori

Clicca il pulsante dell'**altoparlante** nel co-pilot. Mentre il co-pilot è aperto per una live, il PC può dire un regalo pari o superiore a una dimensione che scegli ("Maya sent a Lion"), l'arrivo di un sostenitore importante e, se li attivi, i nuovi follower e le domande. Ogni evento può essere invece un breve suono. Le impostazioni sono anche in Settings → Live helpers → Voice alerts.

1. Le frasi non si sovrappongono mai. In una tempesta di regali le frasi in attesa più vecchie vengono scartate, e una frase che ha atteso troppo viene saltata.
2. Il pulsante dell'altoparlante silenzia subito.
3. I nomi sono letti come li ha scritti lo spettatore, senza emoji. Le persone che hai cancellato non vengono mai nominate.

Cosa non fa: funziona solo mentre il co-pilot è aperto per quella live, e si sente solo sul tuo PC; nulla viene inviato alla live. Se il tuo stream cattura l'audio del PC, lo sentono anche i tuoi spettatori. Un PC senza voce installata riproduce invece i brevi suoni.

### Giveaway

Nella scheda **Giveaway**, imposta chi partecipa: le persone che hanno scritto una parola chiave, inviato un regalo (di qualsiasi dimensione, o da un certo numero di diamanti), o iniziato a seguire durante la live. Scegli una partecipazione per persona o una per azione, quanti vincitori e se i vincitori precedenti vengono esclusi. La scheda mostra quante persone partecipano. **Draw** sceglie con la fonte casuale sicura del computer.

Ogni estrazione, e ogni nuova estrazione, è conservata nel **draw log** su questo PC con la sua regola e il numero di partecipanti; una nuova estrazione è segnata come tale. **Copy proof** dà l'ora, la regola, quanti hanno partecipato e il vincitore, da incollare dove i tuoi spettatori possano vederlo.

Cosa non fa: non annuncia il vincitore né lo contatta, e conta solo ciò che l'app ha visto in chat mentre era connessa.

### Poll

Nella scheda **Poll**, scrivi da due a otto opzioni, imposta quanto dura, premi **Start poll** e leggi ad alta voce la riga mostrata. Gli spettatori votano scrivendo il numero o la parola di un'opzione. Viene contato un voto per persona, il primo o l'ultimo a tua scelta. Una riga che nomina due opzioni viene ignorata.

Cosa non fa: l'app non può pubblicare il sondaggio in chat e conta solo i commenti che arrivano mentre il co-pilot è aperto con il sondaggio in corso.

### Sondaggio e vincitore sul tuo stream

Con gli overlay attivi (Settings → Live helpers → **Overlays for OBS**), `/poll` e `/winner` sono pagine sorgente browser per il sondaggio in corso e il nome del vincitore, accanto alla barra dell'obiettivo, alla classifica e ai regali recenti. Compaiono solo dopo che premi **Show on overlay**. Gli overlay sono serviti solo su questo PC.

## Search
![Search](images/dark_search.png)

Trova qualsiasi commento, regalo, follow, ospite o battle in qualsiasi live salvata.

1. Scrivi parole: ogni parola deve comparire nel messaggio, nel nome del regalo o nel nome della persona.
2. Restringi per tipo, account, periodo, persona (**From**) e dimensione del regalo.
3. La riga di riepilogo conta risultati, persone, live e diamanti.
4. Apri un risultato (la freccia, o doppio clic) per rivedere quel momento esatto. I tre puntini danno il menu della persona o **Only this person**.
5. **Export CSV** salva i risultati.

## Catturare e condividere

**Capture** in fondo alla barra laterale apre il menu Capture. Le sue scorciatoie funzionano in ogni finestra dell'app.

| Per fare questo | Come | Risultato |
|---|---|---|
| Screenshot | **Ctrl+Shift+S** | PNG della finestra in primo piano, copiato negli appunti |
| Registrare | **Ctrl+Shift+R** per avviare e fermare | MP4 con l'audio del PC |
| Salvare gli ultimi 30 secondi | **Ctrl+Shift+L** | Una clip ritagliata dalla registrazione della live in corso |
| Modalità presentazione | **Ctrl+Shift+P**, **Esc** per uscire | Nessuna barra laterale, testo più grande, una finestra 9:16 |
| Un pannello | Clic destro su un tabellone → **Save as image** o **Record this** | Solo quel tabellone |

Le catture sono salvate in `Screenshots/<account>` nella cartella dei dati; le clip in `Clips/<account>`.

![Modalità presentazione](images/dark_presentation.png)

**Card da condividere.** Analytics → Host → Broadcasts → **Export** → **Share card** crea un'immagine dai numeri della live: i principali donatori con le loro foto profilo, un risultato di battle, un traguardo o il riepilogo della live. **Animated card** crea un breve video della corsa in classifica, del conteggio dei diamanti o del punteggio della battle. **End-of-live pack** mette in una cartella la card di riepilogo, la card dei principali donatori, i sottotitoli e il montaggio dei momenti salienti. Ogni card si apre in un'anteprima e viene copiata negli appunti con una didascalia già scritta.

<table>
<tr>
<td width="34%"><img src="images/card_gifters.png" alt="Top gifters card"></td>
<td width="34%"><img src="images/card_safe_zones.png" alt="The same card with the TikTok safe-zone guide"></td>
<td><img src="images/card_recap_square.png" alt="Live recap card, square"><br><img src="images/card_battle_wide.png" alt="Battle result card, wide"></td>
</tr>
</table>

**Brand kit.** Settings → Capture: due colori del marchio, il tuo credito e gli hashtag, per tutta l'app o per account. Le dimensioni sono 9:16, 1:1 e 16:9.

**Guida alle zone sicure.** Mostra dove stanno i pulsanti e la didascalia di TikTok. Viene disegnata solo nelle anteprime e nella modalità presentazione, mai in un file salvato.

## Settings
![Settings](images/dark_settings_notifications.png)

Ogni timer e interruttore, salvato mentre lo cambi. Ognuno ha una spiegazione di una riga, e la casella di ricerca in alto trova un'impostazione per nome. Le sezioni sono Essentials, General, Monitoring, Live, Guests & audience, Followers & following, Insights & clips, Goals & reports, Live helpers, Live co-pilot, Weekly digest, Posts, Notifications, Phone app, Capture, TikTok account, Network, Storage e Updates. Vedi il [riferimento delle impostazioni](settings.md).

### Essentials e Advanced

La prima voce, **Essentials**, mostra in una pagina le due dozzine di impostazioni di cui la maggior parte delle persone ha bisogno. In ogni altra sezione quelle vengono per prime e le altre stanno sotto **Advanced: N more settings**, che si apre con un clic e resta come l'hai lasciato. **Show all advanced** accanto alla casella di ricerca le apre ovunque. La ricerca guarda sempre ogni impostazione, dice quante ne ha trovate e apre ciò che corrisponde.

![Settings: la pagina Essentials](images/dark_settings_essentials.png)

### Show these areas

In Essentials e in General. Nasconde le parti dell'app che non usi: Browse, Analytics, Search, Activity, Recordings e il co-pilot della live. Una pagina nascosta lascia il menu e il suo Ctrl+numero non fa nulla. Nulla viene eliminato; riattivala in qualsiasi momento. Settings e About sono sempre mostrate.

### Configurazione al primo avvio

La prima volta che l'app parte senza account, quattro brevi passaggi propongono di aggiungere un account, scegliere cosa registrare, impostare avvisi e ore di silenzio e attivare l'app per il telefono. Il primo passaggio ha in alto l'elenco Language. Ogni passaggio si può saltare e ogni scelta è un'impostazione normale. **Run setup again** in fondo a Essentials la apre in qualsiasi momento.

### Lingua

L'app è in 26 lingue: inglese, gujarati e nepalese, poi arabo, bengalese, cinese (semplificato), cinese (tradizionale), olandese, filippino, francese, tedesco, hindi, indonesiano, italiano, giapponese, coreano, malese, polacco, portoghese, russo, spagnolo, thai, turco, ucraino, urdu e vietnamita. Finché non scegli, usa la lingua del tuo PC se la ha, e l'inglese altrimenti.

![Settings, General: l'elenco Language con il pulsante English accanto](images/dark_settings_language.png)

![La dashboard in gujarati](images/dark_dashboard_gujarati.png)

![La dashboard in arabo, disposta da destra a sinistra](images/dark_dashboard_arabic.png)

In queste due immagini le righe di activity sono ancora in inglese: sono state salvate prima del cambio di lingua, e le righe salvate mantengono la lingua in cui sono state scritte.

Ci sono tre punti dove scegliere:

1. **Settings → General → Language**, la prima impostazione di quella pagina. È anche in Essentials.
2. La prima schermata della configurazione al primo avvio.
3. Il menu dell'icona nella barra di sistema → **Language**. In un'altra lingua la voce mostra insieme la sua parola e "Language", e l'inglese è il primo dell'elenco con un globo.

Ogni lingua è elencata nella sua scrittura con il suo nome inglese. L'app cambia subito, senza riavvio: il menu, ogni pagina, la barra di sistema e gli avvisi. Una finestra già aperta per conto suo (un replay, il co-pilot, il visualizzatore della live) mantiene il suo testo finché non la riapri.

**Il pulsante English.** Accanto all'elenco c'è un pulsante con scritto **English**. È scritto in inglese qualunque sia la lingua dell'app, così chi non sa leggere lo schermo può comunque trovarlo. Un clic riporta l'app all'inglese.

Cosa segue la lingua:

- **Da destra a sinistra.** In arabo e urdu l'intera finestra è disposta da destra a sinistra. I grafici, la timeline di Replay e il video mantengono la loro direzione, perché il tempo scorre allo stesso modo in entrambe.
- **Date, numeri e plurali.** I nomi di mesi e giorni, l'ordine di una data, come si raggruppano le cifre e forme come "1 gift" e "5 gifts". Le cifre sono sempre da 0 a 9.
- **L'app per il telefono.** Segue il PC. Su un telefono, **More → Language** ne sceglie un'altra solo per quel telefono.
- **Ciò che invii.** Un report, una card da condividere, un elenco esportato e un avviso su Discord o Telegram sono scritti nella lingua che l'app usa in quel momento. I nomi dei file e le date dentro un file CSV mantengono una sola forma in ogni lingua, così si ordinano e si aprono ovunque.
- **Elenchi che scrivi.** In Add accounts, nelle parole chiave della chat e nelle impostazioni a elenco del co-pilot e di Analytics, la virgola di una tastiera giapponese, cinese, araba o urdu separa le voci come la virgola normale.

Cosa non fa:

- **Le traduzioni sono state fatte da una macchina.** Nessun madrelingua le ha ancora lette per intero, quindi alcune formulazioni saranno rigide o sbagliate. Per correggerne una, vedi [L'app in altre lingue](translating.md#8-translating-a-language) oppure [apri una segnalazione](https://github.com/tthostkit/tthostkit/issues).
- **Il sito web e questa guida sono solo in inglese**, e così l'installer e le righe di installazione.
- **Chat, nomi, nomi dei regali e titoli delle live sono mostrati come li invia TikTok.** L'app non traduce ciò che le persone hanno scritto e le tue note restano come le hai scritte.
- **Alcuni pulsanti del sistema stesso** (Yes, No, Cancel) restano in inglese.
- **Le parole chiave scritte restano in inglese.** Dove un'impostazione ti chiede di scrivere una parola chiave da un elenco che mostra, scrivi la parola inglese mostrata.
- **Le vecchie voci mantengono la loro lingua.** Un avviso in Activity, il registro delle estrazioni di un giveaway e la checklist di un piano restano nella lingua in cui sono stati creati.

### Passare a un altro PC

**Settings → Storage → Move to another PC.** Copia i tuoi dati una volta; non tiene allineati due PC in seguito.

1. Sul vecchio PC premi **Make a file to take to another PC**. Il database, le tue impostazioni e le immagini degli account osservati entrano sempre. Spunta cos'altro vuoi: chat e regali delle live (necessari per Replay, Search e Analytics delle live passate), post salvati, registrazioni. Ognuno mostra la sua dimensione prima di iniziare, e viene controllato lo spazio libero sul disco che scegli.
2. Copia il file sul nuovo PC e lì premi **Import a file from another PC**. Vedi cosa c'è nel file accanto a cosa c'è su quel PC prima che cambi qualcosa.
3. Riavvia TT HostKit quando lo chiede. Gli elenchi importati prendono il loro posto a quel riavvio.

Importare **sostituisce** gli account, le live, i post, le activity e le persone su quel PC con quelli del file. Due insiemi non si possono unire. Una copia del database precedente viene conservata nella cartella Backups della cartella dei dati. Le registrazioni, i file di chat e i post già presenti su quel PC non vengono mai eliminati né sovrascritti.

Cosa non c'è nel file: le impostazioni dell'app per il telefono, la tua chiave di abbinamento e l'elenco di chi può connettersi (attiva di nuovo l'app per il telefono e abbina di nuovo; un'importazione mantiene gli abbinamenti e l'elenco del PC su cui viene eseguita), le cartelle, il proxy e il percorso di ffmpeg del vecchio PC e, a meno che tu non spunti **Include my alert keys**, il tuo topic e token ntfy, il link del webhook Discord e il token del bot Telegram e l'ID della chat.

Tieni il file privato. È un normale file zip senza password. Contiene la chat, i nomi e i regali di altre persone dalle tue live, e le tue note sugli spettatori. Eliminalo quando il trasferimento è finito.

## L'app per il telefono

**Settings → Phone app** attiva una versione di TT HostKit a misura di telefono che il tuo PC serve ai telefoni della tua rete domestica. Inquadra il codice in quella pagina con la fotocamera di un telefono per abbinarlo. Il telefono mostra le stesse sezioni home della Dashboard, chi è in diretta, ogni live salvata con la sua registrazione e chat, donatori e analytics, e (se **Let the phone make changes** è attivo) può mettere in pausa, controllare subito, registrare, segnare un momento e aggiungere un account. Non può mai eliminare nulla. L'app per il telefono è nella lingua del PC; **More → Language** su un telefono ne sceglie un'altra solo per quel telefono. **New key** cambia solo il tuo codice: i telefoni abbinati con esso inquadrano il nuovo, e le persone che hai aggiunto mantengono i loro link.

Se altre persone ti aiutano con le tue live, dai a ciascuna un link suo sotto **People who can connect**, con accesso completo o sola visualizzazione. Abbinamento, accesso, note, sicurezza e soluzioni sono in [TT HostKit sul tuo telefono](phone.md).

## Lavorare in team

Quattro cose permettono ad altre persone di seguire le tue live senza sedersi al tuo PC. Ognuna è disattivata finché non la attivi.

| Cosa | Dove | Chi vede cosa |
|---|---|---|
| Un link all'app per il telefono per ogni collaboratore | Settings → Phone app → **People who can connect** | Tutti gli abbinati vedono ciò che l'app ha salvato: live, chat, regali, sostenitori, registrazioni, analytics. **View only** limita ciò che una persona può cambiare, non ciò che può vedere. Solo rete domestica. |
| Note condivise | La Overview di un account (nota di passaggio); la pagina di un sostenitore (nota su uno spettatore) | Note di passaggio: tutti gli abbinati. Note sugli spettatori: nessuno su un telefono finché non attivi **Show notes about viewers in the phone app**. |
| Avvisi su Discord o Telegram | Settings → Notifications → **Alerts for a team** | Tutti in quel canale o chat leggono il testo degli avvisi che hai scelto. |
| Un report di una live | **Report** su una live passata | Chiunque a cui invii il file o il testo. |

Il quadro completo di chi può vedere cosa, e le buone pratiche per un team, è in [Privacy quando lo usa un team](phone.md#part-3-privacy-when-a-team-uses-it).

### Avvisi sul Discord o Telegram di un team

**Settings → Notifications → Alerts for a team** invia gli avvisi che scegli a un canale Discord o a una chat Telegram, così un team di supporto li vede senza sedersi a questo PC. Ti serve il tuo webhook Discord o il tuo bot Telegram; l'app non ne include nessuno.

- **Discord:** nelle impostazioni del canale apri Integrations → Webhooks → New Webhook → Copy Webhook URL e incolla il link.
- **Telegram:** crea un bot con @BotFather, aggiungi il bot al tuo gruppo e incolla il token del bot e l'ID chat del gruppo.

Attiva il canale e premi **Send a test message**. Quali avvisi vi arrivano si sceglie per ogni avviso nella tabella **Events** (sotto Advanced nella stessa pagina), nelle colonne Discord e Telegram. All'inizio sono spuntati: è andato in diretta, live terminata, un post sta decollando, registrazione conclusa, errori ripetuti e il digest dopo una live. Do not disturb, le ore di silenzio e l'interruttore "Alerts on" di un account valgono anche per questi.

Cosa viene inviato, e a chi: il testo di ogni avviso che hai spuntato (l'account, cosa è successo e, per alcuni avvisi, il nome di uno spettatore o parole dalla chat) e un link se l'avviso ne ha uno. Nessuna immagine e nessun file. Va a Discord o Telegram, e tutti in quel canale o chat possono leggerlo. Non viene inviato nulla finché non attivi un canale.

Il link del webhook e il token del bot funzionano come password. Sono conservati nel file delle impostazioni su questo PC, scritti nascosti e mai scritti nel log. Se uno trapela, elimina il webhook in Discord o revoca il token con @BotFather e incolla uno nuovo.

## About e Logs
**About** ha la versione, **Check for updates**, **Update download tools**, **Open data folder**, **Manage data**, **Settings**, **Website**, **Test with TikTok**, le versioni degli strumenti e ogni percorso di file.

**Logs** si raggiunge da About: **Open logs** mostra cosa sta facendo l'app, con un filtro per livello, e **Open log folder** apre i file. **Ctrl+Shift+G** apre Logs da qualsiasi punto.

Gli aggiornamenti vengono controllati prima di essere installati: l'elenco dei checksum della versione deve essere firmato con la chiave del progetto e il download deve corrispondere all'elenco. Vedi [Aggiornamento](updating.md).

Nella copia del Microsoft Store, About dice **Updates come from the Microsoft Store** al posto dei pulsanti di aggiornamento: lo Store aggiorna l'app e gli strumenti di download. Vedi [le FAQ](faq.md#i-installed-it-from-the-microsoft-store-how-is-it-updated).

## Gestione dei dati
![Manage data](images/dark_manage_data.png)

About → **Manage data**. Mostra cosa è salvato per dodici tipi di dati: registrazioni, post salvati, chat e regali delle live, clip, esportazioni, voci di activity, cronologia dei follower, campioni dei post, follower non più elencati, spettatori ricordati, file temporanei e log.

1. Spunta un tipo e di' quanto può invecchiare. Per le registrazioni è disponibile un limite di dimensione.
2. **Would be removed** mostra in anteprima esattamente ciò che le regole selezionano, per tutti gli account o per uno.
3. **Clean up now** le esegue. I file vanno nel Cestino; i file temporanei, i log e le voci del database vengono eliminati per sempre.
4. **Automatic clean-up** esegue le tue regole salvate alcune volte al giorno. È disattivata finché non la attivi.

I file in scrittura non vengono mai toccati.

**Keep for ever.** Segna una registrazione **Keep for ever** nella pagina Recordings. Nessuna pulizia la rimuove, né la chat e i regali della sua live, né un'immagine creata da essa; l'anteprima dice quanti sono stati conservati. Le registrazioni conservate non contano nemmeno per il limite di dimensione, quindi conservarne una non ne spinge mai fuori un'altra. Se l'elenco delle registrazioni conservate non si può leggere, o una cartella non si può leggere fino in fondo, la pulizia non rimuove nulla da essa quella volta.

**Cancellare una persona.** Quando uno spettatore chiede di rimuovere ciò che l'app ha salvato su di lui, clic destro su di lui → **Erase this person's data…**. La finestra conta ciò che è conservato, poi lo elimina per sempre dal database, dalle sue copie giornaliere, dalle copie lasciate in Backups da un'importazione da un altro PC e dai log della chat, e lascia le righe di tutti gli altri com'erano. Cosa non può cancellare, e come funziona l'elenco "da non conservare", è nelle [FAQ](faq.md#a-viewer-asked-me-to-remove-their-data-how-do-i-do-that).

## Icona nella barra di sistema
L'icona cambia con lo stato:

| Stato | Badge |
|---|---|
| Qualcuno è in diretta | punto rosso |
| Registrazione | punto rosso con il centro bianco |
| In pausa | ambra |
| Offline (TikTok non raggiungibile) | grigio |
| Non disturbare | viola |

Clic destro su di essa per **Open TT HostKit**, **Live now**, **Recent posts**, **Check all now**, **Pause monitoring**, **Do not disturb**, **Open downloads**, **Settings**, **Language** e **Quit**. Un clic sull'icona mostra o nasconde la finestra.

**Language** apre l'elenco delle lingue, con quella in uso spuntata e l'inglese per primo. È il modo più rapido per tornare indietro se l'app è in una lingua che non sai leggere: vedi [Lingua](#language).

Per impostazione predefinita, chiudere la finestra chiude l'app. Per tenerla in esecuzione nella barra di sistema, attiva Settings → General → **Close button hides to tray**.

## Scorciatoie da tastiera
| Tasti | Azione |
|---|---|
| `Ctrl+K` | Vai a qualsiasi account, spettatore, follower, pagina o azione |
| `Ctrl+1` … `Ctrl+9` | Il menu dall'alto: Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings |
| `Ctrl+0` | About |
| `Ctrl+Shift+G` | Logs |
| `F5` | Controlla subito tutti gli account |
| `Ctrl+M` | Segna questo momento in una live |
| `Enter` | Apri la riga selezionata |
| `Del` | Nella pagina Recordings: elimina la registrazione selezionata |
| `Space`, `Left`, `Right` | In Replay: riproduci o pausa, indietro o avanti di 10 secondi |
| `Ctrl+Shift+S`, `R`, `L`, `P` | Screenshot, registra, salva gli ultimi 30 secondi, modalità presentazione |
| `Ctrl+W` | Nascondi la finestra |
| `Esc` | Chiudi una finestra Replay o profilo |

Il numero di una pagina che hai nascosto non fa nulla; gli altri numeri restano come sono.

## Accedere a TikTok (facoltativo)

Tutto funziona senza accedere. Se vuoi che Browse mostri ciò che il tuo account può vedere, vai in **Settings → TikTok account** e premi **Sign in to TikTok**. Accedi sulla pagina di TikTok; TT HostKit non vede mai la tua password. **Sign out** dimentica la sessione. **Use my sign-in for checks** fa usare la tua sessione a download e controlli; è disattivato per impostazione predefinita.

## Cosa coprono e cosa non coprono i numeri

1. **Solo ciò che l'app ha visto.** Tutto viene dalle live a cui l'app era connessa. Qualsiasi cosa prima del suo ingresso, o mentre era disconnessa, manca.
2. **I guadagni sono stime:** i diamanti moltiplicati per il valore che imposti. Il pagamento di TikTok è diverso. Income by month e il netto incassato sono la stessa stima, sommata.
3. **Gli spettatori silenziosi** non possono essere elencati da nessuno strumento. L'app vede le persone che TikTok segnala: quelle che chattano, regalano, mettono like, seguono, condividono, entrano o entrano in classifica.
4. **Gli elenchi dei follower sono parziali per gli account grandi.** TikTok consegna solo una parte di un elenco grande, quindi nessuno è segnato "no longer listed" a meno che sia tornato quasi tutto l'elenco.
5. **Le live più vecchie contengono meno.** I punteggi delle battle sono salvati dalla 1.4.0; i punti con più ospiti, la classifica di TikTok, le condivisioni, i like per persona e le persone che hanno solo guardato dalla 1.5.0.
6. **I controlli girano a tempo,** quindi un avviso può arrivare uno o due minuti dopo che qualcosa succede.
7. **I numeri che hai importato da TikTok Studio** sono di TikTok, non dell'app. Sono segnati come importati e non sono verificati.

## I dati di altre persone

L'app salva ciò che altre persone hanno fatto nelle live pubbliche: i loro nomi, commenti e regali, e le registrazioni in cui compaiono. Resta sul tuo PC a meno che tu non lo invii da qualche parte. Alcune cose vale la pena saperle:

1. **Le registrazioni di altre persone sono una tua responsabilità.** Se puoi registrare, conservare o pubblicare la live di qualcun altro dipende dalla legge del posto dove ti trovi e dai suoi diritti. Chiedi prima di pubblicare la live di un'altra persona, ed elimina una registrazione quando te lo chiede.
2. **Uno spettatore può chiedere di essere rimosso.** **Erase this person's data…** elimina ciò che l'app ha salvato su di lui. Non può toglierlo da una registrazione, una clip, uno screenshot o un file che hai già esportato; elimina quei file se lo mostrano.
3. **Ciò che condividi porta i loro nomi.** Un report di una live, una thank-you list, un avviso su Discord o Telegram e un file creato per passare a un altro PC contengono tutti i nomi degli spettatori, e alcuni le loro parole. Inviali solo a chi deve vederli.
4. **Chi ti aiuta vede ciò che vedi tu.** Chiunque abbini all'app per il telefono può leggere la chat salvata, i regali e i sostenitori. Vedi [Privacy quando lo usa un team](phone.md#part-3-privacy-when-a-team-uses-it).
