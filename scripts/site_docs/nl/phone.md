# TT HostKit op je telefoon

Er zijn twee aparte dingen, en je kunt een van beide of allebei gebruiken. [Deel 3](#part-3-privacy-when-a-team-uses-it) is voor als andere mensen helpen bij je lives: wie wat kan zien, en goede gewoonten voor een team.

| | Telefoonmeldingen | Phone app |
|---|---|---|
| Wat het is | Een bericht op je telefoon op het moment dat er iets gebeurt | Een aanvulling op de app op je pc: TT HostKit zelf, in telefoonformaat, in elke browser |
| Gebruik het voor | "Nova is LIVE", nieuwe posts, een opname die klaar is | Dingen opzoeken, een live terugkijken met de chat, gevers, analyses, een opname starten |
| Werkt waar | Overal waar je telefoon internet heeft | Thuis, op dezelfde wifi als je pc |
| Nodig op de telefoon | De gratis **ntfy**-app | Niets om te installeren: alleen een browser. Een tablet of een andere computer werkt ook |
| Nodig op de pc | TT HostKit moet draaien | TT HostKit moet draaien |
| Instellen in | Settings → **Notifications** | Settings → **Phone app** |

In beide gevallen doet de pc al het werk. Als de pc uit staat of slaapt, of TT HostKit is gesloten, wordt er niets gecontroleerd en heeft geen van beide iets te tonen.

---

## Deel 1. Telefoonmeldingen

Meldingen worden verstuurd via **ntfy**, een gratis meldingsdienst. Je pc plaatst elke melding in een privékanaal en de ntfy-app op je telefoon toont haar.

### Instellen

1. Installeer **ntfy** op je telefoon vanuit de Play Store (Android) of de App Store (iPhone).
2. Open op je pc TT HostKit → **Settings** → **Notifications**. Bovenaan staat een code.
3. Tik in de ntfy-app op **+** en scan de code. Als de camera van je telefoon in plaats daarvan een webpagina opent, tik dan op die pagina op **Subscribe**.
4. Schakel terug op de pc **ntfy push to phone** in.
5. Druk op **Send test to phone**. Je telefoon hoort binnen een paar seconden te trillen.

### Zien zonder telefoon

Settings → Notifications → **See it on a phone** toont het vergrendelscherm van een telefoon met voorbeelden van de meldingen die je schakelaars zouden sturen, in de eigen woorden van de app. Er wordt niets verstuurd. Hoe het er precies uitziet hangt af van de telefoon; **Send test to phone** test een echte telefoon.

### Kies wat je telefoon bereikt

- **Welke gebeurtenissen.** Settings → Notifications heeft een rij voor elk soort gebeurtenis, met één schakelaar voor de pc en één voor de telefoon.
- **Welke accounts.** Open een account → de eigen instellingen → **Alerts on**, om één account het zwijgen op te leggen zonder de rest aan te raken.
- **Wanneer.** **Quiet hours** houdt meldingen 's nachts tegen; **Do not disturb** houdt alles tegen totdat je het uitzet.
- **Hoe luid.** Elke gebeurtenis heeft een prioriteit van 1 tot 5. De ntfy-app kan hoge prioriteiten anders behandelen, bijvoorbeeld door ze door de eigen niet-storen-stand van je telefoon te laten.

### Houd het privé

De kanaalnaam is lang en willekeurig, en werkt als een wachtwoord: **iedereen die hem kent kan je meldingen lezen**. Plaats geen screenshot van de code. Als hij mogelijk is uitgelekt, druk dan in Settings → Notifications op **New topic** en scan de nieuwe code.

Meldingen reizen via de dienst ntfy.sh op internet. Ze bevatten wat je in de melding ziet: de naam van het account en wat er gebeurde. Als je liever geen openbare dienst gebruikt, kan ntfy op je eigen server draaien; zet het adres daarvan in **ntfy server**.

### Telefoonmeldingen: als er iets misgaat

| Wat je ziet | Waarom | Wat je moet doen |
|---|---|---|
| De test komt nooit aan | De telefoon is niet geabonneerd op dit kanaal | Scan de code opnieuw in de ntfy-app en controleer of het kanaal in de lijst van de app overeenkomt met de link die op de pc wordt getoond. |
| De test komt aan, echte meldingen niet | De telefoonschakelaar van die gebeurtenis staat uit, of de meldingen van het account staan uit | Settings → Notifications: zet de telefoonkolom aan voor de gebeurtenissen die je wilt. Controleer de eigen **Alerts on** van het account. |
| Op bepaalde tijden komt er niets | Quiet hours of Do not disturb in TT HostKit | Settings → Notifications → **Quiet**. **Quiet** onderaan de zijbalk laat zien of Do not disturb aan staat. |
| Meldingen komen laat aan op Android | De telefoon bespaart batterij door ntfy in slaap te brengen | Android Settings → Apps → ntfy → Battery → **Unrestricted**. In ntfy kunnen de instellingen van het kanaal ook "instant delivery" gebruiken. |
| Meldingen komen zonder geluid aan | De meldingsinstellingen van de telefoon voor ntfy | Phone Settings → Notifications → ntfy: sta geluid toe. Controleer in ntfy of het kanaal niet is gedempt. |
| Helemaal niets, en de pc toont "ntfy failed" in Logs | De pc kan de ntfy-server niet bereiken | Controleer het internet van de pc. Als je een VPN of proxy gebruikt, controleer dan of die ntfy.sh toestaat. |
| Meldingen stopten na "New topic" | De telefoon luistert nog naar het oude kanaal | Scan de nieuwe code. Verwijder het oude kanaal in de ntfy-app. |

---

## Deel 2. De telefoon-app

Zet hem aan en je telefoon kan TT HostKit in zijn browser openen: geen app store, niets om te installeren, en er wordt niets naar internet gestuurd. Je telefoon praat alleen met je eigen pc.

Het is een **aanvulling** op de app op je pc, geen losse app met eigen gegevens. De pc doet nog steeds het kijken, opnemen en opslaan; de aanvulling is een venster erop. Omdat het een webpagina is die je pc aanbiedt, kan **elke moderne browser op je thuisnetwerk hem openen**: een telefoon, een tablet, een laptop of een andere pc.

### Wat je erin kunt doen

<table>
<tr>
<td><img src="images/phone_home.png" alt="The phone app's home: who is live now, quick buttons and recent activity"></td>
<td><img src="images/phone_replay.png" alt="A saved live on the phone: the recording with its chat in step"></td>
<td><img src="images/phone_insights.png" alt="Analytics on the phone: how gifting has gone over the period"></td>
<td><img src="images/phone_supporters.png" alt="Top supporters on the phone"></td>
</tr>
</table>

| Tab | Wat er staat |
|---|---|
| **Home** | Wie er nu live is, met een lopende klok. De knoppen Check all, Pause en Quiet. Daarna dezelfde onderdelen als het Dashboard op de pc, in de volgorde die je daar met **Customise** hebt gekozen: opgenomen en gemist, laatste live ten opzichte van gebruikelijk, deze week, supporters om te bedanken, resterende ruimte, volgerstrend, recente activiteit. |
| **Accounts** | Elk account dat je volgt. Open er een voor zijn volgerstrend, lives, laatste posts en zijn drie schakelaars: kijken, meldingen, elke live opnemen. Voeg een account toe met **+**. |
| **Replays** | Elke opgeslagen live. Open er een om **de opname af te spelen met de chat, cadeaus en battles die in de maat meescrollen**. Tik op een chatregel, hoogtepunt of gast om de video daarheen te laten springen. |
| **Insights** | De analyses van de pc: overzicht, doelen, geven, supporters, wie je moet terugwinnen, timing van cadeaus, battles, wat werkt, beste lengte, hoe elke post het deed, groei van posts, de beste tijd om te posten, de bedanklijst, inkomen per maand, uit TikTok Studio geïmporteerde cijfers en meer, over elke periode. |
| **More** | Alle activiteit met zoeken, zoeken over accounts en personen heen, gebruikte opslag, donker of licht, de taal en "Forget this phone". |

**Taal.** De telefoon-app staat in de taal van de app op de pc en verandert mee: kies die op de pc onder Settings → General → **Language**. Om één telefoon in een andere taal te zetten, open je op die telefoon **More → Language** en kies je er een; met **Same as the PC** ga je terug. Alleen die telefoon verandert en de keuze blijft erop bewaard. Cijfers en rapporten die op de pc worden berekend, blijven in de taal van de pc. Engels staat bovenaan de lijst en wordt altijd als "English" geschreven. Arabisch en Urdu worden van rechts naar links weergegeven. De vertalingen zijn door een machine gemaakt en nog niet gelezen door moedertaalsprekers; chat, namen en cadeaunamen worden getoond zoals TikTok ze verstuurt.

Als een account live is, opent een tik erop op Home zijn **live room**: kijkers, diamanten, likes en cadeaus terwijl ze veranderen, de topgevers tot nu toe, de chat zoals hij binnenkomt, en knoppen voor **Record** en **Mark moment**.

### Wat je nodig hebt

- TT HostKit 2.1 of nieuwer, geopend op je pc. Een link voor elke helper, alleen-kijken-toegang en gedeelde notities vragen 2.2.
- De telefoon en de pc op **dezelfde wifi of hetzelfde thuisnetwerk**.
- Een moderne browser: Chrome op Android, Safari op iPhone of iPad, of Edge, Chrome of Safari op een andere computer.

### Koppel je telefoon

1. Op de pc: **Settings** → **Phone app** → zet **Phone app** aan.
2. Als Windows een blauw **Windows Defender Firewall**-venster toont, vink dan **Private networks** aan en druk op **Allow access**. Hierdoor kan je telefoon de pc bereiken; laat "Public networks" uitgevinkt.
3. Bovenaan die pagina verschijnt een code. Richt de **camera** van je telefoon erop en tik op de link die verschijnt.
4. TT HostKit opent in de browser van de telefoon. Die telefoon is nu gekoppeld en blijft gekoppeld.

Elke telefoon wordt één keer gekoppeld. Om nog een telefoon of een tablet te koppelen, scan je dezelfde code erop.

### Open hem op een tablet of een andere computer

Een tablet koppelt zoals een telefoon: scan de code met de camera. Een computer heeft geen camera om te richten, dus gebruik de link.

1. Op de pc waarop TT HostKit draait: Settings → Phone app → **Copy link**.
2. Stuur de link naar jezelf, bijvoorbeeld in een e-mail of een notitie die alleen jij kunt lezen.
3. Open de link op de andere computer in zijn browser. Hij is nu gekoppeld, net als een telefoon.

De andere computer moet op hetzelfde netwerk zitten. De link bevat de koppelsleutel, dus stuur hem alleen naar je eigen apparaten. Op een breed scherm blijft de aanvulling een nette kolom in het midden van het venster.

### Probeer het eerst op de pc

Settings → Phone app → **Try it on this PC** opent de telefoon-app in een venster van telefoonformaat op de computer, met je eigen gegevens. Je hebt geen telefoon nodig, dus het is een snelle manier om te zien wat hij doet en om een fout in de app te onderscheiden van een fout in het netwerk: als het hier werkt maar niet op de telefoon, ligt het aan de wifi, de firewall of een VPN (zie de tabel hieronder).

Het venster gebruikt Edge of Chrome als een van beide is geïnstalleerd, anders je gebruikelijke browser.

### Zet hem op je beginscherm

Hij opent dan op volledig scherm vanaf een pictogram, zoals elke andere app.

- **Android (Chrome):** tik rechtsboven op **⋮** → **Add to Home screen**.
- **iPhone (Safari):** tik op de knop **Share** → **Add to Home Screen**.

### Alleen kijken, of kijken en bedienen

Settings → Phone app → **Let the phone make changes** (onder **Advanced** op die pagina).

- **Aan:** de telefoon kan het controleren pauzeren en hervatten, nu controleren, meldingen stil zetten, een opname starten en stoppen, een moment markeren, een account toevoegen en de drie schakelaars van een account omzetten.
- **Uit:** de telefoon kan alleen kijken.

In beide gevallen **kan de telefoon niets verwijderen**, kan hij de andere instellingen van de app niet wijzigen en kan hij je bestanden niet zien: hij krijgt alleen afbeeldingen en video's die TT HostKit zelf heeft opgeslagen.

### Stuur één opname naar een telefoon

Druk op de pagina **Recordings** van de pc op de drie puntjes bij een opname → **Send to phone…** en scan de code met een gekoppelde telefoon op dezelfde wifi. De opname wordt daar afgespeeld en de browser van de telefoon kan haar opslaan. De code bevat geen sleutel: een telefoon die niet is gekoppeld, wordt eerst gevraagd te koppelen. Alleen opnames en clips kunnen zo worden verstuurd.

### Deel hem met helpers: een link voor elke persoon

De code bovenaan Settings → Phone app is **van jou**. Als anderen helpen bij de lives, geef hun dan niet je code: geef ieder een eigen link, met hun naam erop. Dan kun je zien wie er verbonden is, sommigen alleen laten kijken en één persoon stoppen zonder iemand anders te storen.

![Settings, Phone app: mensen die kunnen verbinden, ieder met eigen toegang](images/dark_phone_people.png)

![De telefoon-app voor een helper met alleen kijken](images/phone_view_only.png)

**Een persoon toevoegen**

1. Op de pc: Settings → Phone app → **People who can connect**.
2. Typ hun naam, kies **Full access** of **View only** en druk op **Add a person**.
3. Er verschijnen **één keer** een code en een link. Zij scannen de code met hun telefoon, of jij stuurt hun de link. Ze moeten op dezelfde wifi zitten als de pc.

De app bewaart van de sleutel van elke persoon alleen een versleutelde vorm, dus de link kan niet een tweede keer worden getoond. Als hij kwijt is, druk dan naast hun naam op **New link**; de oude link werkt meteen niet meer.

**Wat elk soort persoon kan doen**

| | Jij (je eigen code) | Full access | View only |
|---|---|---|---|
| Zien wie er live is, replays, chat, gevers, supporters, analyses, activiteit | Ja | Ja | Ja |
| De overdrachtsnotitie van een account lezen | Ja | Ja | Ja |
| De notities over kijkers lezen | Alleen als je dat aanzet | Alleen als je dat aanzet | Alleen als je dat aanzet |
| Pauzeren, nu controleren, meldingen stil zetten, opnemen, een moment markeren, een account toevoegen, de schakelaars van een account omzetten | Ja | Ja | **Nee** |
| Overdrachtsnotities schrijven, en notities over kijkers zodra die gedeeld zijn | Ja | Ja | Nee, tenzij je het toestaat |
| Iets verwijderen, andere instellingen wijzigen, je bestanden zien, mensen toevoegen of verwijderen | Nee. Dat gebeurt op de pc | Nee | Nee |

Een persoon met alleen kijken ziet bovenaan elk scherm **View only**, en de knoppen die iets veranderen ontbreken. De regel wordt bewaakt door de pc, niet door de pagina: een wijziging die vanaf een telefoon met alleen kijken wordt gestuurd, wordt geweigerd, wat die telefoon ook toont. Als je **Let the phone make changes** uitzet, stopt elke wijziging vanaf elke telefoon, die van jou ook, en dat geldt ook voor het schrijven van notities. Je eigen telefoon zegt dan onder **More** dat wijzigingen vanaf een telefoon op de pc zijn uitgeschakeld.

Het scherm van elke persoon zegt wie ze zijn: **More** → **Signed in as Maya · view only**.

**Een persoon wijzigen of verwijderen**

- **Hun toegang wijzigen:** kies naast hun naam Full access of View only. Het geldt vanaf hun eerstvolgende tik.
- **Hun een nieuwe link geven:** **New link**. De link die ze hadden werkt meteen niet meer.
- **Ze verwijderen:** de prullenbak naast hun naam, dan **Remove**. Hun link werkt niet meer en een telefoon die ze open hebben staan, wordt binnen seconden afgesloten. Notities die ze schreven blijven bewaard, met hun naam. Niemand anders wordt geraakt.

**New key** (naast je eigen code) wijzigt alleen je eigen code. Het verwijdert de mensen op de lijst niet: verwijder ze daar.

De lijst toont wanneer elke persoon voor het laatst verbond. Wijs die regel aan om het adres op je netwerk te zien waarvandaan ze kwamen.

### Notities die je team deelt

Er zijn twee soorten notities, en ze worden verschillend gedeeld.

- **Overdrachtsnotities** zijn voor het team. Iedereen die is gekoppeld kan ze altijd lezen.
- **Notities over kijkers** blijven op de pc. Geen telefoon kan ze lezen of schrijven totdat je **Show notes about viewers in the phone app** aanzet. Het staat standaard uit, zodat notities die je voor je eigen ogen schreef niet per ongeluk aan helpers worden getoond.

**Een notitie over een kijker.** Als je dat hebt aangezet, open je in de telefoon-app een supporter (een account → **Supporters** → een persoon) om de notitie over hen te lezen, en te schrijven als je dat mag: een verjaardag, wat ze leuk vinden, wat is beloofd. Het is dezelfde notitie die de app op de pc toont als je die supporter opent, en de pc zegt welke het is: "Private note (only on this PC)" of een notitie die gekoppelde mensen kunnen lezen. Eronder staat wie haar het laatst wijzigde en wanneer, bijvoorbeeld "Last edited by Maya, 2 h ago", en **History** toont elke eerdere versie. Een klein potlood naast een naam in de lijst Supporters betekent dat die persoon een notitie heeft.

Als twee mensen op hetzelfde moment dezelfde notitie wijzigen, is de latere opslag degene die wordt getoond. De eerdere tekst is **niet verloren**: hij staat in History, en de persoon die als tweede opsloeg, krijgt te horen dat de notitie veranderde terwijl hij of zij schreef. Op de pc vraagt de app eerst: als iemand een notitie over een kijker wijzigde terwijl je hem open had, toont ze hun notitie en de jouwe en wordt er niets opgeslagen totdat je **Keep theirs**, **Keep mine** of **Go back** kiest om verder te bewerken.

**Een overdrachtsnotitie bij een account.** Een korte notitie "voor wie er na jou aan de beurt is", bovenaan het scherm van dat account: wat er gepland is, waar je op moet letten. Iedereen die is gekoppeld kan haar lezen, wat de schakelaar voor kijkersnotities ook zegt. Op de pc staat ze bovenaan het Overview van het account. Ze heeft dezelfde regel "last edited by" en dezelfde History.

Notities zijn platte tekst, tot 2.000 tekens voor een kijker en 500 voor een overdrachtsnotitie.

Twee schakelaars in Settings → Phone app → **Notes** (onder **Advanced** op die pagina):

- **Show notes about viewers in the phone app.** Standaard uit: de notities over kijkers blijven op de pc en geen gekoppelde telefoon kan ze lezen of schrijven. Zet het aan en iedereen die is gekoppeld kan ze lezen op de pagina van een supporter. Lees eerst je notities: alles wat alleen voor jouw ogen is geschreven, wordt door je helpers gezien.
- **View-only people may write notes.** Standaard uit. Zet het aan om mensen met alleen kijken overdrachtsnotities te laten schrijven en, als die gedeeld zijn, notities over kijkers. Ze kunnen nog steeds niets anders wijzigen.

### Wie wat kan zien

Gewoon gezegd, zodat er geen verrassingen zijn:

- **Iedereen die je hebt gekoppeld**, met je code of een eigen link, ziet wat de app heeft opgeslagen over de accounts die je volgt: lives, chat, cadeaus, supporters, opnames, posts, analyses, activiteit, hoeveel schijfruimte wordt gebruikt en de overdrachtsnotities. View only beperkt wat iemand kan **wijzigen**, niet wat hij of zij kan **zien**.
- **Notities over kijkers** worden door niemand op een telefoon gezien totdat je "Show notes about viewers in the phone app" aanzet. Zodra het aan staat, zien ze alle gekoppelde mensen.
- **De naam van een persoon** wordt aan iedereen die is gekoppeld getoond naast de notities die ze schrijven.
- **Jij**, op de pc, ziet van elke persoon de naam, de toegang, wanneer ze voor het laatst verbonden en het adres op je netwerk waarvandaan ze verbonden. Er wordt niets anders over hun telefoon vastgelegd.
- **Niemand buiten je netwerk** ziet iets. De telefoon-app antwoordt alleen apparaten op hetzelfde netwerk als de pc en er wordt niets naar internet gestuurd. Een helper in een ander huis kan hem niet gebruiken; gebruik voor hen telefoonmeldingen of de teammeldingen in Settings → Notifications.
- **Een persoon wissen** op verzoek (hun gegevens, vanaf de pc) verwijdert ook de notitie over hen en elke eerdere versie ervan.

### Hoe het veilig blijft

- Het staat **uit** totdat je het aanzet.
- Het antwoordt alleen apparaten op het eigen netwerk van deze pc. Een aanroeper van internet, of van de andere kant van een VPN, wordt geweigerd, welke sleutel hij ook heeft.
- Niets opent zonder de **koppelsleutel**, die in de code zit die je scant. Behandel een foto van die code als een wachtwoord.
- De sleutel is veel te lang om te raden. Na tien foute sleutels van één adres op je netwerk binnen tien minuten, krijgt dat adres te horen dat het tien minuten moet wachten; de juiste sleutel werkt meteen, dus niemand kan je buitensluiten.
- Om één telefoon los te koppelen: op die telefoon, **More** → **Forget this phone**.
- Om alle telefoons die **je eigen code** gebruikten in één keer los te koppelen: op de pc, Settings → Phone app → **New key**. Een telefoon die op dat moment verbonden is, wordt binnen seconden afgesloten. Scan daarna de nieuwe code op de telefoons die je wilt houden.
- Om een persoon te stoppen die je hebt toegevoegd: Settings → Phone app → **People who can connect** → de prullenbak naast hun naam. Ze worden binnen seconden afgesloten. De sleutel van elke persoon is hun eigen sleutel, en alleen een versleutelde vorm ervan wordt op de pc bewaard.
- Om iedereen in één keer te stoppen: zet **Phone app** uit.

Eén ding om te weten: binnen je thuisnetwerk is de verbinding niet versleuteld, net als bij een printer of een slimme tv. Gebruik het op een netwerk dat je vertrouwt. Zet het niet aan terwijl de pc op openbare wifi zit, zoals in een café of hotel.

### De telefoon-app: als er iets misgaat

| Wat je ziet | Waarom | Wat je moet doen |
|---|---|---|
| De pagina laadt nooit ("site can't be reached") | De telefoon en de pc zitten niet op hetzelfde netwerk | Zet de telefoon op dezelfde wifi als de pc. Mobiele data werkt niet. Een **gast**-wifinetwerk kan meestal geen andere apparaten bereiken: gebruik het hoofdnetwerk. |
| Hij laadt nooit, en beide zitten op dezelfde wifi | Windows Firewall blokkeert hem | Op de pc: Start → typ **Allow an app through Windows Firewall** → Change settings → zoek **Python** (TT HostKit draait erop) → vink **Private** aan → OK. Probeer het dan opnieuw. |
| Hij laadt nooit, en de firewall staat het toe | Een VPN op de pc snijdt hem af van het thuisnetwerk | Zet in de VPN-app "allow local network access" aan (het kan LAN access of split tunnelling heten). Zonder dat verbergt een VPN de pc voor je telefoon. |
| Het werkte, en laadt nu niet meer | De pc is in slaap gegaan, TT HostKit is gesloten, of de router gaf de pc een nieuw adres | Maak de pc wakker en open TT HostKit. Als het nog steeds mislukt, scan de code opnieuw: het adres erin is altijd het huidige. |
| De pagina "Pair this phone" verschijnt | Deze telefoon heeft geen sleutel, of de sleutel is gewijzigd met **New key** | Scan de code in Settings → Phone app opnieuw. |
| "That code is no longer valid" | De code is gescand van een oude foto of een oude link | Scan de code zoals hij nu op het scherm van de pc staat. |
| "Too many wrong tries" | Er kwamen tien foute sleutels van deze telefoon, meestal van een oude link | Scan de code zoals hij nu op het scherm van de pc staat. De juiste sleutel werkt meteen. |
| Settings zegt "could not start on this port" | Een ander programma gebruikt dat poortnummer | Settings → Phone app → **Port**: probeer 8788 of 8790. De code werkt zichzelf bij; scan hem opnieuw. |
| Er wordt geen code getoond | De telefoon-app staat uit | Zet **Phone app** aan op die pagina. |
| Een replay toont chat maar "No recording for this live" | Die live is niet opgenomen | Zet **Record every live** aan voor het account. Chat, cadeaus en cijfers worden bewaard voor elke live waar de app bij aansluit (Settings → Live → **Auto-connect to live chat**). |
| "The recording cannot play in a phone browser" | Ze is opgeslagen als MKV, wat telefoons niet afspelen | Settings → Live → **Recording format** → MP4. Opnames die vanaf dan worden gemaakt, spelen op de telefoon af. |
| De video is zwart of start niet, op een oudere telefoon | De opname gebruikt een nieuwer videoformaat dat de telefoon niet kan decoderen | Settings → Live → Smaller recordings → **Encode with** → **H.264: plays everywhere**, voor opnames die vanaf dan worden gemaakt. Speel deze af op de pc. |
| Knoppen zoals Record ontbreken | Bediening staat uit | Settings → Phone app → Advanced → **Let the phone make changes**. |
| "View only" staat bovenaan, en knoppen ontbreken | Deze telefoon is gekoppeld met een link voor alleen kijken | De eigenaar wijzigt het op de pc: Settings → Phone app → People who can connect → **Full access** naast jouw naam. |
| Een helper ziet plotseling "Pair this phone" | Ze zijn verwijderd, of kregen een nieuwe link | Stuur hun de nieuwe link, of voeg ze opnieuw toe bij People who can connect. |
| Er staat geen notitie op de pagina van een supporter | Notities over kijkers blijven op de pc totdat je ze deelt | Settings → Phone app → Advanced → Notes → **Show notes about viewers in the phone app**. Iedereen die is gekoppeld kan ze dan lezen. |
| "Too many wrong tries" alleen op de telefoon van een helper | Die telefoon bleef een oude link openen | Geef hen een **New link**. Anderen worden niet geraakt: de telling wordt per adres op je netwerk bijgehouden. |
| De live room zegt "not connected to this live's chat" | De app is niet bij die ruimte aangesloten | Settings → Live → **Auto-connect to live chat**, of open de live in de viewer op de pc. |
| De telefoon-app staat in een taal die ik niet kan lezen | De taal van de pc is gewijzigd, of op deze telefoon is een taal gekozen | Op de telefoon: **More** (het laatste tabblad) → open de keuzelijst op dat scherm → **English**. Hij staat bovenaan de lijst en wordt altijd als "English" geschreven. Om de pc en elke telefoon die hem volgt te wijzigen, zie [Troubleshooting](troubleshooting.md#language). |
| Cijfers zien er oud uit | De pagina stond op de achtergrond | Open hem opnieuw; hij ververst zichzelf. Trek naar beneden of heropen het tabblad als dat niet gebeurt. |
| Het werkt niet buitenshuis | Dat is zo ontworpen | De telefoon-app is voor je thuisnetwerk. Gebruik buitenshuis telefoonmeldingen (Deel 1). |

Nog steeds vast? Zie [Troubleshooting](troubleshooting.md), of [open een issue](https://github.com/tthostkit/tthostkit/issues/new/choose) met wat je hebt geprobeerd.

---

## Deel 3. Privacy als een team het gebruikt

TT HostKit slaat op wat anderen deden in openbare lives: hun namen, hun reacties, hun cadeaus en opnames waarin ze voorkomen. Alleen blijft dat op je pc. Met een team bereikt een deel ervan andere mensen. Dit deel zegt precies wat, en hoe je het netjes houdt.

### Elke manier waarop iets een ander bereikt

| Wat je aanzet of doet | Wat de pc verlaat | Wie het dan kan zien | Hoe je het stopt |
|---|---|---|---|
| De telefoon-app, met je eigen code | Er gaat niets naar internet. Apparaten op je netwerk die je sleutel hebben, kunnen lezen wat de app heeft opgeslagen | Jij, op je eigen apparaten | **New key** (het wijzigt alleen je eigen code; helpers houden hun links), of zet de telefoon-app uit |
| Een link voor een helper (full access of view only) | Hetzelfde, voor het apparaat van die persoon | Die persoon: lives, chat, cadeaus, supporters, opnames, posts, analyses, activiteit, overdrachtsnotities | De prullenbak naast hun naam |
| **Show notes about viewers in the phone app** (standaard uit) | Je notities over kijkers, naar gekoppelde apparaten | Iedereen die is gekoppeld, met de naam van wie elke notitie schreef | Zet het weer uit |
| Telefoonmeldingen (ntfy) | De tekst van elke melding, via de dienst ntfy | Iedereen die je kanaalnaam kent | **New topic** |
| **Alerts for a team** (Discord of Telegram) | De tekst van elke melding die je aanvinkte, en haar link als ze er een heeft. Geen afbeeldingen, geen bestanden | Iedereen in dat kanaal of die chat, en Discord of Telegram zelf | Zet het kanaal uit; verwijder de webhook of trek de bottoken in |
| Een **Report** van een live, een bedanklijst, een geëxporteerde lijst | Een bestand of tekst die je zelf verstuurt | Wie je het stuurt, en wie zij het doorgeven | Kan niet worden teruggehaald als het eenmaal is verstuurd |
| **Send to phone…** | Eén opname, naar een gekoppelde telefoon op je netwerk | De persoon die die telefoon vasthoudt, en het bestand kan opslaan | Kan niet worden teruggehaald als het eenmaal is opgeslagen |
| **Move to another PC** | Eén zipbestand met de database en wat je aanvinkte | Wie het bestand heeft. Er zit geen wachtwoord op | Verwijder het bestand na de verhuizing |

Niets in deze tabel staat aan totdat je het aanzet of doet. De app heeft geen eigen server en geen telemetrie.

### Wat view only wel en niet betekent

**View only** voorkomt dat een persoon dingen wijzigt: ze kunnen niet pauzeren, opnemen, een moment markeren, een account toevoegen of, tenzij je het toestaat, notities schrijven. Het verbergt niets. Een helper met alleen kijken leest dezelfde chat, cadeaus, supporters en analyses als jij, geldbedragen inbegrepen. Als iemand dat niet mag zien, koppel hem of haar dan niet; stuur een rapport of gebruik teammeldingen.

### Wat jij, de eigenaar, over helpers kunt zien

De naam van elke persoon, hun toegang, wanneer ze voor het laatst verbonden en het adres op je netwerk waarvandaan ze verbonden. Er wordt niets anders over hun telefoon vastgelegd. Hun naam wordt aan iedereen die is gekoppeld getoond naast de notities die ze schrijven, en blijft op die notities staan nadat je ze hebt verwijderd.

### Wat waar wordt bewaard

- **Koppelsleutels.** De app bewaart van de sleutel van elke helper alleen een versleutelde vorm, dus een link kan niet twee keer worden getoond. Je eigen koppelsleutel en de sleutels van Discord en Telegram staan zoals ze zijn in het instellingenbestand op de pc: iedereen die je Windows-account kan openen, kan ze lezen.
- **Op je netwerk** is de verbinding van de telefoon-app niet versleuteld. Gebruik hem op een netwerk dat je vertrouwt.
- **Een bestand voor een andere pc** bevat de lijst met helpers of een koppelsleutel niet. Als je een bestand importeert, blijven de koppelingen van die pc zoals ze waren, dus op een nieuwe pc zet je de telefoon-app aan en voeg je je helpers opnieuw toe.

### Als een kijker vraagt om verwijderd te worden

Klik op de pc met de rechtermuisknop op de persoon → **Erase this person's data…**. Het verwijdert wat de app over hen heeft opgeslagen, inclusief je notitie over hen en elke eerdere versie ervan, en kan voorkomen dat ze opnieuw worden opgeslagen. Het kan niet bij wat de pc al heeft verlaten: een rapport dat iemand is gestuurd, een bericht in Discord of Telegram, een opname die op de telefoon van een helper is opgeslagen, een bestand dat voor een andere pc is gemaakt. Vraag de mensen die die hebben om ze te verwijderen. Opnames, clips en screenshots waarop de persoon te zien is, worden ook niet gewijzigd; verwijder de bestanden als ze weg moeten. Details staan in de [FAQ](faq.md#a-viewer-asked-me-to-remove-their-data-how-do-i-do-that).

### Goede gewoonten voor een team

1. **Eén link per persoon.** Deel nooit je eigen code of de link van één helper met een tweede persoon. Dan stoort het verwijderen van één persoon niemand anders en draagt elke notitie de juiste naam.
2. **Begin met View only.** Geef Full access aan de mensen die echt moeten kunnen pauzeren, opnemen of accounts toevoegen.
3. **Lees je notities voordat je ze deelt.** Zet notities over kijkers alleen aan als alles erin geschikt is om door het hele team te worden gelezen. Schrijf notities alsof de kijker ze ooit kan vragen te zien.
4. **Verwijder mensen als ze het team verlaten,** dezelfde dag. Kijk af en toe naar "last connected"; verwijder iedereen die je niet herkent en druk op **New key** voor je eigen code.
5. **Houd teammeldingen in een privékanaal.** Gebruik een Discord-kanaal of Telegram-chat waarin alleen het team zit, en vink alleen de meldingen aan die het team nodig heeft. Meldingen kunnen de naam of de woorden van een kijker bevatten.
6. **Behandel links, codes en sleutels als wachtwoorden.** Stuur een koppellink rechtstreeks naar de persoon, nooit in een groep. Plaats geen screenshot van de pagina Phone app of Notifications.
7. **Stuur rapporten alleen naar de host en de mensen die de host noemt.** Ze vermelden kijkers en wat ieder gaf.
8. **Verwijder wat maar één keer nodig was:** een bestand voor een andere pc, een opname die naar een telefoon is gestuurd, een geëxporteerde lijst.
9. **Opnames van andere mensen zijn jouw verantwoordelijkheid.** Of je de live van iemand anders mag opnemen, bewaren of plaatsen, hangt af van de wet waar je bent en van hun rechten. Spreek in het team af wie wat mag plaatsen, en verwijder een opname als de persoon erin dat vraagt.
10. **Alleen op een netwerk dat je vertrouwt.** Zet de telefoon-app uit terwijl de pc op openbare wifi zit.
