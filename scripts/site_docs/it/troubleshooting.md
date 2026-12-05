# Risoluzione dei problemi

## Da dove iniziare: tre controlli che risolvono la maggior parte dei problemi

1. **Guarda Logs.** About → **Open logs** (o Ctrl+Shift+G) dice cosa è fallito e perché, in parole semplici. I file sono in `<data folder>\Logs`.
2. **Controlla il fondo della barra laterale.** Dice se l'app sta osservando, è in pausa, è offline o è limitata da TikTok.
3. **Controlla la versione.** **About** la mostra e ha il pulsante di aggiornamento. Molti guasti sono già risolti nella versione più recente.

Trova qui sotto il tuo problema in base a dove si presenta. Ogni riga dice cosa vedi, perché e cosa fare.

- [Installazione e avvio](#installing-and-starting)
- [Lingua](#language)
- [Connessione a TikTok](#connecting-to-tiktok)
- [Avvisi sul PC](#alerts-on-the-pc)
- [Avvisi sul telefono](#alerts-on-your-phone)
- [L'app per il telefono](#the-phone-app)
- [Registrazione](#recording)
- [Guardare e rivedere](#watching-and-replay)
- [Persone, elenchi e numeri](#people-lists-and-numbers)
- [Spazio di archiviazione](#storage)
- [Aggiornamento](#updating)
- [Su un Mac](#on-a-mac)
- [Ripristinare le impostazioni](#reset-the-settings)
- [Segnalare un problema](#report-a-problem)

## Installazione e avvio

| Cosa vedi | Perché | Cosa fare |
|---|---|---|
| Una finestra blu: **Windows protected your PC** | Il programma di installazione non è firmato con un certificato a pagamento, quindi Windows avverte come per qualsiasi programma nuovo di un piccolo sviluppatore | Fai clic su **More info**, poi su **Run anyway**. Puoi controllare prima il file: vedi "Check your download" nella [pagina di download](https://tthostkit.github.io/download.html). |
| La riga di PowerShell ha scaricato tutto, poi non è stato configurato nulla | Una vecchia copia della riga di installazione non riusciva a eseguire la configurazione su un PC con il criterio script predefinito di Windows | Esegui di nuovo la stessa riga: ora avvia la configurazione in un modo che quel criterio consente e, se un passaggio fallisce, lo dice chiaramente. |
| L'installazione sembra bloccata da minuti | La prima installazione scarica le parti su cui gira l'app | Lasciala fare. Serve internet e di solito richiede qualche minuto. |
| L'app non si avvia | I suoi file o pacchetti sono danneggiati | Esegui di nuovo il programma di installazione; ripara l'app e mantiene dati e impostazioni. Poi guarda `Logs\tthostkit.log`. |
| L'icona sul Desktop non fa nulla, oppure ce ne sono due | Il tuo Desktop è condiviso tra PC da OneDrive e l'icona è stata creata su un altro PC | Usa l'icona chiamata **TT HostKit (this PC's name)**, oppure la voce del menu Start. Dalla versione 2.0.6 il programma di installazione dà a ogni PC la sua icona. |
| L'app si apre ma non mostra account né dati | Sta leggendo un'altra cartella dei dati | Settings → Storage → **Data folder**: vuoto significa quella predefinita. Puntala di nuovo alla cartella che contiene i tuoi dati e riavvia. |
| Una pagina che usavo non è più nel menu | È stata nascosta con **Show these areas** | Settings → Essentials → **Show these areas**: riattivala. Non è stato cancellato nulla. |
| Logs non è nel menu | È passata in About | About → **Open logs**, oppure Ctrl+Shift+G. |
| Ctrl+numero apre una pagina diversa da prima | I numeri seguono il menu, che ha guadagnato Recordings | Da Ctrl+1 a Ctrl+9 sono Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings; Ctrl+0 è About. |
| La finestra si chiude ma l'app continua a girare | È l'impostazione **Close button hides to tray** | Fai clic destro sull'icona nella barra di sistema → **Quit**, oppure disattiva l'impostazione in Settings → General. |

## Lingua

| Cosa vedi | Perché | Cosa fare |
|---|---|---|
| L'app è in una lingua che non so leggere | È stata scelta una lingua per errore, oppure l'app ha preso la lingua del PC | Fai clic destro sull'icona nella barra di sistema → la voce con il globo che finisce con "· Language" → **English**, la prima dell'elenco. Oppure apri Settings → General: il pulsante **English** accanto alla prima impostazione è sempre scritto in inglese. L'app cambia subito. |
| Le lettere compaiono come riquadri vuoti | Il PC non ha un carattere per quella scrittura. Windows 11 ne ha uno per ogni lingua dell'app; un Windows più vecchio può non averlo | Torna all'inglese come nella riga sopra. Aggiungere la lingua in Windows Settings → Time & language può installare i suoi caratteri; poi sceglila di nuovo. [Segnalalo](#report-a-problem) indicando la lingua e la tua versione di Windows. |
| Alcuni testi sono ancora in inglese | Chat, nomi e nomi dei regali sono mostrati come li invia TikTok; alcuni pulsanti di sistema (Yes, No, Cancel) e le parole chiave digitate restano in inglese; la guida e il sito sono solo in inglese | È normale. Una frase intera dell'app rimasta in inglese è una traduzione mancante: [segnalala](#report-a-problem). Vedi [Why is some text still in English?](faq.md#why-is-some-text-still-in-english) |
| Una traduzione è sbagliata o suona strana | Le traduzioni sono state fatte da una macchina e non sono ancora state riviste da madrelingua | [Segnalala](#report-a-problem), oppure correggila tu: vedi [A translation is wrong. How do I fix it?](faq.md#a-translation-is-wrong-how-do-i-fix-it) |
| Una finestra è rimasta nella vecchia lingua dopo che l'ho cambiata | Una finestra aperta per conto suo (un replay, il co-pilot, il visualizzatore della diretta) mantiene il suo testo | Chiudi quella finestra e aprila di nuovo. |
| Un vecchio avviso in Activity è in un'altra lingua | Gli avvisi sono salvati nella lingua in cui sono stati creati | È normale. I nuovi avvisi usano la nuova lingua. |
| L'app per il telefono è in una lingua diversa da quella del PC | Su quel telefono è stata scelta una lingua | Sul telefono: More → Language → **Same as the PC**. |
| Un'impostazione ignora la parola che ho scritto | Dove un'impostazione elenca parole chiave da digitare, capisce solo le parole inglesi mostrate | Scrivi la parola inglese mostrata nell'aiuto di una riga dell'impostazione. |

## Connessione a TikTok

| Cosa vedi | Perché | Cosa fare |
|---|---|---|
| La barra laterale dice **Offline - TikTok unreachable** | La VPN è spenta, oppure TikTok è bloccato sulla tua rete | Collega la VPN, oppure imposta un proxy in Settings → Network. I controlli riprendono da soli. |
| Un account mostra **Issue** | Nome utente sbagliato, l'account è stato cancellato o bannato, oppure un blocco temporaneo | Apri l'account per leggere l'ultimo problema, poi premi **Check now**. Se il nome utente è cambiato, aggiungi di nuovo l'account con il nuovo nome. |
| Ogni account fallisce i controlli di profilo o dei post | TikTok ha cambiato il suo sito | About → **Update download tools**, poi riavvia. Se continua, [segnalalo](#report-a-problem). |
| La barra laterale o un account dice **TikTok is limiting checks** | Per ora TikTok risponde senza dati, di solito dopo molte richieste dalla tua connessione | Non c'è nulla da fare: quei controlli si fermano per 15 minuti, poi più a lungo, e riprendono da soli. Una pausa viene ricordata se riavvii l'app, quindi riavviare non l'accorcia. Dirette, chat e registrazione di solito continuano a funzionare. Se succede di continuo, aumenta gli intervalli in Settings → Monitoring. |
| Troppe richieste, o pagine di controllo anti-bot | Gli intervalli sono troppo brevi per il numero di account | Aumenta gli intervalli in Settings → Monitoring. |
| **Add account** dice "Not a username" | Si accettano solo @username e link tiktok.com/@name | Incolla il nome utente (lettere, cifre, _ e ., da 2 a 24 caratteri) o il link del profilo. Il link a un singolo video o un link di condivisione non va bene. |
| Un account dice che **is private now** | Il suo proprietario lo ha reso privato | Finché è privato non si può leggere nulla. L'app continua a controllare in silenzio e riprende se torna pubblico. |

## Avvisi sul PC

| Cosa vedi | Perché | Cosa fare |
|---|---|---|
| Nessun pop-up | Non disturbare o Focus di Windows è attivo, oppure i pop-up sono spenti per questa app | Windows Settings → System → Notifications → **TT HostKit**: On. Nell'app controlla Settings → Notifications e che **Quiet** in fondo alla barra laterale non sia attivo. |
| Nessun pop-up per un account | Gli avvisi sono spenti per quell'account | Apri l'account → le sue impostazioni → **Alerts on**. |
| I pop-up arrivano ma senza suono | **Toast sound** è spento, oppure il suono è impostato su nessuno | Settings → Notifications → **Toast sound** e **Which sound**. |
| Il mio file audio non si riproduce | Il file è stato spostato o non è un .wav | Sceglilo di nuovo in Settings → Notifications → **My own sound file**. Se il file manca, si usa il suono di Windows. |
| Di notte non arriva nulla | Quiet hours | Settings → Notifications → **Quiet**. |
| Gli avvisi vocali non dicono nulla | Il co-pilot è chiuso, gli avvisi vocali sono spenti o silenziati, oppure il PC non ha una voce installata | Gli avvisi vocali funzionano solo mentre il co-pilot è aperto per quella diretta. Fai clic sul pulsante dell'altoparlante nel co-pilot. Senza una voce installata, scegli i suoni oppure aggiungi una voce nelle impostazioni vocali di Windows. |
| Su Discord o Telegram non arriva nulla | Il canale è spento, il link o il token è sbagliato, oppure quell'avviso non è selezionato | Settings → Notifications → **Alerts for a team** → **Send a test message**. Poi seleziona l'avviso nella colonna Discord o Telegram della tabella Events, sotto Advanced. Anche Do not disturb, le ore di silenzio e "Alerts on" di un account li trattengono. |

## Avvisi sul telefono

La guida completa, con la configurazione, è [TT HostKit sul telefono](phone.md#part-1-phone-alerts).

| Cosa vedi | Perché | Cosa fare |
|---|---|---|
| Il test non arriva mai | Il telefono non è iscritto a questo canale | Settings → Notifications: inquadra di nuovo il codice nell'app ntfy, attiva **ntfy push to phone**, premi **Send test to phone**. |
| Il test arriva, gli avvisi veri no | L'interruttore del telefono per quell'evento è spento | Settings → Notifications: attiva la colonna del telefono per gli eventi che vuoi. |
| Gli avvisi arrivano in ritardo su Android | Il telefono mette ntfy in sospensione per risparmiare batteria | Impostazioni di Android → App → ntfy → Batteria → **Unrestricted**. |
| Gli avvisi sono finiti dopo **New topic** | Il telefono ascolta ancora il vecchio canale | Inquadra il nuovo codice. |

## L'app per il telefono

La guida completa, con l'abbinamento, è [TT HostKit sul telefono](phone.md#part-2-the-phone-app).

| Cosa vedi | Perché | Cosa fare |
|---|---|---|
| La pagina non si carica mai sul telefono | Reti diverse, il firewall, oppure una VPN | Stesso Wi-Fi del PC (non dati mobili, non una rete ospiti). Consenti **Python** sulle reti **Private** in Windows Firewall. Se il PC usa una VPN, attiva il suo "allow local network access". |
| Compare **Pair this phone** | Questo telefono non ha una chiave, oppure la chiave è stata cambiata | Inquadra il codice in Settings → Phone app. |
| Ieri funzionava, oggi no | Il PC è in sospensione, l'app è chiusa, oppure l'indirizzo del PC è cambiato | Riattiva il PC, apri l'app, inquadra di nuovo il codice. |
| Settings dice **could not start on this port** | Un altro programma usa la porta | Settings → Phone app → **Port**: prova 8788. |
| Un collaboratore vede **View only** e nessun pulsante | È stato aggiunto con accesso in sola lettura | Settings → Phone app → People who can connect → **Full access** accanto al suo nome. |
| Le note sugli spettatori non compaiono sul telefono | Restano sul PC finché non le condividi | Settings → Phone app → Advanced → **Show notes about viewers in the phone app**. Poi tutti gli abbinati possono leggerle. |
| **Send to phone** dice "Not ready to send" | L'app per il telefono è disattivata o non è in esecuzione | Settings → Phone app: attivala e abbina il telefono una volta. |
| Una registrazione non si riproduce sul telefono | Non è un MP4, oppure il telefono non sa decodificarla | Settings → Live → **Recording format** → MP4 per le registrazioni future. Riproduci questa sul PC. |

## Registrazione

| Cosa vedi | Perché | Cosa fare |
|---|---|---|
| La registrazione non parte | Manca ffmpeg | Esegui `winget install Gyan.FFmpeg` in PowerShell, oppure imposta il suo percorso in Settings → Live. Su un Mac: `brew install ffmpeg`. |
| La registrazione non parte nella copia del Microsoft Store | La copia del Store non installa mai ffmpeg da sola | Esegui una volta `winget install Gyan.FFmpeg` in PowerShell, poi riavvia l'app. |
| Le dirette non vengono registrate da sole | Auto-record è spento | Settings → Live → **Auto-record lives**, oppure attivalo per un account nelle impostazioni di quell'account. Recordings → **Status and missed lives** dice quali account sono registrati e perché gli altri no. |
| Non so se una diretta è stata registrata | L'app tiene un elenco | Recordings → **Status and missed lives** elenca ogni diretta non registrata o registrata solo in parte, con il motivo, e gli orari in cui l'app non ha potuto controllare. |
| È elencato "May have been missed", ma nessuno era in diretta | L'app sa solo di non aver potuto controllare per venti minuti o più | Non c'è nulla da fare. Ti dice quando l'app non stava osservando, non che ci sia stata una diretta. |
| Una registrazione si ferma dopo alcune ore | È stata raggiunta la durata massima della registrazione | Settings → Live → **Maximum recording length**. Si può impostare per ogni account. |
| Le vecchie registrazioni spariscono | È impostato **Recordings to keep per account**, oppure una regola di pulizia le rimuove | Settings → Live: 0 le conserva tutte. About → Manage data mostra le regole di pulizia. Segna una registrazione come **Keep for ever** nella pagina Recordings e nulla la rimuove. |
| **Clip with captions…** non c'è, oppure dice che ffmpeg non può farlo | La diretta non ha una registrazione, oppure questo ffmpeg non ha il filtro dei sottotitoli | Le clip richiedono una registrazione di quel tratto. Installa ffmpeg completo: `winget install Gyan.FFmpeg`. |
| Le registrazioni sono molto grandi | Sono tenute esattamente come le ha inviate TikTok | Settings → Live → **Make recordings smaller**. L'app rimpicciolisce ognuna dopo la diretta. |
| Una diretta non è stata registrata e Logs mostra un errore di una vecchia versione | La copia installata è obsoleta | About → aggiorna, oppure esegui il programma di installazione più recente. |

## Guardare e rivedere

| Cosa vedi | Perché | Cosa fare |
|---|---|---|
| Il visualizzatore mostra **Can't play this stream** | L'indirizzo dello stream è scaduto, oppure la diretta è finita | Chiudi il visualizzatore e aprilo di nuovo. |
| Il replay ha la chat ma non il video | Quella diretta, o quella parte, non è stata registrata | Attiva la registrazione automatica per tenere il video in futuro. Chat, regali e numeri si salvano per ogni diretta a cui l'app si unisce (Settings → Live → **Auto-connect to live chat**). |
| Un ospite è mostrato come **Guest #123456** | TikTok indica gli ospiti solo con numeri | Il nome si completa quando scrivono in chat, mettono Mi piace o entrano in classifica, e da lì in poi in ogni diretta. |
| La barra della battle mostra **Host 1234**, non un nome | L'app è entrata a battle iniziata; TikTok dà i nomi degli host quando inizia una battle | I nomi compaiono quando inizia la battle successiva e vengono ricordati per quella diretta. |
| Nessun punteggio di battle o di gioco nel replay di una vecchia diretta | I punteggi non erano salvati prima delle versioni 1.4.0 (battle) e 1.5.0 (punti multi-ospite) | Le dirette salvate da allora li hanno. |
| La finestra sfarfalla la prima volta che si apre Browse | Una vecchia versione | Aggiorna: è stato risolto nella 2.0.3. |

## Persone, elenchi e numeri

| Cosa vedi | Perché | Cosa fare |
|---|---|---|
| L'elenco dei follower è più corto del conteggio del profilo | TikTok fornisce solo una parte di un grande elenco, circa 10.000 persone | È normale. L'app tiene tutti quelli che ha ricevuto e non segna nessuno come uscito a meno che sia tornato quasi tutto l'elenco. |
| Un elenco si ferma a 100 righe | Gli elenchi lunghi si caricano 100 alla volta | Premi **Show more** sotto l'elenco. |
| Le cifre di denaro sembrano sbagliate | Il valore di un diamante è una stima che puoi impostare | Settings → Insights & clips → **Value of one diamond** e **Currency symbol**. Ogni account può avere il suo. |
| Una vista delle statistiche dice che non c'è nulla da mostrare | Nessuna diretta nel periodo scelto | Scegli un periodo più lungo in alto in Analytics. |
| Mancano pulsanti o schede di Analytics | La finestra è stretta | Sono sotto **More**, **More views** o **More lenses** alla fine di ogni riga. |
| Un file di TikTok Studio importa numeri sbagliati | L'app ha indovinato male una colonna; i nomi delle colonne di TikTok variano | **Remove imported numbers…**, importa di nuovo e imposta tu ogni colonna nell'anteprima. |
| Un pannello è schiacciato in una striscia | Un vecchio divisore salvato | Trascina lo spazio tra i pannelli. Dalla 2.2.0 un pannello schiacciato non viene più ricordato. |

## Storage

| Cosa vedi | Perché | Cosa fare |
|---|---|---|
| Il disco si sta riempiendo | Le registrazioni si accumulano | About → **Manage data**: rimuovi le registrazioni più vecchie di un certo numero di giorni, oppure limita la loro dimensione totale. Vedi anche **Make recordings smaller** e **Recordings to keep per account**. |
| Ho rimosso un account ma i suoi file restano | La casella **Also remove its library** era senza spunta quando è stato rimosso | I file sono nella cartella dei dati sotto Recordings, Downloads e ChatLogs, in una cartella con il nome dell'account. Cancella quelle cartelle, oppure aggiungi di nuovo l'account e rimuovilo con la casella spuntata. |
| Un messaggio dice che il **database was restored from a backup** | Il file che contiene gli elenchi (account, dirette, attività) era danneggiato, per esempio da un'interruzione di corrente o da un disco pieno | Non c'è nulla da fare. Al suo posto è stata messa la copia giornaliera più recente e il file danneggiato è stato tenuto accanto. Registrazioni e file di chat sono separati e non sono toccati; ciò che è stato elencato dopo la copia di quel giorno manca dagli elenchi. |
| Voglio una copia più vecchia del database | L'app ne tiene una al giorno per una settimana | Chiudi l'app. Nella cartella dei dati, `Backups` contiene un file per ogni giorno, con la data nel nome (`tthostkit-<date>.sqlite3`; una copia fatta prima della versione 2.2 inizia con un nome più vecchio e funziona allo stesso modo). Copia quello che vuoi sopra `tthostkit.sqlite3` nella cartella dei dati, poi avvia l'app. |
| `Backups` contiene una coppia di file che finiscono con `-wal` e `-shm` che non ho creato io | Un'altra copia dell'app, avviata mentre vedeva una cartella dei dati vuota, ha lasciato i suoi file ausiliari accanto al tuo database | Non c'è nulla da fare. Dalla versione 2.2.1 l'app sposta quei file ausiliari in `Backups` e apre il tuo database senza di loro, perché aprire i due insieme poteva svuotarlo. Non viene cancellato nulla e i file ausiliari del tuo database non vengono toccati. |
| Il database si chiama `tthostkit.sqlite3` e il log `tthostkit.log`, non con i vecchi nomi | La versione 2.2 li ha rinominati | L'app rinomina i vecchi file al primo avvio dopo l'aggiornamento. Se un file è in uso in quel momento, riprova al prossimo avvio; nel frattempo non si perde nulla. |
| Voglio tutto su un altro disco | La cartella dei dati si può spostare | Chiudi l'app, sposta la cartella, poi imposta Settings → Storage → **Data folder** sul suo nuovo posto. |
| Voglio tutto su un altro PC | C'è uno strumento apposta | Settings → Storage → **Move to another PC**. Copia una volta sola e sostituisce gli elenchi sull'altro PC; non li unisce. |
| Dopo aver importato un file da un altro PC i vecchi elenchi non ci sono più | L'importazione sostituisce account, dirette, post, attività e persone | Il database di prima è in `Backups` nella cartella dei dati, con "replaced" nel nome. Chiudi l'app e copialo sopra `tthostkit.sqlite3` per tornare indietro. Registrazioni e file di chat non sono stati toccati. |

## Aggiornamento

| Cosa vedi | Perché | Cosa fare |
|---|---|---|
| Il pulsante di aggiornamento fallisce | Il download è stato interrotto o non corrispondeva al suo checksum, oppure non è stato possibile installare un pacchetto | Non si perde nulla: un aggiornamento fallito rimette la vecchia versione. Riprova, oppure esegui il programma di installazione più recente. |
| "This release is not signed with the project's key; nothing was installed" | L'app controlla la firma di ogni aggiornamento e questo non ne ha una, o ne ha una sbagliata | Non è stato installato nulla e non si perde nulla. Riprova più tardi. Se persiste, non installare a mano quella versione: [segnalalo](#report-a-problem). |
| L'app è tornata alla vecchia versione dopo l'aggiornamento | La nuova versione non è riuscita ad avviarsi su questo PC, quindi l'app ha annullato l'aggiornamento | Per una settimana non installerà di nuovo quella versione da sola. Guarda Logs per il motivo e [segnalalo](#report-a-problem); **Install and restart** nella pagina About riprova quando lo scegli. |
| L'app mostra ancora la vecchia versione | Non è stata riavviata | Fai clic destro sull'icona nella barra di sistema → **Quit**, poi apri di nuovo l'app. |

## Su un Mac

La versione per Mac è una beta che non è ancora stata provata su un vero Mac. Vedi [Can I use it on a Mac?](faq.md#can-i-use-it-on-a-mac)

| Cosa vedi | Perché | Cosa fare |
|---|---|---|
| "No Mac download for this chip yet" | Quella versione non ha file per Mac | Usa la versione più recente; i file per Mac sono inclusi dalla 2.0.6. |
| L'app non si apre su un Mac con Apple silicon | La build è per Intel e richiede Rosetta | In Terminal: `softwareupdate --install-rosetta` |
| La registrazione non parte | ffmpeg non è installato | In Terminal: `brew install ffmpeg` (Homebrew è su brew.sh). |
| La registrazione dell'app fallisce, o l'immagine è nera | Il Mac non è stato autorizzato a registrare lo schermo | System Settings → Privacy & Security → Screen Recording → consenti TT HostKit, poi riavvia. |
| Un .dmg scaricato è bloccato | Non è firmato | Installa invece con la riga di Terminal. |
| L'app si è chiusa da sola uscendo dalla modalità presentazione | Risolto nella 2.2.3 | Aggiorna alla versione più recente. Lo si è visto solo nei controlli automatici su Mac. |

## Ripristinare le impostazioni

Chiudi l'app, rinomina `%APPDATA%\TTHostKit\settings.json` (su un Mac: `~/Library/Application Support/TTHostKit/settings.json`) e avvia di nuovo l'app. I tuoi account, le registrazioni e la cronologia non sono in quel file e non vengono toccati.

## Segnalare un problema

[Apri una segnalazione](https://github.com/tthostkit/tthostkit/issues/new/choose) e includi:

1. la versione dell'app, da **About**;
2. Windows o Mac, e la sua versione;
3. cosa hai fatto, cosa ti aspettavi e cosa è successo invece;
4. le ultime 50 righe di `Logs\tthostkit.log`. Togli i nomi utente che non vuoi rendere pubblici.
