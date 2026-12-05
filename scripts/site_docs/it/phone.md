# TT HostKit sul telefono

Sono due cose separate e puoi usare l'una, l'altra o entrambe. La [Parte 3](#part-3-privacy-when-a-team-uses-it) è per quando altre persone ti aiutano con le dirette: chi può vedere cosa e le buone pratiche per un team.

| | Avvisi sul telefono | App per il telefono |
|---|---|---|
| Cos'è | Un messaggio sul telefono nel momento in cui succede qualcosa | Un compagno dell'app sul tuo PC: TT HostKit stesso, a misura di telefono, in qualsiasi browser |
| A cosa serve | "Nova è IN DIRETTA", nuovi post, una registrazione finita | Consultare dati, rivedere una diretta con la sua chat, gifter, statistiche, avviare una registrazione |
| Dove funziona | Ovunque il telefono abbia internet | A casa, sullo stesso Wi-Fi del tuo PC |
| Cosa serve sul telefono | L'app gratuita **ntfy** | Niente da installare: basta un browser. Va bene anche un tablet o un altro computer |
| Cosa serve sul PC | TT HostKit in esecuzione | TT HostKit in esecuzione |
| Si configura in | Settings → **Notifications** | Settings → **Phone app** |

Il lavoro lo fa sempre il PC. Se il PC è spento o in sospensione, o TT HostKit è chiuso, non viene controllato nulla e nessuno dei due ha niente da mostrare.

---

## Parte 1. Avvisi sul telefono

Gli avvisi passano da **ntfy**, un servizio di notifiche gratuito. Il tuo PC pubblica ogni avviso su un canale privato e l'app ntfy sul telefono lo mostra.

### Configurazione

1. Sul telefono installa **ntfy** dal Play Store (Android) o dall'App Store (iPhone).
2. Sul PC apri TT HostKit → **Settings** → **Notifications**. In alto compare un codice.
3. Nell'app ntfy tocca **+** e inquadra il codice. Se la fotocamera del telefono apre invece una pagina web, tocca **Subscribe** su quella pagina.
4. Tornato sul PC, attiva **ntfy push to phone**.
5. Premi **Send test to phone**. Il telefono dovrebbe vibrare entro pochi secondi.

### Vederlo senza telefono

Settings → Notifications → **See it on a phone** mostra la schermata di blocco di un telefono con esempi degli avvisi che i tuoi interruttori invierebbero, con le parole dell'app. Non viene inviato nulla. L'aspetto esatto dipende dal telefono; **Send test to phone** ne verifica uno vero.

### Scegliere cosa arriva al telefono

- **Quali eventi.** Settings → Notifications ha una riga per ogni tipo di evento, con un interruttore per il PC e uno per il telefono.
- **Quali account.** Apri un account → le sue impostazioni → **Alerts on**, per silenziare un account senza toccare gli altri.
- **Quando.** **Quiet hours** trattiene gli avvisi di notte; **Do not disturb** trattiene tutto finché non lo spegni.
- **Quanto forti.** Ogni evento ha una priorità da 1 a 5. L'app ntfy può trattare diversamente le priorità alte, per esempio facendole passare oltre il non disturbare del telefono.

### Tenerlo privato

Il nome del canale è lungo e casuale e funziona come una password: **chiunque lo conosca può leggere i tuoi avvisi**. Non pubblicare uno screenshot del codice. Se potrebbe essere trapelato, premi **New topic** in Settings → Notifications e inquadra il nuovo codice.

Gli avvisi viaggiano attraverso il servizio ntfy.sh su internet. Contengono ciò che vedi nell'avviso: il nome dell'account e cosa è successo. Se preferisci non usare un servizio pubblico, ntfy si può far girare su un tuo server; metti il suo indirizzo in **ntfy server**.

### Avvisi sul telefono: quando qualcosa non va

| Cosa vedi | Perché | Cosa fare |
|---|---|---|
| Il test non arriva mai | Il telefono non è iscritto a questo canale | Inquadra di nuovo il codice nell'app ntfy e controlla che il canale nell'elenco dell'app corrisponda al link mostrato sul PC. |
| Il test arriva, gli avvisi veri no | L'interruttore del telefono per quell'evento è spento, oppure gli avvisi dell'account sono spenti | Settings → Notifications: attiva la colonna del telefono per gli eventi che vuoi. Controlla **Alerts on** dell'account. |
| Non arriva nulla in certi orari | Quiet hours o Do not disturb in TT HostKit | Settings → Notifications → **Quiet**. **Quiet** in fondo alla barra laterale mostra se Do not disturb è attivo. |
| Gli avvisi arrivano in ritardo su Android | Il telefono risparmia batteria mettendo ntfy in sospensione | Impostazioni di Android → App → ntfy → Batteria → **Unrestricted**. In ntfy, anche le impostazioni del canale possono usare la "consegna immediata". |
| Gli avvisi arrivano senza suono | Le impostazioni di notifica del telefono per ntfy | Impostazioni del telefono → Notifiche → ntfy: consenti il suono. In ntfy, controlla che il canale non sia silenziato. |
| Non arriva nulla e il PC mostra "ntfy failed" in Logs | Il PC non raggiunge il server ntfy | Controlla internet sul PC. Se usi una VPN o un proxy, controlla che consenta ntfy.sh. |
| Gli avvisi sono finiti dopo "New topic" | Il telefono ascolta ancora il vecchio canale | Inquadra il nuovo codice. Rimuovi il vecchio canale nell'app ntfy. |

---

## Parte 2. L'app per il telefono

Attivala e il telefono potrà aprire TT HostKit nel suo browser: nessun app store, niente da installare e nulla viene inviato a internet. Il telefono parla solo con il tuo PC.

È un **compagno** dell'app sul tuo PC, non un'app separata con dati suoi. Il PC continua a osservare, registrare e salvare; il compagno è una finestra su di lui. Poiché è una pagina web servita dal tuo PC, **qualsiasi browser moderno sulla tua rete domestica può aprirla**: un telefono, un tablet, un portatile o un altro PC.

### Cosa puoi fare

<table>
<tr>
<td><img src="images/phone_home.png" alt="The phone app's home: who is live now, quick buttons and recent activity"></td>
<td><img src="images/phone_replay.png" alt="A saved live on the phone: the recording with its chat in step"></td>
<td><img src="images/phone_insights.png" alt="Analytics on the phone: how gifting has gone over the period"></td>
<td><img src="images/phone_supporters.png" alt="Top supporters on the phone"></td>
</tr>
</table>

| Scheda | Cosa c'è |
|---|---|
| **Home** | Chi è in diretta ora, con un orologio che scorre. I pulsanti Check all, Pause e Quiet. Poi le stesse sezioni della Dashboard sul PC, nell'ordine che hai scelto lì con **Customise**: registrate e perse, ultima diretta rispetto alla media, questa settimana, sostenitori da ringraziare, spazio rimasto, andamento dei follower, attività recente. |
| **Accounts** | Ogni account che osservi. Aprine uno per l'andamento dei follower, le dirette, gli ultimi post e i suoi tre interruttori: osserva, avvisi, registra ogni diretta. Aggiungi un account con **+**. |
| **Replays** | Ogni diretta salvata. Aprine una per **riprodurre la registrazione con chat, regali e battle che scorrono in sincrono**. Tocca una riga di chat, un momento saliente o un ospite per portare il video lì. |
| **Insights** | Le statistiche del PC: panoramica, obiettivi, regali, sostenitori, chi recuperare, tempi dei regali, battle, cosa funziona, durata migliore, come è andato ogni post, crescita dei post, il momento migliore per pubblicare, l'elenco dei ringraziamenti, entrate per mese, numeri importati da TikTok Studio e altro, per qualsiasi periodo. |
| **More** | Tutta l'attività con ricerca, ricerca tra account e persone, spazio usato, scuro o chiaro, la lingua e "Forget this phone". |

**Lingua.** L'app per il telefono è nella lingua dell'app sul PC e cambia insieme a essa: sceglila sul PC in Settings → General → **Language**. Per avere un telefono in un'altra lingua, apri **More → Language** su quel telefono e scegline una; **Same as the PC** torna indietro. Cambia solo quel telefono e la scelta resta salvata lì. Numeri e report calcolati sul PC restano nella lingua del PC. L'inglese è il primo dell'elenco ed è sempre scritto "English". Arabo e urdu sono impaginati da destra a sinistra. Le traduzioni sono state fatte da una macchina e non sono ancora state riviste da madrelingua; chat, nomi e nomi dei regali sono mostrati come li invia TikTok.

Quando un account è in diretta, toccarlo in Home apre la sua **stanza live**: spettatori, diamanti, Mi piace e regali mentre cambiano, i top gifter finora, la chat man mano che arriva e i pulsanti **Record** e **Mark moment**.

### Cosa serve

- TT HostKit 2.1 o più recente, aperto sul PC. Un link per ogni collaboratore, l'accesso in sola lettura e le note condivise richiedono la 2.2.
- Il telefono e il PC sullo **stesso Wi-Fi o rete domestica**.
- Qualsiasi browser moderno: Chrome su Android, Safari su iPhone o iPad, oppure Edge, Chrome o Safari su un altro computer.

### Abbina il telefono

1. Sul PC: **Settings** → **Phone app** → attiva **Phone app**.
2. Se Windows mostra una finestra blu **Windows Defender Firewall**, spunta **Private networks** e premi **Allow access**. È ciò che permette al telefono di raggiungere il PC; lascia "Public networks" senza spunta.
3. In alto in quella pagina compare un codice. Punta la **fotocamera** del telefono e tocca il link che compare.
4. TT HostKit si apre nel browser del telefono. Quel telefono ora è abbinato e resta abbinato.

Ogni telefono si abbina una volta sola. Per abbinare un altro telefono o un tablet, inquadra lo stesso codice con quel dispositivo.

### Aprilo su un tablet o su un altro computer

Un tablet si abbina come un telefono: inquadra il codice con la sua fotocamera. Un computer non ha una fotocamera da puntare, quindi usa il link.

1. Sul PC che esegue TT HostKit: Settings → Phone app → **Copy link**.
2. Mandati il link, per esempio in un'email o in una nota che solo tu puoi leggere.
3. Sull'altro computer apri il link nel browser. Ora è abbinato, come un telefono.

L'altro computer deve essere sulla stessa rete. Il link contiene la chiave di abbinamento, quindi mandalo solo ai tuoi dispositivi. Su uno schermo largo il compagno resta una colonna ordinata al centro della finestra.

### Provalo prima sul PC

Settings → Phone app → **Try it on this PC** apre l'app per il telefono in una finestra a misura di telefono sul computer, con i tuoi dati. Non serve un telefono, quindi è un modo rapido per vedere cosa fa e per distinguere un guasto dell'app da un guasto della rete: se qui funziona ma sul telefono no, la causa è il Wi-Fi, il firewall o una VPN (vedi la tabella sotto).

La finestra usa Edge o Chrome se ne è installato uno, altrimenti il tuo browser abituale.

### Mettila nella schermata Home

Poi si apre a schermo intero da un'icona, come qualsiasi altra app.

- **Android (Chrome):** tocca **⋮** in alto a destra → **Add to Home screen**.
- **iPhone (Safari):** tocca il pulsante **Share** → **Add to Home Screen**.

### Solo guardare, o guardare e controllare

Settings → Phone app → **Let the phone make changes** (sotto **Advanced** in quella pagina).

- **On:** il telefono può mettere in pausa e riprendere i controlli, controllare subito, silenziare gli avvisi, avviare e fermare una registrazione, segnare un momento, aggiungere un account e cambiare i tre interruttori di un account.
- **Off:** il telefono può solo guardare.

In ogni caso il telefono **non può cancellare nulla**, non può cambiare le altre impostazioni dell'app e non può vedere i tuoi file: riceve solo immagini e video che TT HostKit stesso ha salvato.

### Inviare una registrazione a un telefono

Nella pagina **Recordings** del PC premi i tre puntini su una registrazione → **Send to phone…** e inquadra il codice con un telefono abbinato sullo stesso Wi-Fi. La registrazione si riproduce lì e il browser del telefono può salvarla. Il codice non contiene alcuna chiave: a un telefono non abbinato viene chiesto prima di abbinarsi. In questo modo si possono inviare solo registrazioni e clip.

### Condividerla con chi ti aiuta: un link per ogni persona

Il codice in alto in Settings → Phone app è **tuo**. Se altre persone ti aiutano con le dirette, non dare loro il tuo codice: dai a ciascuna un link suo, con il suo nome. Così puoi vedere chi è connesso, lasciare ad alcuni solo la possibilità di guardare e fermare una persona senza disturbare le altre.

![Settings, Phone app: people who can connect, each with their own access](images/dark_phone_people.png)

![The phone app for a view-only helper](images/phone_view_only.png)

**Aggiungere una persona**

1. Sul PC: Settings → Phone app → **People who can connect**.
2. Scrivi il suo nome, scegli **Full access** o **View only** e premi **Add a person**.
3. Compaiono un codice e un link, **una volta sola**. La persona inquadra il codice con il suo telefono, oppure tu le mandi il link. Deve essere sullo stesso Wi-Fi del PC.

L'app conserva solo una forma codificata della chiave di ogni persona, quindi il link non si può mostrare una seconda volta. Se si perde, premi **New link** accanto al suo nome; il vecchio link smette di funzionare subito.

**Cosa può fare ogni tipo di persona**

| | Tu (con il tuo codice) | Full access | View only |
|---|---|---|---|
| Vedere chi è in diretta, replay, chat, gifter, sostenitori, statistiche, attività | Sì | Sì | Sì |
| Leggere la nota di passaggio di un account | Sì | Sì | Sì |
| Leggere le note sugli spettatori | Solo se lo attivi | Solo se lo attivi | Solo se lo attivi |
| Mettere in pausa, controllare subito, silenziare gli avvisi, registrare, segnare un momento, aggiungere un account, cambiare gli interruttori di un account | Sì | Sì | **No** |
| Scrivere note di passaggio e, quando sono condivise, note sugli spettatori | Sì | Sì | No, a meno che tu lo consenta |
| Cancellare qualsiasi cosa, cambiare altre impostazioni, vedere i tuoi file, aggiungere o rimuovere persone | No. Si fa sul PC | No | No |

Una persona con View only vede **View only** in alto in ogni schermata e i pulsanti che cambiano qualcosa non ci sono. La regola la fa rispettare il PC, non la pagina: una modifica inviata da un telefono con View only viene rifiutata qualunque cosa quel telefono mostri. Disattivare **Let the phone make changes** blocca ogni modifica da ogni telefono, anche il tuo, e questo comprende scrivere note. Il tuo telefono allora dice in **More** che le modifiche dal telefono sono disattivate sul PC.

La schermata di ogni persona dice chi è: **More** → **Signed in as Maya · view only**.

**Cambiare o rimuovere una persona**

- **Cambiare il suo accesso:** scegli Full access o View only accanto al suo nome. Vale dal tocco successivo.
- **Darle un nuovo link:** **New link**. Il link che aveva smette di funzionare subito.
- **Rimuoverla:** il cestino accanto al suo nome, poi **Remove**. Il suo link smette di funzionare e un telefono che ha aperto viene escluso entro pochi secondi. Le note che ha scritto restano, con il suo nome. Nessun altro è toccato.

**New key** (accanto al tuo codice) cambia solo il tuo codice. Non rimuove le persone dell'elenco: rimuovile da lì.

L'elenco mostra quando ogni persona si è connessa l'ultima volta. Passa il puntatore su quella riga per vedere l'indirizzo sulla tua rete da cui si è connessa.

### Note condivise dal tuo team

Ci sono due tipi di nota e si condividono in modo diverso.

- Le **note di passaggio** sono per il team. Tutti gli abbinati possono sempre leggerle.
- Le **note sugli spettatori** restano sul PC. Nessun telefono può leggerle o scriverle finché non attivi **Show notes about viewers in the phone app**. È spenta per impostazione predefinita, così le note che hai scritto per i tuoi occhi non vengono mostrate per sbaglio a chi ti aiuta.

**Una nota su uno spettatore.** Una volta attivata quell'opzione, apri un sostenitore nell'app per il telefono (un account → **Supporters** → una persona) per leggere la nota su di lui e, se ti è consentito, scriverla: un compleanno, cosa gli piace, cosa gli è stato promesso. È la stessa nota che l'app sul PC mostra quando apri quel sostenitore, e il PC dice quale è: "Private note (only on this PC)" oppure una nota che gli abbinati possono leggere. Sotto c'è chi l'ha modificata per ultimo e quando, per esempio "Last edited by Maya, 2 h ago", e **History** elenca ogni versione precedente. Una piccola matita accanto a un nome nell'elenco Supporters significa che quella persona ha una nota.

Se due persone modificano la stessa nota nello stesso momento, vale l'ultimo salvataggio. Il testo precedente **non va perso**: è in History, e a chi ha salvato per secondo viene detto che la nota era cambiata mentre scriveva. Sul PC l'app chiede prima: se qualcuno ha cambiato una nota su uno spettatore mentre la tenevi aperta, mostra la sua nota e la tua e non salva nulla finché non scegli **Keep theirs**, **Keep mine** o **Go back** per continuare a modificare.

**Una nota di passaggio su un account.** Una breve nota "per chi sarà di turno dopo", in alto nella schermata di quell'account: cosa è previsto, a cosa fare attenzione. Tutti gli abbinati possono leggerla, qualunque cosa dica l'interruttore delle note sugli spettatori. Sul PC è in alto nella Overview dell'account. Ha la stessa riga "last edited by" e la stessa History.

Le note sono testo semplice, fino a 2.000 caratteri per uno spettatore e 500 per una nota di passaggio.

Due interruttori in Settings → Phone app → **Notes** (sotto **Advanced** in quella pagina):

- **Show notes about viewers in the phone app.** Spento per impostazione predefinita: le note sugli spettatori restano sul PC e nessun telefono abbinato può leggerle o scriverle. Attivalo e tutti gli abbinati possono leggerle nella pagina di un sostenitore. Rileggi prima le tue note: tutto ciò che hai scritto solo per i tuoi occhi sarà visto da chi ti aiuta.
- **View-only people may write notes.** Spento per impostazione predefinita. Attivalo per permettere a chi può solo guardare di scrivere note di passaggio e, quando sono condivise, note sugli spettatori. Non possono comunque cambiare nient'altro.

### Chi può vedere cosa

Detto chiaramente, così non ci sono sorprese:

- **Chiunque tu abbia abbinato**, con il tuo codice o con un link suo, vede ciò che l'app ha salvato sugli account che osservi: dirette, chat, regali, sostenitori, registrazioni, post, statistiche, attività, quanto spazio su disco è usato e le note di passaggio. View only limita ciò che una persona può **cambiare**, non ciò che può **vedere**.
- Le **note sugli spettatori** non le vede nessuno su un telefono finché non attivi "Show notes about viewers in the phone app". Una volta attivato, le vedono tutti gli abbinati.
- Il **nome di una persona** compare accanto alle note che scrive, per tutti gli abbinati.
- **Tu**, sul PC, vedi il nome di ogni persona, il suo accesso, quando si è connessa l'ultima volta e l'indirizzo sulla tua rete da cui si è connessa. Del suo telefono non viene registrato altro.
- **Nessuno fuori dalla tua rete** vede qualcosa. L'app per il telefono risponde solo ai dispositivi sulla stessa rete del PC e nulla di ciò che contiene viene inviato a internet. Un collaboratore in un'altra casa non può usarla; per lui usa gli avvisi sul telefono o gli avvisi per il team in Settings → Notifications.
- **Cancellare una persona** su richiesta (i suoi dati, dal PC) rimuove anche la nota su di lei e ogni sua versione precedente.

### Come è protetta

- È **spenta** finché non la attivi.
- Risponde solo ai dispositivi sulla rete di questo PC. Chi chiama da internet, o dall'altra parte di una VPN, viene rifiutato qualunque chiave abbia.
- Non si apre nulla senza la **chiave di abbinamento**, che è dentro il codice che inquadri. Tratta la foto di quel codice come una password.
- La chiave è troppo lunga per essere indovinata. Dopo dieci chiavi sbagliate da uno stesso indirizzo sulla tua rete in dieci minuti, a quell'indirizzo viene detto di attendere dieci minuti; la chiave giusta funziona subito, quindi nessuno può escluderti.
- Per scollegare un solo telefono: su quel telefono, **More** → **Forget this phone**.
- Per scollegare in una volta tutti i telefoni che hanno usato **il tuo codice**: sul PC, Settings → Phone app → **New key**. Un telefono connesso in quel momento viene escluso entro pochi secondi. Poi inquadra il nuovo codice sui telefoni che vuoi tenere.
- Per fermare una persona che hai aggiunto: Settings → Phone app → **People who can connect** → il cestino accanto al suo nome. Viene esclusa entro pochi secondi. La chiave di ogni persona è sua e sul PC ne è conservata solo una forma codificata.
- Per fermare tutti in una volta: disattiva **Phone app**.

Una cosa da sapere: dentro la tua rete domestica la connessione non è cifrata, come per una stampante o una smart TV. Usala su una rete di cui ti fidi. Non attivarla mentre il PC è su un Wi-Fi pubblico, come quello di un bar o di un albergo.

### L'app per il telefono: quando qualcosa non va

| Cosa vedi | Perché | Cosa fare |
|---|---|---|
| La pagina non si carica mai ("site can't be reached") | Telefono e PC non sono sulla stessa rete | Metti il telefono sullo stesso Wi-Fi del PC. I dati mobili non funzionano. Una rete Wi-Fi **ospiti** di solito non raggiunge gli altri dispositivi: usa quella principale. |
| Non si carica mai, ed entrambi sono sullo stesso Wi-Fi | Windows Firewall lo blocca | Sul PC: Start → scrivi **Allow an app through Windows Firewall** → Change settings → trova **Python** (TT HostKit gira su quello) → spunta **Private** → OK. Poi riprova. |
| Non si carica mai e il firewall lo consente | Una VPN sul PC lo taglia fuori dalla rete domestica | Nell'app della VPN attiva "allow local network access" (può chiamarsi LAN access o split tunnelling). Senza, una VPN nasconde il PC al telefono. |
| Funzionava, ora non si carica | Il PC è andato in sospensione, TT HostKit è stato chiuso, o il router ha dato al PC un nuovo indirizzo | Riattiva il PC e apri TT HostKit. Se ancora non va, inquadra di nuovo il codice: l'indirizzo che contiene è sempre quello attuale. |
| Compare la pagina "Pair this phone" | Questo telefono non ha una chiave, oppure la chiave è stata cambiata con **New key** | Inquadra di nuovo il codice in Settings → Phone app. |
| "That code is no longer valid" | Il codice è stato inquadrato da una vecchia foto o da un vecchio link | Inquadra il codice com'è ora sullo schermo del PC. |
| "Too many wrong tries" | Da questo telefono sono arrivate dieci chiavi sbagliate, di solito da un vecchio link | Inquadra il codice com'è ora sullo schermo del PC. La chiave giusta funziona subito. |
| Settings dice "could not start on this port" | Un altro programma usa quel numero di porta | Settings → Phone app → **Port**: prova 8788 o 8790. Il codice si aggiorna da solo; inquadralo di nuovo. |
| Non compare alcun codice | L'app per il telefono è disattivata | Attiva **Phone app** in quella pagina. |
| Un replay mostra la chat ma "No recording for this live" | Quella diretta non è stata registrata | Attiva **Record every live** per l'account. Chat, regali e numeri si salvano per ogni diretta a cui l'app si unisce (Settings → Live → **Auto-connect to live chat**). |
| "The recording cannot play in a phone browser" | È stata salvata come MKV, che i telefoni non riproducono | Settings → Live → **Recording format** → MP4. Le registrazioni fatte da quel momento si riproducono sul telefono. |
| Il video è nero o non parte, su un telefono più vecchio | La registrazione usa un formato video più nuovo che il telefono non sa decodificare | Settings → Live → Smaller recordings → **Encode with** → **H.264: plays everywhere**, per le registrazioni fatte da quel momento. Riproduci questa sul PC. |
| Mancano pulsanti come Record | Il controllo è disattivato | Settings → Phone app → Advanced → **Let the phone make changes**. |
| In alto c'è "View only" e mancano dei pulsanti | Questo telefono è stato abbinato con un link View only | Il proprietario lo cambia sul PC: Settings → Phone app → People who can connect → **Full access** accanto al tuo nome. |
| Un collaboratore vede all'improvviso "Pair this phone" | È stato rimosso, oppure gli è stato dato un nuovo link | Mandagli il nuovo link, oppure aggiungilo di nuovo in People who can connect. |
| Non c'è nessuna nota nella pagina di un sostenitore | Le note sugli spettatori restano sul PC finché non le condividi | Settings → Phone app → Advanced → Notes → **Show notes about viewers in the phone app**. Poi tutti gli abbinati potranno leggerle. |
| "Too many wrong tries" solo sul telefono di un collaboratore | Quel telefono continuava ad aprire un vecchio link | Dagli un **New link**. Le altre persone non sono toccate: il conteggio è tenuto per ogni indirizzo sulla tua rete. |
| La stanza live dice "not connected to this live's chat" | L'app non è entrata in quella stanza | Settings → Live → **Auto-connect to live chat**, oppure apri la diretta nel visualizzatore sul PC. |
| L'app per il telefono è in una lingua che non so leggere | La lingua del PC è stata cambiata, oppure su questo telefono è stata scelta una lingua | Sul telefono: **More** (l'ultima scheda) → apri l'elenco a discesa in quella schermata → **English**. È vicino all'inizio dell'elenco ed è sempre scritto "English". Per cambiare il PC e ogni telefono che lo segue, vedi [Risoluzione dei problemi](troubleshooting.md#language). |
| I numeri sembrano vecchi | La pagina era in secondo piano | Aprila di nuovo; si aggiorna da sola. Se no, trascina verso il basso o riapri la scheda. |
| Non funziona fuori casa | È voluto | L'app per il telefono è per la tua rete domestica. Fuori casa usa gli avvisi sul telefono (Parte 1). |

Ancora bloccato? Vedi [Risoluzione dei problemi](troubleshooting.md), oppure [apri una segnalazione](https://github.com/tthostkit/tthostkit/issues/new/choose) con ciò che hai provato.

---

## Parte 3. Privacy quando la usa un team

TT HostKit salva ciò che altre persone hanno fatto nelle dirette pubbliche: i loro nomi, i loro commenti, i loro regali e le registrazioni in cui compaiono. Da solo, resta sul tuo PC. Con un team, una parte arriva ad altre persone. Questa parte dice esattamente quale e come tenere tutto in ordine.

### Ogni modo in cui qualcosa arriva a un'altra persona

| Cosa attivi o fai | Cosa lascia il PC | Chi può poi vederlo | Come fermarlo |
|---|---|---|---|
| L'app per il telefono, con il tuo codice | Nulla va a internet. I dispositivi sulla tua rete che hanno la tua chiave possono leggere ciò che l'app ha salvato | Tu, sui tuoi dispositivi | **New key** (cambia solo il tuo codice; chi ti aiuta tiene i suoi link), oppure disattiva l'app per il telefono |
| Un link per un collaboratore (full access o view only) | Lo stesso, per il dispositivo di quella persona | Quella persona: dirette, chat, regali, sostenitori, registrazioni, post, statistiche, attività, note di passaggio | Il cestino accanto al suo nome |
| **Show notes about viewers in the phone app** (spento per impostazione predefinita) | Le tue note sugli spettatori, ai dispositivi abbinati | Tutti gli abbinati, con il nome di chi ha scritto ogni nota | Disattivalo di nuovo |
| Avvisi sul telefono (ntfy) | Il testo di ogni avviso, attraverso il servizio ntfy | Chiunque conosca il nome del tuo canale | **New topic** |
| **Alerts for a team** (Discord o Telegram) | Il testo di ogni avviso che hai selezionato e il suo link, se ce l'ha. Niente immagini, niente file | Tutti i membri di quel canale o chat, e Discord o Telegram stessi | Disattiva il canale; elimina il webhook o revoca il token del bot |
| Un **Report** di una diretta, un elenco di ringraziamenti, un elenco esportato | Un file o un testo che invii tu | Chiunque lo riceva e chiunque lo giri ad altri | Non si può riprendere una volta inviato |
| **Send to phone…** | Una registrazione, a un telefono abbinato sulla tua rete | La persona che ha quel telefono, che può salvare il file | Non si può riprendere una volta salvato |
| **Move to another PC** | Un file zip con il database e ciò che hai selezionato | Chiunque abbia il file. Non ha password | Cancella il file dopo il trasferimento |

Nulla in questa tabella è attivo finché non lo attivi o lo fai. L'app non ha un server suo e non ha telemetria.

### Cosa significa e cosa non significa view only

**View only** impedisce a una persona di cambiare le cose: non può mettere in pausa, registrare, segnare un momento, aggiungere un account né, a meno che tu lo consenta, scrivere note. Non nasconde nulla. Un collaboratore con View only legge la stessa chat, gli stessi regali, gli stessi sostenitori e le stesse statistiche che leggi tu, comprese le cifre di denaro. Se qualcuno non deve vederli, non abbinarlo; mandagli un report o usa gli avvisi per il team.

### Cosa puoi vedere tu, il proprietario, di chi ti aiuta

Il nome di ogni persona, il suo accesso, quando si è connessa l'ultima volta e l'indirizzo sulla tua rete da cui si è connessa. Del suo telefono non viene registrato altro. Il suo nome compare accanto alle note che scrive, per tutti gli abbinati, e resta su quelle note anche dopo che l'hai rimossa.

### Cosa è conservato dove

- **Chiavi di abbinamento.** L'app conserva solo una forma codificata della chiave di ogni collaboratore, quindi un link non si può mostrare due volte. La tua chiave di abbinamento e le chiavi di Discord e Telegram sono conservate così come sono nel file delle impostazioni sul PC: chiunque possa aprire il tuo account Windows può leggerle.
- **Sulla tua rete** la connessione dell'app per il telefono non è cifrata. Usala su una rete di cui ti fidi.
- **Un file per un altro PC** non contiene l'elenco dei collaboratori né alcuna chiave di abbinamento. Importare un file lascia gli abbinamenti di quel PC com'erano, quindi su un nuovo PC attivi l'app per il telefono e aggiungi di nuovo i collaboratori.

### Quando uno spettatore chiede di essere rimosso

Sul PC fai clic destro sulla persona → **Erase this person's data…**. Cancella ciò che l'app ha salvato su di lei, compresa la tua nota su di lei e ogni sua versione precedente, e può impedire che venga salvata di nuovo. Non può raggiungere ciò che ha già lasciato il PC: un report inviato a qualcuno, un messaggio Discord o Telegram, una registrazione salvata sul telefono di un collaboratore, un file creato per un altro PC. Chiedi a chi li ha di cancellarli. Anche le registrazioni, le clip e gli screenshot in cui compare la persona non vengono cambiati; cancella i file se devono sparire. I dettagli sono nelle [FAQ](faq.md#a-viewer-asked-me-to-remove-their-data-how-do-i-do-that).

### Buone pratiche per un team

1. **Un link per persona.** Non condividere mai il tuo codice o il link di un collaboratore con una seconda persona. Così rimuovere una persona non disturba nessun altro e ogni nota porta il nome giusto.
2. **Parti da View only.** Dai Full access a chi ha davvero bisogno di mettere in pausa, registrare o aggiungere account.
3. **Rileggi le note prima di condividerle.** Attiva le note sugli spettatori solo quando tutto ciò che contengono può essere letto da tutto il team. Scrivi le note come se lo spettatore potesse un giorno chiedere di vederle.
4. **Rimuovi le persone quando lasciano il team,** lo stesso giorno. Guarda "last connected" ogni tanto; rimuovi chiunque non riconosci e premi **New key** per il tuo codice.
5. **Tieni gli avvisi del team in un canale privato.** Usa un canale Discord o una chat Telegram in cui c'è solo il team e seleziona solo gli avvisi che servono al team. Gli avvisi possono contenere il nome o le parole di uno spettatore.
6. **Tratta link, codici e chiavi come password.** Manda un link di abbinamento direttamente alla persona, mai in un gruppo. Non pubblicare uno screenshot della pagina Phone app o Notifications.
7. **Invia i report solo all'host e alle persone che l'host indica.** Elencano gli spettatori e ciò che ognuno ha dato.
8. **Cancella ciò che serviva una volta sola:** un file creato per un altro PC, una registrazione inviata a un telefono, un elenco esportato.
9. **Le registrazioni di altre persone sono una tua responsabilità.** Se puoi registrare, conservare o pubblicare la diretta di qualcun altro dipende dalla legge del tuo paese e dai suoi diritti. Mettetevi d'accordo nel team su chi può pubblicare cosa e cancella una registrazione quando la persona che vi compare lo chiede.
10. **Solo su una rete di cui ti fidi.** Disattiva l'app per il telefono mentre il PC è su un Wi-Fi pubblico.
