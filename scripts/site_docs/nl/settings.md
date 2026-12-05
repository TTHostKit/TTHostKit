# Overzicht van alle instellingen

Elke instelling staat op de pagina **Settings** en wordt opgeslagen zodra je haar wijzigt. Deze pagina wordt gegenereerd uit `tthostkit/settings_schema.py`.

**Per account** ingestelde waarden kun je voor één account overschrijven onder **Accounts → Overrides**. **Herstart** betekent dat de wijziging pas werkt nadat je de app opnieuw hebt gestart.

## General

| Setting | Default | Notes |
|---|---|---|
| Language | auto | De taal van de app. De knop English ernaast schakelt altijd terug naar het Engels. |
| Theme | Dark | Donkere of lichte kleuren. 'Follow Windows' volgt je Windows-instelling. |
| Sidebar | Pinned open | Pinned houdt het menu open. Auto-hide verkleint het tot pictogrammen en opent het als je erheen wijst. |
| Sidebar side | Follow the language | Zet het menu links of rechts. 'Follow the language' zet het rechts voor Arabisch en Urdu en anders links. |
| Back and Forward bar | On | Toont waar je vandaan kwam, met Back en Forward rechtsboven. Alt+Left, Alt+Right en de zijknoppen van de muis werken ook. |
| Start with Windows | On | Opent TT HostKit automatisch als je je bij Windows aanmeldt, zodat je nooit een live mist. |
| Start minimised to tray | On | Als de app met Windows start, wacht ze rustig in het systeemvak in plaats van een venster te openen. |
| Close button hides to tray | Off | Aan: X verbergt het venster in het pictogram in het systeemvak en blijft kijken. Uit: X sluit de app helemaal af. |
| Ask before quitting | Off | Vraagt 'Are you sure?' voordat de app stopt, zodat je het kijken niet per ongeluk stopzet. |
| Log level | Info | Hoeveel detail op de pagina Logs terechtkomt. Laat het op Info staan, tenzij je een probleem meldt. |
| Browse | On | Toont Browse in het menu. Zet uit als je nooit TikTok in de app bekijkt; er wordt niets verwijderd. |
| Analytics | On | Toont Analytics in het menu. Zet uit als je alleen lives opneemt; er wordt niets verwijderd. |
| Search | On | Toont Search in het menu. Zet uit als je nooit in chats en personen zoekt; er wordt niets verwijderd. |
| Activity | On | Toont Activity in het menu. Zet uit als je de lijst met gebeurtenissen niet leest; ze worden nog steeds bewaard. |
| Recordings | On | Toont Recordings in het menu. Zet uit als je geen lives opneemt; bestanden die al zijn opgeslagen blijven staan. |
| Live co-pilot | On | Toont de Co-pilot-knoppen op Analytics en in de live viewer. Zet uit als je zelf nooit live gaat; er wordt niets verwijderd. |

## Monitoring

| Setting | Default | Notes |
|---|---|---|
| Profile check interval | 900 s | Hoe vaak het profiel van elke persoon wordt gecontroleerd op nieuwe volgers en wijzigingen in naam, bio en foto. _(per account)_ |
| Posts check interval | 1200 s | Hoe vaak er wordt gezocht naar nieuwe video's en fotoposts. _(per account)_ |
| Stories check interval | 1800 s | Hoe vaak er wordt gezocht naar nieuwe stories. Stories verdwijnen na 24 uur, dus elke 30 minuten is ruim genoeg. _(per account)_ |
| Follower / following list interval | 86400 s | Hoe vaak de lijsten met volgers en gevolgde accounts opnieuw worden gelezen. Ze zijn groot, dus één keer per dag is verstandig. _(per account)_ |
| Live check interval | 60 s | Hoe vaak wordt gecontroleerd of iemand live is gegaan. Korter betekent snellere meldingen maar meer verkeer. _(per account)_ |
| Check more often near usual live times | On | Rond het tijdstip waarop een account gewoonlijk live gaat, wordt twee keer zo vaak gecontroleerd (nooit onder de 30 seconden). _(per account)_ |
| Jitter | 20 % | Voegt een beetje willekeur toe aan elk controletijdstip, zodat de app minder als een robot werkt. |
| Stagger between accounts | 8 s | Spreidt de eerste controles bij het starten van de app, in plaats van iedereen tegelijk te controleren. |
| Concurrent requests | 3 | Hoeveel controles tegelijk mogen lopen. Lager is vriendelijker voor je verbinding. |
| Request timeout | 30 s | Hoe lang er op antwoord van TikTok wordt gewacht voordat die controle wordt opgegeven. |
| Backoff base | 60 s | Wacht na een mislukte controle zo lang voordat het opnieuw wordt geprobeerd. De wachttijd verdubbelt bij elke mislukking. |
| Backoff ceiling | 600 s | De langste tijd die de app tussen pogingen wacht als er steeds iets misgaat. |
| Alert after consecutive failures | 5 | Meldt het als een account zoveel controles achter elkaar is mislukt. |
| Follower milestone step | 1000 | Meldt het als het aantal volgers een ronde stand passeert, bijvoorbeeld elke 1.000. Zet op 0 om uit te schakelen. _(per account)_ |
| Minimum gap between history points | 600 s | Hoe vaak er een punt in de volgersgrafiek wordt opgeslagen als er niets is veranderd. Wijzigingen worden altijd opgeslagen. |

## Live

| Setting | Default | Notes |
|---|---|---|
| Auto-connect to live chat | On | Als iemand live gaat, sluit de app stilletjes aan bij de chat (zonder login) om reacties, cadeaus en gasten te loggen. _(per account)_ |
| Auto-open live viewer | Off | Opent het venster van de live viewer automatisch zodra iemand live gaat. _(per account)_ |
| Auto-record lives | Off | Neemt elke live automatisch op in een videobestand op je pc. _(per account)_ |
| Viewer starts muted | On | De live viewer opent zonder geluid. Klik op de luidspreker om het geluid aan te zetten. |
| Viewer volume | 60 % | Beginvolume van de live viewer. |
| Stream quality | Best available | Videokwaliteit voor kijken en opnemen. Lager gebruikt minder internet en schijfruimte. |
| Save chat logs | On | Bewaart een kopie van de chat, cadeaus en gasten van elke live, zodat je ze later kunt lezen. _(per account)_ |
| Log viewer joins | Off | Logt ook iedereen die de live binnenkomt. Handig om mensen te herkennen, maar maakt de logs veel groter. |
| Chat lines kept in viewer | 2000 | Hoeveel chatberichten de viewer op het scherm houdt. Oudere scrollen weg. |
| Reconnect attempts | 5 | Als de verbinding met de live wegvalt terwijl de host nog live is, probeert de app zo vaak opnieuw verbinding te maken. |
| End-of-live grace | 90 s | Wacht na het wegvallen van de verbinding zo lang voordat wordt besloten dat de live echt is afgelopen. |
| Chat keywords to alert on | auto | Woorden of namen om op te letten in live chats, gescheiden door komma's. Je krijgt een melding als er een wordt gezegd. _(per account)_ |
| Keyword alert cooldown | 120 s | Na een melding over een trefwoord blijft de app zo lang stil over hetzelfde woord in dezelfde live. |
| ffmpeg | auto | Het gratis hulpprogramma dat lives opneemt. Laat het leeg en de app vindt het zelf. |
| Recordings to keep per account | 0 recordings | Alleen de nieuwste opnames van elk account blijven bewaard; oudere gaan naar de Prullenbak. 0 bewaart ze allemaal. _(per account)_ |
| Make recordings smaller | Off: keep as recorded | Codeert de opname na afloop van een live opnieuw, zodat ze minder ruimte inneemt. Gebruikt een tijdje de processor van de pc. _(per account)_ |
| Custom: quality number | 29 | Voor Custom. 18 is bijna zoals opgenomen, 40 is heel klein en zacht. 26 tot 32 past bij de meeste lives. _(per account)_ |
| Custom: picture size | Keep the size | Voor Custom. Maakt het beeld zelf kleiner, wat de meeste ruimte bespaart. _(per account)_ |
| Encode with | H.265: smallest | H.265 geeft het kleinste bestand. H.264 is groter maar speelt overal af, ook op oude telefoons en in oude editors. |
| Recording format | MP4 (remux after) | Bestandstype voor opnames. MP4 speelt overal af. TS is het ruwe bestand en het veiligst als de pc crasht. |
| Maximum recording length | 6.0 h | Stopt een opname na zo lang, zodat een vergeten live je schijf niet volzet. _(per account)_ |
| Stop recording below free space | 5.0 GB | Stopt met opnemen als je schijf zo dicht bij vol komt. |
| Warn when free space is below | 10.0 GB | De opnamestatus waarschuwt als de schijf met opnames minder vrije ruimte heeft dan dit, voordat het opnemen moet stoppen. |

## Guests & audience

| Setting | Default | Notes |
|---|---|---|
| Detect guests in watched rooms | On | Toont wie er in lives met meerdere gasten bij de host in beeld komt. _(per account)_ |
| Alert on every guest | Off | Melding bij elke gast. Uit: alleen een melding als iemand die je volgt als gast meedoet. |
| Resolve guest names | On | Zet namen bij gasten door ze te koppelen aan mensen uit de chat of uit eerdere lives. |
| Audience spotting | On | Let in live chats op de mensen die je belangrijk vindt en meldt het als ze opduiken. |
| Spot watched accounts in audiences | On | Herkent ook de accounts van je lijst Accounts als ze in iemand anders' live verschijnen. |
| Extra people to spot | auto | Andere @usernames om in lives op te letten, gescheiden door komma's. Je hoeft ze niet te volgen. |
| Spot alert cooldown per person/room | 1800 s | Na het herkennen van iemand wacht de app zo lang voordat er opnieuw over die persoon in dezelfde live wordt gemeld. |

## Followers & following

| Setting | Default | Notes |
|---|---|---|
| Cache follower and following lists | On | Bewaart een kopie van wie elk account volgt en door wie het wordt gevolgd, zodat je kunt zoeken en wijzigingen kunt zien. _(per account)_ |
| Cache followers | On | Neemt de lijst van mensen die hen volgen mee. _(per account)_ |
| Cache following | On | Neemt de lijst van mensen die zij volgen mee. _(per account)_ |
| Most people kept per list | 20000 | Stopt met het lezen van een lijst na zoveel mensen. Enorme lijsten kosten veel tijd en veel verzoeken. _(per account)_ |
| Pause between pages | 1.5 s | Korte pauze tussen elke pagina van een lijst, zodat TikTok niet te snel wordt aangesproken. |

## Insights & clips

| Setting | Default | Notes |
|---|---|---|
| Value of one diamond | 0.005 | Ongeveer wat één cadeaudiamant oplevert, gebruikt voor de schatting van de inkomsten. Echte uitbetalingen verschillen. _(per account)_ |
| Currency symbol | $ | Het geldsymbool naast de schattingen van inkomsten. _(per account)_ |
| Clip lead-in | 15 s | Hoeveel video er voor een hoogtepunt wordt bewaard als je een clip maakt. |
| Clip lead-out | 20 s | Hoeveel video er na een hoogtepunt wordt bewaard als je een clip maakt. |
| Clip export | Instant, lossless | Instant is snel en behoudt de volle kwaliteit, maar kan een seconde te vroeg beginnen. Frame-accurate is exact maar trager. |
| Chat subtitle display time | 4.0 s | Hoe lang elk chatbericht in beeld blijft in geëxporteerde chatondertitels. |
| Gone quiet after | 3 lives | Een topsteuner wordt als 'gone quiet' gemarkeerd na zoveel van je lives achter elkaar te hebben gemist. |
| Follower attribution window | 172800 s | Een nieuwe of verloren volger wordt toegeschreven aan de laatste live of post binnen deze tijd ervoor. |
| Highlight reel length | 60 s | Ongeveer hoe lang de automatische hoogtepuntenfilm moet zijn. |
| Captions on reel moments | On | Toont een korte ondertitel bij elk moment in de film, zoals 'Gift burst'. |
| Vertical reel (9:16) | On | Maakt de film staand (9:16) voor TikTok, Reels en Shorts. Uit behoudt de vorm van de opname. |

## Goals & reports

| Setting | Default | Notes |
|---|---|---|
| Monthly diamond goal | 0 | Analytics toont je tempo ten opzichte van dit doel. 0 = geen doel. Elk account kan een eigen doel hebben. _(per account)_ |
| Monthly follower goal | 0 | Nieuwe volgers die je in een maand wilt krijgen. 0 = geen doel. Elk account kan een eigen doel hebben. _(per account)_ |
| Make a monthly report | On | Begin van elke maand wordt voor elke host die live ging een rapport van één pagina over de maand ervoor opgeslagen. |
| Tell me about unusual lives | On | Na een live: een record, een topgever die na een tijd terug is, of een live ver onder je gebruikelijke niveau. |
| Raise the live goal when it is reached | Off | Het doel van de co-pilot gaat telkens met de stap hieronder omhoog als je het haalt. _(per account)_ |
| Raise it by | 25 % | Hoeveel hoger het volgende doel is. _(per account)_ |
| Never raise it past | 0 | 0 = geen limiet. _(per account)_ |
| Show take-home money | Off | Voegt naast de geschatte waarde toe wat je overhoudt na het aandeel van het platform en de vergoeding van je agentschap. _(per account)_ |
| Platform's share | 0.0 % | Het deel van de waarde van een diamant dat het platform houdt. 0 als je diamantwaarde al is wat je ontvangt. _(per account)_ |
| Agency's fee | 0.0 % | Wordt ingehouden op wat overblijft na het aandeel van het platform. _(per account)_ |
| Show the forecast | On | Een schatting van de diamanten voor de uren die je plant, op Analytics → Overview. |
| Hours I plan to go live | 10.0 h | De prognose geldt voor zoveel uur. _(per account)_ |
| Base it on my last | 12 lives | Hoeveel recente lives de schatting gebruikt. |
| Ideal length: lives needed | 2 lives | Een deel van een live wordt pas beoordeeld als minstens zoveel lives zo lang duurden. |
| Ideal length: tailing off means | 40 % | Het tempo is afgenomen als het onder dit aandeel van je beste deel blijft. |
| Hosts side by side: measures | auto | Laat leeg voor alles. Kies uit: lives, hours, diamonds, value, rate, gifters, peak, viewers, comments, follows. |
| Rival to compare with | auto | De @username van een andere host die deze app volgt. Leeg = de gevolgde host met wie je de meeste kijkers deelt. _(per account)_ |
| Posts: a live counts as following if within | 24 h | Uren tussen een post en het begin van de volgende live. |
| Posts: compare with my last | 10 lives | Je gebruikelijke niveau is het middelste tempo van zoveel lives ervoor. |
| Posts: a gap needs at least | 2 posts | Een tussentijd tussen posten en live gaan wordt pas de beste genoemd bij zoveel posts. |
| Posts: your usual needs at least | 5 posts | Een post heet boven of onder je gebruikelijke niveau alleen als minstens zoveel andere posts op dezelfde leeftijd een meting hebben. |
| Posts: a best day or hour needs at least | 3 posts | Een dag of een uur heet pas de beste tijd om te posten als er minstens zoveel posts zijn. |
| Posts: taking off means | 3.0 times usual | Een recente post stijgt als zijn weergaven zoveel keer het gebruikelijke niveau van het account op dezelfde leeftijd bereiken. Lager meldt vaker. _(per account)_ |
| Best times: diamonds per viewer hour | On | Voegt deze maat toe aan de heatmap Best times. |
| Message for a supporter gone quiet | Hi {name}, we have missed you in {host}'s lives. Hope to see you again soon! | Wordt naar het klembord gekopieerd zodat je het zelf kunt versturen. Je kunt {name}, {username}, {host} en {days} gebruiken. _(per account)_ |

## Live helpers

| Setting | Default | Notes |
|---|---|---|
| Warn when the room is emptying | On | De co-pilot waarschuwt als kijkers of chat snel afnemen. |
| Warn at a fall of | 30 % | Hoe groot een daling in kijkers of chat moet zijn om als dip te tellen. |
| Measured over | 120 s | De periode waarover de daling wordt gemeten. |
| Then stay quiet for | 300 s | Zodat één dip niet steeds opnieuw waarschuwt. |
| Watch | Viewers and chat | Of het aantal kijkers, het chattempo of beide worden bekeken. |
| Tell me when a top supporter arrives | On | Wordt op de co-pilot getoond als iemand uit de segmenten hieronder je live binnenkomt. |
| Which supporters | Whale, Regular | Segmenten uit Analytics → Gifters: Whale, Regular, New, Lapsed, One-time, Occasional. |
| Sound | No sound | Een geluid als een topsteuner binnenkomt, afgespeeld op deze pc. |
| Show the battle gap | On | Onder de battlebalk: het verschil, hoe snel elke kant scoort en wat je nodig hebt om gelijk te komen. |
| Highlight the last | 30 s | De slotseconden van een battle worden uitgelicht. |
| Scoring rate measured over | 30 s | De scoretempo's onder de battlebalk worden over zo lang gemiddeld. |
| Hide repeated messages | On | Een bericht dat te vaak wordt herhaald, blijft buiten de lijsten van de co-pilot. |
| Repeated at least | 3 times | Hoe vaak hetzelfde bericht moet verschijnen voordat het wordt verborgen. |
| Within | 60 s | De herhalingen moeten binnen zo lang plaatsvinden. |
| My warn words | auto | Je eigen lijst. De co-pilot markeert een reactie die er een bevat. Het zegt niets over de regels van TikTok. |
| Moderator view | Off | De co-pilot zonder geldbedragen, voor iemand die in de ruimte helpt. |
| Panels to show | alerts, questions, returning, first, goal | Een van: alerts, questions, returning, first, goal. |
| Digest after every live | On | Beste momenten, grootste uitvallers, nieuwe topgevers en een paar suggesties, opgeslagen als een live eindigt. |
| Top moments to list | 5 | Hoeveel van de beste momenten van de live het overzicht noemt. |
| Drop-offs to list | 3 | Hoeveel van de grootste dalingen in kijkers het overzicht noemt. |
| A drop-off is a fall of | 20 % | Kijkers die van de ene minuut op de andere zoveel dalen. |
| Top gifters to check for new faces | 5 | Het overzicht noemt iedereen die nieuw is onder zoveel topgevers. |
| Overlays for OBS | Off | Biedt vijf browserbronpagina's aan, alleen op deze pc: doelbalk, gifterranglijst, recente cadeaus, pollresultaten en winnaar van een weggeefactie. _(herstart)_ |
| Port | 8765 | De pagina's staan op http://127.0.0.1:<port>/ op deze pc. _(herstart)_ |
| Leaderboard rows | 5 | Hoeveel gevers de ranglijst-overlay toont. |
| Recent gifts shown | 6 | Hoeveel van de laatste cadeaus de overlay met recente cadeaus toont. |
| Gift-tier triggers | Off | Schrijft een regel naar Triggers/events.jsonl en naar de overlayserver als een cadeau een niveau bereikt, voor andere programma's. |
| Tiers (diamonds) | 100, 1000, 5000 | Een cadeau activeert het hoogste niveau dat het haalt. |
| Remind me before a planned live | 15 min | Een melding zo lang voor een blok in je weekplan (co-pilot → Before you go live). 0 = geen herinneringen. |
| Speak alerts during a live | Off | Zolang de co-pilot voor een live open is, spreekt de pc de hieronder gekozen gebeurtenissen uit. Er wordt niets naar de live zelf gestuurd. |
| Mute voice alerts for now | Off | Dempt spraak en geluiden zonder je keuzes te wijzigen. De luidsprekerknop op de co-pilot doet hetzelfde. |
| A gift arrives | Say it | Wat er gebeurt als een cadeau van de hieronder genoemde waarde of meer binnenkomt: de afzender en de naam worden uitgesproken, of er klinkt een kort geluid. |
| Only gifts worth at least | 100 diamonds | Kleinere cadeaus blijven stil, zodat een stroom rozen niet over je heen praat. |
| A top supporter arrives | Say it | Als iemand uit je gekozen segmenten (Supporter arrives, hierboven) binnenkomt: 'Maya is here', of een kort geluid. |
| A new follower | Nothing | Als iemand tijdens de live volgt. Standaard uit: in een drukke live is het veel gepraat. |
| A question in chat | Nothing | Als een reactie op een vraagteken eindigt, wordt ze voorgelezen. Standaard uit. |
| Voice volume | 80 % | Hoe hard de stem klinkt. Geluiden gebruiken het volume van je systeem. |
| Voice speed | 0 | 0 is de normale snelheid van de stem. Lager is langzamer, hoger is sneller. |
| Voice | auto | De naam van een geïnstalleerde stem. Leeg = de standaardstem van je systeem. Kies uit een lijst in Voice alerts van de co-pilot. |
| Pause between lines | 1.5 s | Stilte na elke uitgesproken regel, zodat meldingen nooit door elkaar lopen. |
| Lines that may wait | 5 | Als er meer regels wachten dan dit, wordt de oudste laten vallen, zodat een cadeau-storm nooit minutenlang praat. |

## Live co-pilot

| Setting | Default | Notes |
|---|---|---|
| Goal | Diamonds | Wat de voortgangsbalk in het venster van de co-pilot tijdens een live telt. |
| Goal target | 1000 | Het getal dat je in één live wilt halen. 0 verbergt de doelbalk. |
| Question stays open for | 180 s | Hoe lang een onbeantwoorde vraag op de co-pilot blijft staan voordat ze verdwijnt. |
| Window opacity | 92 % | Hoe doorzichtig het venster van de co-pilot is, zodat je het boven andere apps kunt houden. |
| Text size | 13 px | Grootte van de tekst in het venster van de co-pilot. |
| Open when my account goes live | Off | Opent de co-pilot automatisch als het account hieronder live gaat. |
| My account | auto | Je eigen @username. De co-pilot behandelt dit account als de host. |

## Weekly digest

| Setting | Default | Notes |
|---|---|---|
| Make a weekly digest | On | Maakt één keer per week een samenvatting van één pagina over groei, beste live, topsteuners en beste tijd. |
| Day | Monday | Op welke dag het weekoverzicht wordt gemaakt. |
| Time | 09:00 | Hoe laat het weekoverzicht wordt gemaakt. |
| Send headline to phone | On | Stuurt de kerncijfers ook naar je telefoon, als telefoonmeldingen aan staan. |
| Open the digest when it is ready | Off | Opent de overzichtspagina in je browser zodra ze is gemaakt. |

## Posts

| Setting | Default | Notes |
|---|---|---|
| Track posts | On | Let op nieuwe video's en fotoposts. _(per account)_ |
| Auto-download new posts | On | Slaat elke nieuwe post op je pc op zodra hij verschijnt. _(per account)_ |
| Download existing posts at first check | Off | Slaat ook de posts op die er al waren toen je het account toevoegde. _(per account)_ |
| Track stories | On | Let op nieuwe stories. _(per account)_ |
| Auto-download stories | On | Slaat stories op je pc op voordat ze na 24 uur verdwijnen. _(per account)_ |
| Posts examined per check | 30 | Hoeveel van de nieuwste posts bij elke controle worden bekeken. 30 is ruim voldoende, tenzij iemand veel post. |
| yt-dlp format | bv*+ba/b | Geavanceerd: welke videokwaliteit het downloadprogramma kiest. Laat het zoals het is, tenzij je weet dat je het moet wijzigen. |
| gallery-dl fallback for photo posts | On | Gebruikt een tweede downloadprogramma voor fotoslideshows als het eerste het niet kan. |
| Download timeout | 600 s | Geeft één download op als hij langer duurt dan dit. |
| Download sub-folder | {handle} | Hoe downloads in mappen worden gesorteerd, bijvoorbeeld één map per account. |
| Latest posts shown for an account | 12 posts | Hoeveel posts het Overview van een account eerst toont. Meer voegt telkens hetzelfde aantal toe. Elk account kan een eigen waarde hebben. _(per account)_ |
| Track post performance | On | Legt de weergaven en likes van elke recente post in de loop van de tijd vast, zodat je kunt zien hoe snel hij groeide. _(per account)_ |
| Sample views and likes every | 3600 s | Hoe vaak weergaven en likes worden genoteerd. Ze worden tijdens de normale controle van posts gelezen. _(per account)_ |
| Track each post for | 14 days | Posts die ouder zijn dan dit worden niet meer gemeten. |

## Notifications

| Setting | Default | Notes |
|---|---|---|
| Alerts on | On | Uit: geen pop-ups en geen telefoonmeldingen. Elk account kan afzonderlijk worden uitgezet; de activiteit wordt nog steeds vastgelegd. _(per account)_ |
| Windows toasts | On | Toont pop-upmeldingen op deze pc. |
| Toast sound | On | Speelt een geluid bij elke pop-up. |
| Which sound | Windows default | Het geluid dat een melding afspeelt. Elk account kan een eigen geluid hebben, zodat je weet wie het is zonder te kijken. _(per account)_ |
| My own sound file | auto | Een .wav-bestand om af te spelen als 'My own sound file' is gekozen. Elk account kan een eigen bestand hebben. _(per account)_ |
| ntfy push to phone | Off | Stuurt meldingen naar je telefoon met de gratis ntfy-app. Scan de QR-code hierboven om het in te stellen. |
| ntfy server | https://ntfy.sh | De te gebruiken ntfy-dienst. Laat ntfy.sh staan, tenzij je een eigen server draait. |
| ntfy topic | auto | De naam van je privékanaal voor telefoonmeldingen. Iedereen die hem kent kan ze lezen, dus houd hem geheim. |
| ntfy access token | auto | Alleen nodig als je een eigen ntfy-server met wachtwoord draait. |
| Attach cover/avatar images | On | Voegt de profielfoto of de videocover toe aan telefoonmeldingen. |
| Discord alerts for a team | Off | Stuurt de meldingen die onder Events zijn aangevinkt naar een Discord-kanaal. Iedereen in dat kanaal kan ze lezen. |
| Discord webhook link | auto | Plak de webhooklink uit de instellingen van het kanaal (Integrations, Webhooks). Houd hem privé: hiermee kan iedereen daar posten. |
| Telegram alerts for a team | Off | Stuurt de meldingen die onder Events zijn aangevinkt via je eigen bot naar een Telegram-chat. Iedereen in die chat kan ze lezen. |
| Telegram bot token | auto | De token die BotFather je voor je bot gaf. Houd hem privé: hiermee kan iedereen als de bot versturen. |
| Telegram chat ID | auto | Het nummer van de chat of groep waarin de bot post (dat van een groep begint met -), of een openbaar @channelname. |
| Do not disturb | Off | Dempt elke melding. Alles wordt nog steeds in Activity vastgelegd. |
| Quiet hours | Off | Schakelt stille uren in, bijvoorbeeld 's nachts. |
| Quiet from | 23:00 | Wanneer de stille uren beginnen. |
| Quiet until | 07:30 | Wanneer de stille uren eindigen. |
| During quiet hours | Deliver silently | Wat er tijdens stille uren gebeurt: meldingen komen stil binnen, worden achtergehouden, of alleen lives komen door. |
| Toast 'Mute' button duration | 60 min | Hoe lang de knop Mute op een pop-up meldingen dempt. |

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
| Phone app | Off | Biedt een telefoonformaat van TT HostKit aan telefoons die je koppelt door een code te scannen. Alleen op je eigen wifi; standaard uit. |
| Let the phone make changes | On | Aan: een gekoppelde telefoon kan pauzeren, controleren, opnemen en accounts toevoegen. Uit: hij kan alleen kijken. Verwijderen kan nooit. |
| Port | 8787 | De poort waarop de telefoon-app wordt aangeboden. Windows vraagt misschien één keer om dit op privénetwerken toe te staan: zeg ja. |
| Pairing key | auto | Het geheim in de koppelcode. Iedereen op je wifi die het heeft kan de telefoon-app openen, dus houd het privé. |
| Show notes about viewers in the phone app | Off | Aan: notities over kijkers worden in de telefoon-app getoond aan iedereen die is gekoppeld. Uit: ze staan alleen op deze pc. |
| View-only people may write notes | Off | Aan: mensen met alleen-kijken kunnen ook kijkersnotities en overdrachtsnotities schrijven. Ze kunnen nog steeds niets anders wijzigen. |

## Capture

| Setting | Default | Notes |
|---|---|---|
| Screenshot shortcut | Ctrl+Shift+S | Werkt in elk venster van de app. Leeg = geen sneltoets. |
| Copy each screenshot to the clipboard | On | Klaar om in een chat of een editor te plakken. |
| Screenshots folder | auto | Leeg = <data>/Screenshots. Daarin staat één map per account. |
| Record shortcut | Ctrl+Shift+R | Start en stopt een opname van het voorste venster. Leeg = geen sneltoets. |
| Record sound | On | Wat de pc afspeelt (de live of de replay zoals je hem hoort) komt in de opname. |
| Recording shape | As the window | Bij een vaste vorm past het venster binnen dat kader. |
| Save the last | 30 s | Hoeveel van een live de sneltoets 'Save the last seconds' uit de lopende opname knipt. |
| Save the last seconds shortcut | Ctrl+Shift+L | Leeg = geen sneltoets. |
| Card size | 9:16 vertical, 1080x1920 (TikTok, Reels, Shorts) | De vorm van deelkaarten en geanimeerde kaarten. |
| Show the TikTok safe-zone guide | Off | Markeert waar de eigen knoppen en het onderschrift van TikTok staan, in presentatiemodus en op kaartvoorbeelden. Nooit in een opgeslagen bestand. |
| Presentation mode shortcut | Ctrl+Shift+P | Leeg = geen sneltoets. Esc verlaat de presentatiemodus altijd. |
| Text size in presentation mode | 125 % | Grotere tekst leest beter op een telefoon. 100 % is de normale grootte. |
| Stamp captures with the brand | On | Voegt een smalle strook met de foto van de host, de naam en jouw vermelding toe onder screenshots, paneelafbeeldingen en opnames van die host. _(per account)_ |
| Brand colour | #7C6CFF | Een kleur als #RRGGBB. Gebruikt op kaarten en de stempel. _(per account)_ |
| Second brand colour | #22D3EE | Een kleur als #RRGGBB. _(per account)_ |
| Editor's credit | auto | Bijvoorbeeld: Edit by @yourname. Klein getoond op kaarten en de stempel. _(per account)_ |
| Hashtags for captions | #tiktoklive #live | Wordt aan elk voorgesteld bijschrift toegevoegd. _(per account)_ |

## TikTok account

| Setting | Default | Notes |
|---|---|---|
| Use my sign-in for checks | Off | Laat controles en downloads zien wat je account kan zien. Uit is het veiligst: TikTok kan accounts beperken die door hulpprogramma's worden gebruikt. |

## Network

| Setting | Default | Notes |
|---|---|---|
| Proxy | auto | Laat leeg als je VPN de hele pc dekt. Vul dit alleen in als je een proxy-app gebruikt. _(herstart)_ |
| Browser impersonation | Chrome | Welke browser de app nabootst als ze met TikTok praat. Chrome werkt het best. |
| Pause checks while offline | On | Als TikTok niet bereikbaar is (bijvoorbeeld omdat de VPN uit staat), pauzeert de app de controles in plaats van fouten op te stapelen. |
| Offline retry | 20 s | Hoe vaak er tijdens offline wordt getest of TikTok weer bereikbaar is. |

## Storage

| Setting | Default | Notes |
|---|---|---|
| Data folder | auto | Hoofdmap voor de gegevens van de app. Laat leeg voor de standaardlocatie van Windows. _(herstart)_ |
| Downloads folder | auto | Waar opgeslagen posts en stories naartoe gaan. Laat leeg om ze in de gegevensmap te houden. _(herstart)_ |
| Recordings folder | auto | Waar opgenomen lives naartoe gaan. Kies een grote schijf als je veel opneemt. _(herstart)_ |
| Chat logs folder | auto | Waar opgeslagen live chats naartoe gaan. _(herstart)_ |
| Keep logs for | 14 days | Oude logbestanden worden na zoveel dagen verwijderd. |
| Keep cache for | 30 days | Tijdelijke bestanden (afbeeldingen, voorbeelden) worden na zoveel dagen gewist. |
| Keep activity for | 365 days | Items in Activity die ouder zijn dan dit worden verwijderd. |
| Clean up automatically | Off | Past de regels hieronder zelf een paar keer per dag toe. Uit: er wordt niets hieronder verwijderd totdat je zelf opruimt. |
| Keep recordings for | 0 days | Opnames die ouder zijn dan dit gaan naar de Prullenbak. 0 bewaart ze voor altijd. |
| Most space for recordings | 0 GB | Als opnames meer ruimte innemen dan dit, gaan de oudste eerst. 0 betekent geen limiet. |
| Keep saved posts for | 0 days | Opgeslagen posts en stories die ouder zijn dan dit gaan naar de Prullenbak. 0 bewaart ze voor altijd. |
| Keep chat and gifts of lives for | 0 days | Oudere lives verliezen hun chat en cadeaus, zodat ze uit Replay, Search en Insights verdwijnen. 0 bewaart ze voor altijd. |
| Keep clips for | 0 days | Clips en hoogtepuntenfilms die ouder zijn dan dit gaan naar de Prullenbak. 0 bewaart ze voor altijd. |
| Keep exports for | 0 days | Geëxporteerde bestanden die ouder zijn dan dit gaan naar de Prullenbak. 0 bewaart ze voor altijd. |
| Keep screenshots and app recordings for | 0 days | Screenshots, app-opnames en kaarten die ouder zijn dan dit gaan naar de Prullenbak. 0 bewaart ze voor altijd. |
| Keep follower history for | 0 days | Punten van de volgersgrafiek die ouder zijn dan dit worden verwijderd. 0 bewaart de hele geschiedenis. |
| Keep post view samples for | 0 days | Metingen van postweergaven die ouder zijn dan dit worden verwijderd. 0 bewaart ze allemaal. |
| Keep "no longer listed" followers for | 0 days | Mensen die uit een volgerslijst zijn verdwenen, worden na zoveel tijd vergeten. 0 bewaart ze voor altijd. |
| Keep remembered viewers for | 0 days | Kijkers die zo lang niet in een live zijn gezien, worden vergeten. 0 bewaart ze voor altijd. |

## Updates

| Setting | Default | Notes |
|---|---|---|
| Check GitHub for app updates | On | Controleert één keer per dag of er een nieuwere versie van TT HostKit is. |
| Install app updates automatically | Off | Installeert nieuwe versies zelf. Uit: je wordt eerst gevraagd. Ze wordt nooit tijdens een opname bijgewerkt. |
| Include pre-releases | Off | Biedt ook testversies aan voordat ze klaar zijn. Laat uit voor stabiliteit. |
| Auto-update tools | On | Houdt de downloadprogramma's actueel. TikTok verandert vaak, dus zo blijft alles werken. |
| Check every | 24 h | Hoe vaak er op updates wordt gecontroleerd. |
| Update yt-dlp | On | Houd het videodownloadprogramma actueel. |
| Update gallery-dl | On | Houd het fotodownloadprogramma actueel. |
| Update TikTokLive | Within 7.x only | Houd het livechatprogramma actueel. 'Within 7.x' voorkomt grote wijzigingen die functies kunnen breken. |
