# FAQ: hoe doe ik…?

Korte antwoorden, gegroepeerd naar wat je wilt doen. Elk antwoord zegt waar je moet klikken.

Drie dingen werken bijna overal en zijn de moeite van het leren waard:

1. **De pijl en de drie puntjes** aan het eind van een rij: de pijl opent de rij, de puntjes openen het menu. Een rechtsklik opent hetzelfde menu.
2. **Ctrl+K** springt naar elk account, elke kijker, volger, pagina of actie als je een paar letters typt.
3. **Beweeg de muis** over een knop of instelling voor een tip van één regel.

## Inhoud

1. [Instellen](#1-getting-set-up)
2. [Accounts](#2-accounts)
3. [Meldingen](#3-alerts)
4. [Een live bekijken](#4-watching-a-live)
5. [Opnemen](#5-recording)
6. [Battles en games](#6-battles-and-games)
7. [Een eerdere live terugkijken](#7-replaying-a-past-live)
8. [Mensen: gifters, kijkers en volgers](#8-people-gifters-viewers-and-followers)
9. [Cijfers voor hosts](#9-numbers-for-hosts)
10. [Zoeken](#10-searching)
11. [Posts en stories](#11-posts-and-stories)
12. [Clips, reels en exports](#12-clips-reels-and-exports)
13. [Je weg vinden](#13-getting-around)
14. [Opslag, opschonen en privacy](#14-storage-clean-up-and-privacy)
15. [Updates](#15-updates)
16. [Als er iets misgaat](#16-when-something-is-wrong)
17. [Over de app](#17-about-the-app)
18. [Vastleggen en delen](#18-capturing-and-sharing)
19. [Analyse en rapporten](#19-analytics-and-reports)
20. [Hulpmiddelen tijdens de live en voor hosts](#20-live-helpers-and-host-tools)
21. [Samenwerken in een team](#21-working-with-a-team)

---

## 1. Instellen

### Hoe installeer ik het?
De makkelijkste manier: download [TTHostKit-Setup.exe](https://github.com/tthostkit/tthostkit/releases/latest/download/TTHostKit-Setup.exe), open het en druk op **Install**. Windows toont een blauwe waarschuwing omdat het bestand niet is ondertekend met een betaald certificaat: klik op **More info** en dan op **Run anyway**.

Of plak dit in PowerShell en druk op Enter:

```powershell
irm https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.ps1 | iex
```

Het installeert de app, zet een pictogram op het bureaublad en in het Startmenu, en start de app. Zie [Aan de slag](getting-started.md).

### Kan ik het op een Mac gebruiken?
Ja, als **bèta die nog niet op een echte Mac is geprobeerd**. Het wordt alleen gebouwd en getest op de Mac-machines van GitHub, dus meld alsjeblieft wat je tegenkomt. Open **Terminal**, plak deze regel en druk op Return:

```sh
curl -fsSL https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.sh | sh
```

Het zet TT HostKit in de map Programma's van je eigen gebruiker, waar Launchpad en Spotlight het vinden. Het vraagt om geen wachtwoord en installeert niets anders. Voer dezelfde regel opnieuw uit om te updaten. Om het te verwijderen voeg je ` -s -- --uninstall` toe aan het eind van de regel; je opnames, gegevens en instellingen blijven bewaard.

Wat anders is op een Mac:

- Het staat in de **menubalk** boven aan het scherm, niet in een systeemvak.
- Meldingen hebben een titel, tekst en geluid, maar geen knoppen of afbeelding, en de Mac toont ze onder "Script Editor". De eerste melding kan vragen om meldingen toe te staan.
- Opnemen vraagt om **ffmpeg**, dat niet voor je wordt geïnstalleerd. Met Homebrew: `brew install ffmpeg`.
- Opnames van de app zelf bevatten alleen het geluid van de live-, replay- en postspelers.
- De eerste keer dat je de app opneemt, vraagt de Mac of TT HostKit het scherm mag opnemen: sta dit toe in System Settings → Privacy & Security → Screen Recording en start de opname dan opnieuw.
- De build is voor Intel-Macs. Een Mac met Apple-chip draait hem via Rosetta, dat Apple aanbiedt te installeren.
- **Start with Windows** heet **Start at login**.

### Ik heb twee "TT HostKit"-pictogrammen op mijn bureaublad, of het pictogram doet niets. Waarom?
Je bureaublad wordt via OneDrive gedeeld tussen je pc's. Een pictogram dat op de ene pc is gemaakt, wijst naar de bestanden van die pc, dus op de andere pc doet het niets. Vanaf versie 2.0.6 laat het installatieprogramma het pictogram van de andere pc met rust en geeft het elke pc een eigen pictogram, met de naam **TT HostKit (naam van de pc)**. Gebruik het pictogram met de naam van deze pc, of het item in het Startmenu, dat nooit wordt gedeeld.

### Heb ik een TikTok-account nodig?
Nee. Alles werkt op openbare pagina's zonder in te loggen. Inloggen is optioneel; zie [Hoe log ik in bij TikTok?](#how-do-i-sign-in-to-tiktok)

### Hoe laat ik het met Windows starten?
Settings → General → **Start with Windows**. **Start minimised to tray** bepaalt of het venster opent of dat de app stil in het systeemvak start. Dit werkt ook in de Microsoft Store-versie.

### Hoe laat ik het draaien als ik het venster sluit?
Settings → General → **Close button hides to tray**. Als dit uit staat, sluit de app af als je het venster sluit. Om af te sluiten vanuit het systeemvak klik je met rechts op het pictogram in het systeemvak en kies je **Quit**.

### Hoe wissel ik tussen donker en licht?
Klik onderaan de zijbalk op **Light** of **Dark**, of kies Settings → General → **Theme**.

### Kan ik de app in mijn eigen taal gebruiken?
Ja, als het een van de 26 is: Engels, Gujarati, Nepalees, Arabisch, Bengaals, Chinees (vereenvoudigd), Chinees (traditioneel), Nederlands, Filipijns, Frans, Duits, Hindi, Indonesisch, Italiaans, Japans, Koreaans, Maleis, Pools, Portugees, Russisch, Spaans, Thai, Turks, Oekraïens, Urdu en Vietnamees. Kies de taal op een van drie plekken:

1. het eerste scherm van de installatie, de eerste keer dat de app start;
2. Settings → General → **Language**;
3. rechtsklik op het pictogram in het systeemvak → **Language**.

De app verandert meteen, zonder herstart, en de telefoon-app volgt. Arabisch en Urdu worden van rechts naar links weergegeven. Datums, getallen en meervouden volgen de taal. Een venster dat al los open staat, zoals een replay of de co-pilot, toont de nieuwe taal als je het opnieuw opent. Zie [Taal](user-guide.md#language) in de gebruikershandleiding.

### Hoe kom ik terug naar het Engels?
Druk op de knop met **English** naast de lijst Language (Settings → General, of het eerste scherm van de installatie). Die staat altijd in het Engels, met een wereldbol erop. Of rechtsklik op het pictogram in het systeemvak → **Language** → **English**, het eerste item.

### Een vertaling klopt niet. Hoe herstel ik dat?
De vertalingen zijn door een machine gemaakt en nog niet gelezen door een moedertaalspreker van elke taal, dus verbeteringen zijn welkom. Twee manieren:

1. [Open een issue](https://github.com/tthostkit/tthostkit/issues) met de taal, de tekst zoals de app die toont, waar die staat en wat er moet staan.
2. Pas het zelf aan: elke taal is één bestand, `tthostkit/locale/<code>.json`, waarin bij elke Engelse tekst de vertaling staat. Verbeter de tekst en open een pull request. [De app in andere talen](translating.md#8-translating-a-language) heeft de stappen en de regels, zoals het ongewijzigd laten van elke `{placeholder}`.

### Waarom staat sommige tekst nog in het Engels?
Een paar dingen blijven met opzet Engels of zoals ze binnenkwamen:

1. **Chat, namen, cadeaunamen en livetitels** worden getoond zoals TikTok ze stuurt. De app vertaalt niet wat mensen schreven, en je eigen notities blijven zoals je ze typte.
2. **Een paar eigen knoppen van het systeem**, zoals Yes, No en Cancel, blijven Engels.
3. **Trefwoorden die je typt.** Waar een instelling je vraagt een trefwoord uit een getoonde lijst te typen, is het trefwoord het Engelse woord dat wordt getoond: alleen die begrijpt de app.
4. **De namen** TT HostKit, TikTok, Discord, Telegram, ntfy en ffmpeg, en bestands- en mapnamen.
5. **De website, deze help en het installatieprogramma** zijn alleen in het Engels.
6. **Oude items.** Een melding die al in Activity staat, blijft in de taal waarin ze is geschreven.

Als een hele zin van de app zelf Engels is terwijl de rest is vertaald, ontbreekt die vertaling of is ze geweigerd omdat ze fout was: [meld het alsjeblieft](https://github.com/tthostkit/tthostkit/issues).

### Hoe verberg of zet ik de zijbalk vast?
Klik op de speld boven aan de zijbalk. Als hij niet is vastgezet, krimpt hij tot pictogrammen en schuift hij open als je de muis erover beweegt.

### Er zijn te veel instellingen. Welke doen ertoe?
Open Settings → **Essentials**: de twee dozijn die de meeste mensen nodig hebben, op één pagina. Al het andere staat in een eigen sectie onder **Advanced**. Het zoekvak kijkt naar elke instelling en zegt hoeveel het er vond.

### Hoe verberg ik delen van de app die ik nooit gebruik?
Settings → Essentials → **Show these areas**. Zet Browse, Analytics, Search, Activity, Recordings of de live co-pilot uit en het verdwijnt uit het menu. Er wordt niets gewist; zet het op elk moment weer aan.

### Hoe zie ik de installatie bij de eerste start opnieuw?
Settings → Essentials → **Run setup again**, onderaan de pagina. Het wijzigt dezelfde instellingen als de pagina Settings.

### TikTok werkt bij mij alleen via een VPN. Moet ik iets instellen?
Verbind de VPN en de app gebruikt hem. Als je een proxy gebruikt, voer die dan in bij Settings → Network → **Proxy**. Als TikTok niet bereikbaar is, staat in de zijbalk **Offline** en wachten controles in plaats van te mislukken.

### Hoe log ik in bij TikTok?
1. Ga naar Settings → **TikTok account** en druk op **Sign in to TikTok**.
2. Log in op de eigen pagina van TikTok, die in de app opent. De app ziet of bewaart je wachtwoord nooit.
3. Optioneel: zet **Use my sign-in for checks** aan zodat downloads en controles je sessie gebruiken.

Log op dezelfde plek weer uit.

---

## 2. Accounts

### Hoe zie ik overal maar één account?
Kies het in de accountschakelaar boven aan elke pagina, naast Back. Elke pagina toont dan alleen dat account, tot je op de **✕** naast de schakelaar drukt of **All accounts** kiest. Meldingen komen nog steeds voor elk account. Zie [Eén account, of allemaal](user-guide.md#one-account-or-all-of-them).

### Hoe voeg ik een account toe om te volgen?
1. Open **Accounts** en druk op **Add account**.
2. Plak een @gebruikersnaam of een profiellink. Je kunt er meerdere tegelijk plakken.

Alleen gebruikersnamen en TikTok-profiellinks worden geaccepteerd. Terwijl je plakt, zegt het vak welke accounts het toevoegt en welke stukken geen gebruikersnaam zijn. De eerste controle is stil: bestaande posts worden genoteerd, niet gemeld.

### Hoe houd ik een account boven aan elke lijst?
Open het en druk op **Pin**, of rechtsklik erop → **Pin to the top of every list**. Vastgezette accounts staan eerst in elke lijst met accounts. **Unpin** doe je op dezelfde plekken.

### Hoe voeg ik iemand toe die ik in een lijst zie?
Rechtsklik overal op die persoon (een gifter, een volger, een gast, een naam in de chat) en kies **Start watching this account**.

### Hoe stop ik met het volgen van een account?
1. Om het te pauzeren open je het account en zet je **Monitoring** uit, of rechtsklik je erop en kies je **Pause monitoring**.
*Gewijzigd in 2.3.1 (5 december 2026): de prullenbak staat nu onder **More** → **Stop watching and remove…** bij het account.*

2. Om het te verwijderen open je het account en druk je op het prullenbakpictogram. Het vak telt de bewaarde bestanden; vink **Also remove its library** aan en ze gaan naar de Prullenbak. Een map met opnames die op Keep for ever staan, blijft waar hij is.

### Hoe controleer ik nu meteen een account?
Open het en druk op **Check now**, of rechtsklik erop en kies **Check now**. **F5** controleert elk account.

### Hoe geef ik één account eigen instellingen?
*Gewijzigd in 2.3.1 (5 december 2026): **Overrides** staat nu onder **More** bij het account, hier en in de antwoorden hieronder.*

Open het account en druk op **Overrides**. Je kunt eigen controletijden, opnemen, downloads en meldingen instellen. Instellingen die op de pagina Settings zijn gemarkeerd met **per account**, kun je overschrijven.

### Hoe zie ik de volgersgeschiedenis van een account?
Open het account. Het tabblad **Overview** heeft de volgersgrafiek; kies 24 uur, 7 dagen, 30 dagen of alles.

### Waarom toont een account "Issue"?
Open het en lees de regel onder de knoppen. De gebruikelijke oorzaken zijn een verkeerde gebruikersnaam, een account dat privé is geworden of is verwijderd, of TikTok die controles een tijd beperkt. Zie [Als er iets misgaat](#16-when-something-is-wrong).

---

## 3. Meldingen

### Hoe zet ik meldingen uit voor één account?
Accounts → kies het account → **Overrides** → **Notifications** → zet **Alerts on** op Custom en zet het uit. Dat account verschijnt nog steeds in Activity; alleen de pop-ups en telefoonmeldingen stoppen.

### Hoe geef ik één account een eigen meldingsgeluid?
Accounts → kies het account → **Overrides** → **Notifications**. Zet **Which sound** op Custom en kies een Windows-geluid, **My own sound file** (een .wav die je eronder kiest) of **No sound**. **Hear its alert** bovenaan speelt het af. Het geluid voor alle anderen staat in Settings → Notifications.

### Hoe krijg ik meldingen op mijn telefoon?
1. Installeer de gratis **ntfy**-app uit de Play Store of App Store.
2. Scan in Settings → **Notifications** de QR-code met je telefoon en tik op Subscribe.
3. Zet **ntfy push to phone** aan en druk op **Send test to phone**.

Als de test niet aankomt, zie [Meldingen op de telefoon: als er iets misgaat](phone.md#phone-alerts-when-something-is-wrong).

### Kan ik TT HostKit op mijn telefoon gebruiken?
Ja, op je wifi thuis. Settings → **Phone app** → zet **Phone app** aan, richt dan de camera van je telefoon op de code en open de link. De browser van je telefoon toont wie live is, elke bewaarde live met opname en chat, gifters en analyse, en kan een opname starten. Er wordt niets geïnstalleerd en er gaat niets naar internet. De stap-voor-stapgids is [TT HostKit op je telefoon](phone.md#part-2-the-phone-app).

### Is de telefoon-app een aparte app? Kan ik hem op een tablet of een andere computer openen?
Het is een aanvulling op de app op je pc, geen aparte app: de pc kijkt en neemt op, en de aanvulling toont het. Het is een webpagina die je pc aanbiedt, dus elke moderne browser in je thuisnetwerk kan hem openen. Een tablet scant de code zoals een telefoon. Op een andere computer druk je in Settings → Phone app op **Copy link**, stuur je de link naar jezelf en open je hem daar. Zie [Open hem op een tablet of een andere computer](phone.md#open-it-on-a-tablet-or-another-computer).

### Hoe koppel ik een telefoon?
1. Settings → **Phone app** → zet **Phone app** aan. Als Windows Firewall erom vraagt, sta het toe op **Private**-netwerken.
2. Zet de telefoon op dezelfde wifi als de pc.
3. Richt de camera van de telefoon op de code op die pagina en tik op de link.

Om hem op het beginscherm te zetten: tik in Chrome op **⋮** → **Add to Home screen**; tik in Safari op **Share** → **Add to Home Screen**.

### Mijn telefoon kan de telefoon-app niet openen. Waarom?
Bijna altijd een van drie dingen: de telefoon zit op mobiele data of een gastenwifi in plaats van de wifi van de pc; Windows Firewall blokkeert het (sta **Python** toe op **Private**-netwerken); of een VPN op de pc verbergt de pc voor je thuisnetwerk (zet "allow local network access" van de VPN aan). Elk geval, met de oplossing, staat in [De telefoon-app: als er iets misgaat](phone.md#the-phone-app-when-something-is-wrong).

### Kan iemand anders mijn telefoon-app openen?
Alleen met een koppelsleutel, en alleen vanuit je eigen netwerk. Je eigen sleutel zit in de code die je scant: deel geen foto ervan. Als hij mogelijk is uitgelekt, druk dan in Settings → Phone app op **New key**: dat verandert alleen je eigen code, dus telefoons die ermee zijn gekoppeld scannen de nieuwe, en mensen die je hebt toegevoegd houden hun eigen links. Om een helper binnen te laten, geef je code niet door: [geef die een eigen link](#how-do-i-let-a-helper-use-the-phone-app). De telefoon-app kan nooit iets wissen, en met **Let the phone make changes** uit kan hij alleen kijken.

### Hoe speel ik een live opnieuw af op mijn telefoon?
Open in de telefoon-app **Replays**, tik op een live die als **Recorded** is gemarkeerd en druk op afspelen. De chat, cadeaus en battles scrollen mee met de video; tik op een regel, hoogtepunt of gast om erheen te springen. Opnames die als MP4 zijn opgeslagen, spelen af op een telefoon.

### Hoe kies ik waarover ik meldingen krijg?
Settings → Notifications heeft een rij voor elk soort gebeurtenis, met één schakelaar voor Windows-pop-ups en één voor je telefoon. De gebeurtenissen zijn: ging live, live voorbij, nieuwe post, nieuwe story, gast kwam binnen, een gevolgd account is elders gast, een gevolgd persoon gezien in een publiek, een trefwoord gezegd in de chat, bijnaam, bio of avatar gewijzigd, volgersmijlpaal, opname klaar, een live die niet is opgenomen, een post die opstijgt, een geplande live begint bijna, post gedownload, herhaalde fouten, app-update, wekelijkse samenvatting. Sommige rijen staan op die pagina onder **Advanced**.

### Hoe zet ik meldingen een tijdje uit?
Klik onderaan de zijbalk op **Quiet**, of rechtsklik op het pictogram in het systeemvak en kies **Do not disturb**. Controles gaan door; alleen de meldingen stoppen.

### Hoe krijg ik een melding als een woord wordt gezegd in een livechat?
Settings → Live → **Chat keywords to alert on**. Voer woorden in, gescheiden door komma's, bijvoorbeeld je naam of "collab". De komma van een Japans, Chinees, Arabisch of Urdu toetsenbord werkt net zo goed als de gewone.

### Hoe krijg ik een melding als een bepaald persoon opduikt in de live van iemand anders?
Settings → **Guests & audience** → **Extra people to spot**. Voer hun @gebruikersnamen in. Mensen die je al volgt, worden automatisch opgemerkt. De app ziet mensen die chatten, cadeaus geven, liken, volgen, delen of in de ranglijst staan; stille kijkers ziet hij niet bij naam, tenzij TikTok meldt dat ze binnenkomen.

### Hoe krijg ik een melding als iemand als gast aan een live meedoet?
Gasten van gevolgde hosts worden automatisch herkend. Om van elke gast te horen zet je Settings → Guests & audience → **Alert on every guest** aan.

### Hoe verander ik hoe snel het dingen opmerkt?
*Gecorrigeerd op 5 december 2026: sinds versie 2.2.1 worden lives standaard elke minuut gecontroleerd, niet elke 2 minuten zoals de volgende regel zegt.*

Settings → **Monitoring**. Standaard worden lives elke 2 minuten gecontroleerd, profielen elke 15, posts elke 20 en stories elke 30. Kortere tijden bij veel accounts brengen het risico met zich mee dat TikTok je beperkt.

Rond het tijdstip waarop een account gewoonlijk live gaat (van een half uur ervoor tot een uur erna, volgens zijn lives van de afgelopen vier weken) lopen de livecontroles twee keer zo vaak, nooit vaker dan elke 30 seconden. Zet dit uit met Settings → Monitoring → **Check more often near usual live times**. Een enkele mislukte blik op een live wordt na 15 seconden opnieuw geprobeerd; na herhaald mislukken is de langste wachttijd 10 minuten. Zolang TikTok helemaal niet bereikbaar is, test de app de verbinding elke 20 seconden.

**Na de update naar 2.2.1 zijn mijn intervallen veranderd.** Waar je instellingen nog de oude standaardwaarden hadden (120 seconden voor lives, 3600 seconden voor de langste wachttijd, 60 seconden voor de verbindingstest), gingen ze één keer naar de nieuwe. Een waarde die je zelf had gekozen, bleef ongemoeid, en je kunt de oude waarden terugzetten in Settings → Monitoring.

### Ik krijg geen pop-ups op Windows. Waarom?
Controleer Windows Settings → System → Notifications → TT HostKit, en zet Niet storen of Focus uit. Druk dan in Settings → Notifications op **Test Windows toast**.

---

## 4. Een live bekijken

### Hoe bekijk ik een live?
1. Open **Live**. Mensen die live zijn staan boven aan de lijst.
2. Klik op iemand. De video speelt links met tabbladen rechts.

Een knop **Watch** verschijnt ook op het Dashboard, in de melding en in elk rechtsklikmenu zolang iemand live is.

### Wat zijn de tabbladen naast de video?
| Tabblad | Wat het toont |
|---|---|
| Chat | Reacties, cadeaus, volgers en binnenkomers zoals ze gebeuren |
| Gifts | Elk cadeau, nieuwste eerst |
| Top gifters | Iedereen die heeft gegeven sinds de app verbond, met diamanten, cadeaus en aandeel |
| Ranking | De eigen ranglijst van TikTok voor de room |
| People | Iedereen die in de room is gezien en wat ieder deed |
| Guests | Wie samen met de host in beeld is |
| Stats | Nu kijkend, piek, totaal aantal kijkers, tijd, reacties, cadeaus, diamanten, gifters, volgers, likes |

### Hoe zie ik de topgifters en alle cijfers van een hele opgenomen live?
Open de replay en kies het tabblad **Whole live**. Daar staan de eindcijfers, de volledige gifterranglijst, hoe het geven was verspreid, de grootste cadeaus, soorten cadeaus, battles, games en de actiefste chatters. Zet op het tabblad **Top gifters** de keuze van **Up to this moment** naar **Whole live** voor de eindranglijst.

### Waarom verschilt Top gifters van Ranking?
Ze meten verschillende dingen. **Top gifters** is de eigen telling van de app van diamanten uit cadeaus die hij zag nadat hij verbond. **Ranking** is de ranglijst van TikTok in punten van TikTok, die ook geven van vóór de komst van de app kan bevatten. TikTok stuurt alleen zijn huidige top paar; de app bewaart iedereen die hij heeft gerangschikt.

### Kan ik iedereen zien die kijkt?
Nee. Geen enkel hulpmiddel kan elke stille kijker tonen. Het tabblad **People** toont iedereen die TikTok meldt: mensen die chatten, cadeaus geven, liken, volgen, delen, binnenkomen of in de ranglijst staan. Filter het op Gifters, Chatters, Followed or shared, Likers of Only watched.

### Hoe zoek ik iemand op vanuit de chat?
Klik of rechtsklik op de naam in de chat. Het menu biedt hun profiel, hun Gifter profile, hun reacties en cadeaus, en Start watching.

### Hoe markeer ik een moment om op terug te komen?
Druk in de kijker op **Mark**, of op **Ctrl+M**. Markeringen verschijnen als hoogtepunten van die live.

### Hoe open ik hun TikTok-pagina?
Druk op **Profile**, of op de kompasknop in de kijker. Hij opent in de eigen browser van de app (de pagina **Browse**).

### Hoe laat ik de kijker vanzelf openen als iemand live gaat?
Settings → Live → **Auto-open live viewer**. Gebruik Overrides om dit voor één account te doen.

---

## 5. Opnemen

### Hoe laat ik opnames minder ruimte innemen?
Settings → Live → **Make recordings smaller**. Nadat een live is afgelopen, codeert de app de opname opnieuw op het niveau dat je kiest: Light, Balanced, Strong, Smallest, of Custom met je eigen getallen. Het gebruikt een tijd de processor en raakt een opname nooit aan voordat de kleinere klaar is. Om het voor één account te doen, stel je het in bij Overrides → Live & recording van dat account.

### Hoe bewaar ik alleen de laatste paar opnames van een account?
Settings → Live → **Recordings to keep per account**. 0 bewaart ze allemaal. Bij 5 gaan de zesde nieuwste en oudere naar de Prullenbak na elke nieuwe opname. Elk account kan in zijn Overrides een eigen getal hebben.

### Hoe neem ik een live op?
Druk in de kijker op **Record**. De knop laat duidelijk zien dat opnemen aan staat. Druk er nogmaals op om te stoppen.

### Hoe neem ik elke live automatisch op?
Settings → Live → **Auto-record lives**. Om alleen sommige accounts op te nemen, laat je dit uit en zet je het aan in de **Overrides** van elk account.

### Waar komen opnames terecht?
`Recordings\<username>` in je gegevensmap. In de app: de pagina **Recordings** toont elke opname van elk account, en het eigen tabblad **Recordings** van een account toont zijn eigen opnames. About → Locations toont de map.

### Wat heb ik nodig om op te nemen?
ffmpeg. Als opnemen niet start, voer `winget install Gyan.FFmpeg` uit, of stel het pad in bij Settings → Live → **ffmpeg**.

De Microsoft Store-versie installeert ffmpeg nooit zelf (Store-apps mogen geen programma's downloaden), dus installeer het in die versie eenmalig met de regel hierboven.

### Hoe voorkom ik dat opnames mijn schijf vullen?
1. Settings → Live → **Maximum recording length** en **Stop recording below free space**.
2. [Gegevensbeheer](#how-do-i-free-up-space) kan opnames ouder dan een aantal dagen verwijderen, of opnames onder een bepaalde grootte houden.

### Kan ik de app herstarten terwijl hij opneemt?
Ja. Afsluiten vanuit het systeemvak, of herstarten na een update, maakt eerst het opnamebestand af. Een nieuw bestand begint als de app weer verbindt, en Replay voegt beide samen op één tijdlijn.

### Waar zie ik elke opname?
Open **Recordings** in het menu (Ctrl+5): elke opname van elk account, nieuwste eerst. Zoek op naam of datum, of kies één account. **Play** opent hem met chat en cadeaus.

### Hoe weet ik dat opnemen werkt?
Recordings → **Status and missed lives**. De kaart zegt in één zin **Recording**, **Armed** of **Not armed**, noemt welke accounts vanzelf worden opgenomen en waarom de andere niet, en toont de vrije ruimte op de schijf met opnames.

### Hoe zorg ik dat een opname nooit wordt gewist?
Selecteer hem op de pagina **Recordings** en druk op **Keep for ever** (ook in het menu met drie puntjes, en op het tabblad Recordings van een account). Geen enkele opschoning verwijdert hem, of de chat en cadeaus van zijn live, wat de regels ook zeggen, en "Recordings to keep per account" slaat hem over. Hem met de hand wissen vraagt eerst bij naam om bevestiging.

### Hoe weet ik dat een live niet is opgenomen?
Je krijgt een melding die zegt waarom, bijvoorbeeld dat de schijf vol was of ffmpeg niet werd gevonden, en de live staat onder **Recordings → Status and missed lives** en op het Dashboard. Een live die maar deels is opgenomen, staat er ook bij, met wat ontbreekt.

### De app was gisteravond gesloten. Heb ik een live gemist?
De app kan het niet weten, dus zegt hij dat: accounts die je opneemt krijgen een notitie "may have been missed" met de tijden dat hij gesloten was, onder Recordings → Status and missed lives. Het wordt alleen genoteerd als de app twintig minuten of langer weg was, en er is geen melding voor.

### Hoe krijg ik één opname op mijn telefoon?
Druk op de pagina Recordings op de drie puntjes bij de opname → **Send to phone…** en scan de code met een telefoon die is gekoppeld aan de telefoon-app, op dezelfde wifi. Hij speelt daar af en de browser van de telefoon kan hem bewaren. Er zit geen sleutel in die code, dus een telefoon die niet is gekoppeld, moet eerst koppelen. De telefoon-app moet aan staan.

---

## 6. Battles en games

### Hoe zie ik de score van een battle?
Open de live. Als de host in een battle zit, verschijnt boven de video een scorebalk met beide scores, de resterende tijd en de topsupporters van elke kant. Als de battle eindigt, toont hij de uitslag.

### Wat met teambattles?
De balk behandelt elk team als één kant, genoemd naar zijn hosts, met de teamtotalen en de eigen punten van elke host eronder. Bij drie of meer hosts of teams wordt het een gerangschikte lijst. TikTok noemt de hosts als een battle begint, dus als je halverwege een battle binnenkomt, staat een host zonder naam als "Host" met het einde van zijn id tot de volgende battle begint.

### Wat is het bord in een live met meerdere gasten?
Als meerdere mensen in beeld zijn, geeft TikTok ieder van hen punten. De app toont ze als een gerangschikt bord boven de video: iedereen in beeld, de beste eerst, met de host gemarkeerd.

### Worden scores bewaard?
Ja, met de chat, vanaf versie 1.4.0 (battles) en 1.5.0 (punten met meerdere gasten). Replay toont ze op het moment dat wordt afgespeeld, en het tabblad **Stats** van een eerdere live toont zijn battles en games. Lives die door oudere versies zijn bewaard, hebben geen bewaarde scores.

---

## 7. Een eerdere live terugkijken

### Hoe kijk ik een eerdere live terug?
1. Open **Live** en kies het account (offline accounts staan onder de live accounts).
2. Kies **Past lives** en open de live: druk op de pijl aan het eind van de rij, of dubbelklik erop.
3. Het tabblad **Replay** speelt de opname af met de chat en cadeaus die meebewegen.

Je kunt ook een opname openen op de pagina **Recordings**, of met rechts klikken op een eerdere live en **Replay with chat and gifts** kiezen.

### Wat kan ik doen in Replay?
1. Klik op een regel om de video daarheen te laten springen.
2. Gebruik de tijdlijn: paars is opgenomen, gele markeringen zijn de grootste cadeaus, blauwe zijn gasten die binnenkomen, rode markeren dat een battle begint of eindigt. Wijs bij een markering om te lezen wat het is; klik om vlak ervoor te springen. De legenda onder de balk noemt de kleuren.
3. Gebruik dezelfde tabbladen als bij een live. Elk toont de live zoals hij was op het moment dat wordt afgespeeld, dus Top gifters en Ranking vullen zich terwijl de opname speelt.
4. Filter de chat op soort, of zoek erin.
5. Wijzig de snelheid tot 4×. **Space** speelt af en pauzeert; **Left** en **Right** gaan 10 seconden.

### Wat als de live niet is opgenomen?
Replay werkt nog steeds. Hij loopt de chat en cadeaus op hun eigen klok door, zonder video.

### Waar staat de lijst met topgifters van een hele live?
Open de eerdere live en klik op het tabblad **Gifts** naast Replay. **Top gifters** is de eerste tabel. In Replay zelf toont het tabblad **Top gifters** de ranglijst tot het moment dat wordt afgespeeld.

### Hoe spring ik direct naar een cadeau, een gast of een hoogtepunt?
Dubbelklik erop op het tabblad **Gifts**, **People** of **Stats** van de eerdere live. Replay opent op dat moment.

### Hoe zie ik de cijfers van een eerdere live?
Het tabblad **Stats** van de eerdere live: tijd live, piek aan kijkers, reacties, diamanten, geschatte inkomsten, nieuwe volgers, een grafiek per minuut, battles, games en hoogtepunten.

---

## 8. Mensen: gifters, kijkers en volgers

### Hoe leer ik alles over één gifter?
Rechtsklik op de persoon in een lijst en kies **Gifter profile**. Het toont:

1. hun segment (whale, regular, new, lapsed, one-time, occasional) en of hun geven stijgt of afneemt;
2. diamanten, geschatte waarde, rang en aandeel, lives waarin ze gaven, gemiddelde per live en grootste cadeau;
3. wanneer in een live ze gewoonlijk geven, en hoeveel tijdens battles of met een gast in beeld;
4. een tabel per live en hun favoriete cadeaus.

Kies bovenaan **All time**, 90, 30 of 7 dagen, of **One live**; elk getal volgt.

### Hoe zie ik wie mijn grootste supporters zijn?
Analytics → Gifters → **Gifters** toont elke gifter met segment en trend; filter op segment of zoek op naam. Gifters → **Supporters** toont iedereen die gaf of chatte.

### Hoe zie ik wie meer geeft en wie afhaakt?
Analytics → Gifters → Gifters heeft de lijsten **Rising**, **Slipping away** en **New gifters**, en **Who comes back**: van de eerste gevers van elke live, hoeveel er opnieuw gaven.

### Hoe vind ik supporters die niet meer komen?
Analytics → Gifters → Supporters → **Gone quiet** toont topsupporters die je recente lives hebben gemist. Stel in Settings → Insights & clips → **Gone quiet after** in hoeveel.

### Hoe bewaar ik een privénotitie over een kijker?
Analytics → Gifters → Supporters → open de kijker en typ in het notitievak. Notities blijven op je pc, tenzij je **Show notes about viewers in the phone app** (Settings → Phone app) aanzet; dan kan iedereen die met de telefoon-app is gekoppeld ze lezen. Het vak zegt welke van de twee het is: "Private note (only on this PC)" of een notitie die gekoppelde mensen kunnen lezen.

### Hoe zie ik de volgers en gevolgden van een account?
Open het account en kies **Followers** of **Following**. De lijst toont er 100 tegelijk met **Show more**, en **Search** bereikt de hele lijst. **No longer listed** toont mensen die weg zijn.

### Hoe exporteer ik volgers naar een spreadsheet?
Open het account → Followers (of Following) → **Export CSV**.

### Waarom bevat de volgerslijst minder mensen dan het profiel zegt?
TikTok geeft van een grote lijst maar een deel, en elke keer een ander deel. De app bewaart iedereen die hij heeft gekregen. Daarom wordt niemand als "no longer listed" gemarkeerd, tenzij bijna de hele lijst terugkwam.

### Hoe open ik iemands TikTok-profiel?
Rechtsklik op de persoon en kies **View profile** (in de app) of **Open profile in web browser**. Dubbelklikken op een volger of een gerangschikte kijker doet hetzelfde.

### Hoe zie ik alles wat één persoon zei of stuurde?
Rechtsklik op de persoon en kies **Find their comments and gifts**. Search opent op die persoon in elke bewaarde live.

---

## 9. Cijfers voor hosts

Alles hier wordt berekend uit lives waarmee de app verbonden was. Volg je eigen account om je eigen cijfers te krijgen.

### Hoe zie ik hoe mijn lives er in het algemeen voor staan?
Analytics → Host → **Scorecard**. Het geeft de conclusies in gewone zinnen, acht kerncijfers met verandering van recent ten opzichte van eerder, een grafiek per live waarin je tussen negen maten kunt wisselen, elke live in één tabel, loyaliteit van het publiek en je battleresultaten.

### Hoe zie ik het rapport van één live?
Analytics → Host → **Broadcasts** → klik op de live; het rapport staat eronder. Of open het via Live → Past lives.

### Hoe zie ik welke cadeaus ik ontvang?
Analytics → Gifters → **Gifts**: totalen en waarde, topgifters, soorten cadeaus, grootste cadeaus, grootte van cadeaus, wanneer cadeaus binnenkomen, reeksen en giftersegmenten.

### Hoe zie ik welke live of post volgers bracht?
Analytics → Audience → **Followers**. Elke winst of verlies wordt toegeschreven aan de laatste live of post ervoor. De volgerslijst wordt ongeveer eens per dag opnieuw gelezen, dus een verandering is alleen binnen die tijd bekend.

### Hoe zie ik hoe een post het doet?
Analytics → **Posts**. Scoreboard vergelijkt elke post met je gebruikelijke cijfers, en **Post by post** toont de curve van één post. Weergaven en likes worden in de tijd bemonsterd, dus de curven bouwen zich op vanaf de dag dat je begint.

### Hoe zie ik welke gasten helpen?
Analytics → Audience → **Guests** vergelijkt de tijd in beeld van elke gast met de rest van dezelfde live, en toont het publiek dat wordt gedeeld tussen hosts die je volgt.

### Hoe vind ik mijn beste tijd om live te gaan?
Analytics → Host → **Best times**: een heatmap van week en uur. Een uur heeft minstens 10 minuten livetijd nodig om te tellen.

### Hoe gebruik ik de co-pilot tijdens mijn eigen live?
Druk in Analytics op **Co-pilot**, of op de oogknop in de kijker. Een klein venster blijft bovenop staan met onbeantwoorde vragen, terugkerende supporters, chatters die voor het eerst reageren en je doel. Klik op een vraag zodra je hem hebt beantwoord. Stel je doel in bij Settings → **Live co-pilot**.

### Hoe krijg ik de wekelijkse samenvatting?
Druk in Analytics op **Weekly digest** om hem nu te maken. Hij wordt ook gemaakt op de dag en het tijdstip in Settings → **Weekly digest**, en de kop kan naar je telefoon gaan.

---

## 10. Zoeken

### Hoe vind ik een reactie, cadeau of persoon in een bewaarde live?
Open **Search**. Typ woorden en beperk het dan:

1. op soort: chat, cadeaus, volgers, gasten of battles;
2. op account en op periode;
3. op persoon (**From**);
4. op grootte van het cadeau (**Gifts from N diamonds**).

Dubbelklik op een resultaat om precies dat moment opnieuw af te spelen. **Export CSV** bewaart de resultaten.

### Hoe vind ik de grootste cadeaus in al mijn lives?
Search → **Gifts** → stel **Gifts from 500 diamonds** in (of een andere grootte).

### Hoe zoek ik naar wat de app opmerkte, niet naar wat er werd gezegd?
Open **Activity** en gebruik de filters en het zoekvak. Rechtsklik op een item voor **Replay this moment of the live**.

### Hoe spring ik snel naar een account of pagina?
Druk op **Ctrl+K** en typ. Het vindt accounts, kijkers, volgers, pagina's en acties.

---

## 11. Posts en stories

### Hoe bewaar ik nieuwe posts automatisch?
Het staat standaard aan: Settings → Posts → **Auto-download new posts** en **Auto-download stories**. Stories verdwijnen na 24 uur, dus elke gevonden story wordt bewaard.

### Hoe bewaar ik posts die bestonden voordat ik het account toevoegde?
Settings → Posts → **Download existing posts at first check**, voordat je het account toevoegt. Voor een account dat al is toegevoegd, rechtsklik je op een post en kies je **Download all not yet saved**.

### Hoe bewaar of open ik één post?
Rechtsklik erop voor **Open**, **Save a copy to…**, **Show in folder**, **Download now**, **Open in browser tab** en **Copy link**.

### Hoe bekijk ik een post in de app?
Open **Browse**, kies het account en klik op een video. Hij speelt in het paneel rechts.

### Waar staan bewaarde posts?
`Downloads\<username>` in je gegevensmap, of op het tabblad **Posts & stories** van het account.

### Hoe deed een post het ten opzichte van mijn gebruikelijke cijfers?
Analytics → Posts → **Scoreboard** toont elke post met weergaven, likes en likepercentage, en zijn weergaven na 1 uur, 24 uur en 7 dagen, elk gemarkeerd als boven, onder of gebruikelijk. Je gebruikelijke waarde is de middelste waarde van de 20 meest recente andere posts van het account op dezelfde leeftijd. Zie [Posts: scoreboard, groei en beste tijd](user-guide.md#posts-scoreboard-growth-and-best-time).

### Waarom toont een post – in plaats van zijn weergaven na 1 uur of 24 uur?
De app noteert de weergaven van elke recente post ongeveer elk uur en berekent het getal uit de twee metingen rond dat moment. Als hij toen niet draaide, of de post al oud was toen je het account toevoegde, is er geen meting dichtbij genoeg, dus toont hij – en gokt hij niet.

### Waarom is niets gemarkeerd als boven of onder?
Een post wordt vergeleken met minstens 5 andere posts die een meting op dezelfde leeftijd hebben. Tot het account er zoveel heeft, toont het scoreboard de cijfers zonder oordeel. Verander de 5 in Settings → Goals & reports → Analytics.

### Groeit een post nog, of is hij klaar?
Analytics → Posts → **Growth**. Een post is klaar als zijn laatste 24 uur aan metingen minder dan 2% aan zijn weergaven toevoegden. Het overzicht toont ook hoe lang klare posts erover deden om 95% van hun weergaven te bereiken, en een curve voor elk van de nieuwste posts.

### Wat is de melding "post is taking off"?
Een post van tussen 1 uur en 3 dagen oud heeft minstens 3 keer de weergaven die je posts gewoonlijk op dezelfde leeftijd hebben. Je hoort het één keer per post, op de pc en op je telefoon. Zet het uit, of uit voor één account, in Settings → Notifications → **A post is taking off**. Verander de 3 in Settings → Goals & reports → Analytics → **Posts: taking off means**.

### Wanneer is de beste tijd om te posten?
Analytics → Posts → **Best time to post** vergelijkt de dag van de week en het uur van posten met weergaven na 24 uur. Een beste dag of uur wordt alleen genoemd als er minstens twee zijn met elk 3 posts; daarvoor zegt het "not enough posts yet". Het toont wat tot nu toe goed ging, niet wat de oorzaak was.

---

## 12. Clips, reels en exports

### Hoe knip ik een clip uit een live?
Analytics → Host → Broadcasts → kies de live → druk op **Clip** naast een hoogtepunt. De live moet zijn opgenomen. Stel de aanloop en uitloop in bij Settings → Insights & clips.

### Gebruiken clips met ondertitels wat ik zei?
Nee. In een replay brandt **Clip with captions…** de bewaarde chat van dat stuk in, tot tien minuten. De app heeft geen spraak-naar-tekst. Hij heeft een opname en ffmpeg nodig.

### Hoe maak ik een hoogtepuntenfilm?
Analytics → Host → Broadcasts → kies de live → **Highlight reel**. Hij knipt de beste momenten tot één staande video. Stel de lengte en ondertitels in bij Settings → Insights & clips.

### Wat kan ik exporteren uit een live?
Analytics → Host → Broadcasts → **Export**: het uitzendingsrapport (HTML), een hoofdstukkenlijst, markeringen van hoogtepunten (CSV), DaVinci Resolve-markeringen (EDL), de chat als ondertitels (SRT) en de chat en cadeaus (CSV).

### Hoe exporteer ik een lijst?
Rechtsklik op een lijst of tabel in de app en kies **Export this list (CSV)**. De hele lijst wordt bewaard, ook de rijen achter "Show more". **Copy this list** zet hem op het klembord, klaar om in een spreadsheet te plakken. Top gifters, Ranking, People en de tabellen van Whole live hebben ook een knop **Export**.

### Hoe exporteer ik de chat en cadeaus van een replay?
Rechtsklik in Replay op de lijst Chat of de lijst Gifts → **Export this list (CSV)**. Elke rij heeft de tijd in de live, de datum en tijd, wie, wat en de diamanten. De lijst Chat exporteert wat zijn filter en zoekopdracht tonen.

### Waar komen exports terecht?
De map `Exports` in je gegevensmap. De app opent de map als een export klaar is.

---

## 13. Je weg vinden

### Wat doet rechtsklikken?
| Rechtsklik op | Je krijgt |
|---|---|
| Een account | Watch, record, past lives, details, posts, followers, insights, gift analysis, profile, copy username, check now, pause |
| Een persoon | View profile, open in web browser, copy username, Gifter profile, supporter history, their comments and gifts, start watching |
| Een eerdere live | Replay, numbers, gifts, people, own window, exports, show the recording |
| Een opname | Play with chat and gifts, your video player, show in folder, send to phone, keep for ever, delete |
| Een activiteitsitem | Replay that moment, the live's gifts and people, open the post or file, plus the person and the account |
| Een post of opname | Open, save, download, show in folder |

### Wat zijn de pijl en de drie puntjes aan het eind van een rij?
De pijl opent de rij: hij speelt de opname af, opent de live of springt naar dat moment. Dubbelklikken en Enter doen hetzelfde. De drie puntjes openen het menu van de rij, hetzelfde dat een rechtsklik opent. Eén klik selecteert alleen de rij. In de lijsten Chat en Gifts van Replay springt één klik naar dat moment.

### Wat zijn de sneltoetsen?
| Toetsen | Doet |
|---|---|
| Ctrl+K | Naar alles springen |
| Ctrl+1 to Ctrl+9 | Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings (het menu van boven naar beneden) |
| Ctrl+0 | About |
| Ctrl+Shift+G | Logs (ook een knop op de pagina About) |
| F5 | Nu elk account controleren |
| Ctrl+M | Dit moment in een live markeren |
| Space, Left, Right | In Replay: afspelen of pauzeren, 10 seconden terug of vooruit |
| Ctrl+W | Het venster verbergen |
| Esc | Een venster van Replay of profiel sluiten |

### Wat staat er in het menu van het systeemvak?
Rechtsklik op het pictogram in het systeemvak voor: de app openen, wie live is, recente posts, nu alles controleren, monitoring pauzeren, niet storen, downloads openen, instellingen, taal en afsluiten.

### Een lijst stopt bij 100 mensen. Hoe zie ik de rest?
Druk onder de lijst op **Show more** voor de volgende 100.

### Hoe sorteer ik een lijst?
Klik op een kolomkop. Klik nogmaals om om te keren, en een derde keer voor de oorspronkelijke volgorde. De hele lijst wordt gesorteerd, ook de rijen achter "Show more".

### Hoe maak ik een kolom of een paneel breder?
Sleep de rand van een kolomkop; dubbelklik erop om te passen. Sleep de ruimte tussen twee panelen (de lijst en wat die opent) om ze te vergroten of verkleinen; de app onthoudt waar je het liet.

### Hoe zie ik wat er achter een getal zit?
Rechtsklik op de rij → **Details**. Bij een persoon: elk cadeau, elke reactie en elke volg van hem of haar in de live of lives die getoond worden. Bij een soort cadeau: wie het stuurde. Bij een grootteklasse van cadeaus, een hoogtepunt of een battle: alles erin. Dubbelklik op een rij in Details om dat moment af te spelen.

---

## 14. Opslag, opschonen en privacy

### Waar staan mijn bestanden?
About → Locations toont elke map. De standaard gegevensmap is `%LOCALAPPDATA%\TTHostKit\Data`; verander hem in Settings → Storage. Instellingen staan in `%APPDATA%\TTHostKit\settings.json`.

### Hoe maak ik ruimte vrij?
1. Open About → **Manage data** (of Ctrl+K en typ "manage").
2. Vink een soort gegevens aan en zeg hoe oud ze mogen worden. Je kunt ook de ruimte van opnames beperken.
3. Lees **Would be removed** en druk dan op **Clean up now**.

Bestanden gaan naar de Prullenbak. Tijdelijke bestanden, logs en database-items worden voorgoed gewist. Bestanden die worden geschreven, worden nooit aangeraakt.

### Hoe schoon ik automatisch op?
Stel in **Manage data** de regels in, druk op **Save these rules** en zet **Automatic clean-up** aan. Het staat uit tot je het aanzet, en het verwijdert alleen wat je bewaarde regels zeggen.

### Hoe schoon ik alleen één account op?
Kies in Manage data het account onder **Apply to**.

### Hoe wis ik bewaarde chats?
Open het account → **Chat logs**, selecteer er een of meer en druk op Delete, of gebruik het menu om oude of alle te verwijderen. Ze gaan naar de Prullenbak. Als je de chat van een live verwijdert, verdwijnt hij uit Replay, Search en Analytics.

### Een kijker vroeg me zijn gegevens te verwijderen. Hoe doe ik dat?
1. Rechtsklik op de persoon in een lijst (chat, gifters, supporters, volgers, gasten, zoekresultaten), of druk op de drie puntjes in zijn rij, en kies **Erase this person's data…**.
2. Lees wat de app over hem of haar heeft: chatregels en cadeaus, de plek in gastenlijsten en ranglijsten, het item in de volgerslijst, je notitie over hem of haar met eerdere versies, de bewaarde afbeelding.
3. Druk op **Erase**.

Het wordt voorgoed gewist, niet naar de Prullenbak verplaatst. De regels van alle anderen blijven precies zoals ze waren. Als het vak zegt dat een live nog bezig is, wis dan opnieuw nadat die live is afgelopen: de chat van een lopende live wordt niet aangeraakt.

**Do not store this person again** is voor je aangevinkt. Daarmee laat de app hem of haar weg uit elke latere live, lijst en melding. Om hem of haar te herkennen bewaart hij een versluierd teken van het TikTok-ID, niet de naam. Ze worden nog wel getoond in de livekijker terwijl een live loopt; daarvan wordt niets bewaard.

### Wat blijft er als ik een persoon wis?
1. Opnames, clips, schermafbeeldingen en kaarten. Uit een video of een afbeelding kan niet één persoon worden gehaald; verwijder het bestand als het die persoon toont.
2. Bestanden die je hebt geëxporteerd. Het vak vertelt hoeveel bestanden in `Exports` hem of haar noemen.
3. Wat andere mensen in de chat over hem of haar typten.
4. De totalen van een live, zoals diamanten en reacties. Het zijn gewone getallen.
5. Alles wat al is verstuurd: een rapport, een melding op Discord of Telegram, een bestand gemaakt voor een andere pc.

De kopieën van de database in `Backups` worden ook opgeschoond: de dagelijkse, en de kopieën die bewaard bleven toen je een bestand van een andere pc importeerde (met "before-import" of "replaced" in hun naam).

Een persoon wordt gevonden via zijn TikTok-ID, dus iemand anders met dezelfde weergavenaam wordt nooit aangeraakt. Een account dat je volgt, wordt niet zo gewist: [verwijder in plaats daarvan het account](#how-do-i-stop-watching-an-account).

### Hoe sla ik een gewiste persoon weer op?
Rechtsklik op de persoon (in de kijker van een live waarin hij of zij zit) en kies **Store this person's data again…**. Wat is gewist, komt niet terug.

### Wat wordt er bewaard voor elke live?
Elke reactie, elk cadeau, elke volg en elke deling; likes per persoon; wijzigingen van gasten; scores van battles en games; de ranglijst van TikTok; het aantal kijkers in de tijd; en iedereen die in de room is gezien. Mensen die één voor één binnenkomen, worden niet bewaard tenzij je Settings → Live → **Log viewer joins** aanzet.

### Verlaat er iets mijn pc?
Alleen dit:

1. verzoeken aan TikTok;
2. de gebruikersnaam van een live waaraan wordt deelgenomen, naar de ondertekeningsdienst (Euler Stream) die de livechatbibliotheek gebruikt om de chat te openen;
3. verzoeken aan GitHub voor updatecontroles, en aan de Python package index als de app of zijn downloadhulpmiddelen updaten;
4. meldingen die je kiest naar ntfy te sturen;
5. meldingen die je kiest naar je eigen Discord-kanaal of Telegram-chat te sturen. Beide staan uit tot je ze instelt.

Er is geen telemetrie. De telefoon-app wordt door je eigen pc aan je eigen netwerk aangeboden en stuurt niets naar internet. Een rapport, een bedanklijst of een bestand voor een andere pc vertrekt alleen als je het zelf verstuurt. De [privacypagina](https://tthostkit.github.io/privacy.html) heeft de volledige verklaring.

### Hoe verhuis ik alles naar een nieuwe pc?
Settings → Storage → Move to another PC. Maak een bestand op de oude pc, kopieer het over, importeer het op de nieuwe en herstart. Het kopieert één keer; het is geen synchronisatie.

### Voegt importeren samen met wat op de pc staat?
Nee. Het vervangt de accounts, lives, posts, activiteit en mensen daar, nadat een kopie van de oude database in Backups is bewaard. Opnames, chatbestanden en posts die er al staan, worden nooit gewist of overschreven.

### Wat zit er in het bestand dat ik verhuis, en is het privé?
De database, je instellingen, de afbeeldingen van de gevolgde accounts en wat je hebt aangevinkt: chat, posts, opnames. Het is een gewoon zipbestand zonder wachtwoord, en het bevat de namen, reacties en cadeaus van anderen en je notities over kijkers. Houd het privé en wis het na de verhuizing. De koppelsleutel van je telefoon, de instellingen van de telefoon-app en de lijst met mensen die kunnen verbinden zitten er nooit in; meldingssleutels alleen als je ze aanvinkt. Een bestand importeren laat de telefoonkoppelingen van die pc zoals ze waren.

---

## 15. Updates

### Hoe update ik de app?
About → **Check for updates**, dan **Install update**. Je gegevens en instellingen blijven bewaard. De app kan ook zelf controleren: Settings → Updates.

### Hoe weet ik dat een update de echte is?
De app controleert het voor je. De lijst met controlesommen van elke release is ondertekend met de sleutel van het project; de app weigert een update waarvan de lijst daarmee niet is ondertekend, en controleert dan de download tegen de lijst. Als een van beide controles mislukt, wordt niets geïnstalleerd. Dit begint met versie 2.2.0: oudere versies controleren alleen de controlesom. Het installatiebestand dat je zelf downloadt, wordt door niets gecontroleerd; je kunt het met de hand vergelijken met `SHA256SUMS.txt`. Zie [Updaten](updating.md).

### Hoe update ik de downloadhulpmiddelen?
About → **Update download tools**. Dit verhelpt de meeste problemen die ontstaan nadat TikTok zijn site verandert.

### Ik heb het uit de Microsoft Store geïnstalleerd. Hoe wordt het bijgewerkt?
Door de Store, zoals elke Store-app. In de Store-versie zijn de eigen updatecontrole van de app en zijn updates van de downloadhulpmiddelen (yt-dlp, gallery-dl) uitgeschakeld, en About zegt **Updates come from the Microsoft Store**: de regels van de Store laten een app geen nieuwe code downloaden, en de bestanden van een Store-app kunnen niet worden gewijzigd. Nieuwe downloadhulpmiddelen komen mee met elke Store-update.

### Kan ik wisselen tussen de Store-versie en de versie van deze website?
Ja. Beide bewaren instellingen, opnames en statistieken in dezelfde mappen, dus elk vindt wat de ander bewaarde. De Store-versie verwijderen wist ze niet. De Store-versie is ondertekend door Microsoft, dus Windows toont geen blauwe waarschuwing als je hem installeert.

### Hoe zie ik wat er is veranderd?
Lees de [changelog](../CHANGELOG.md) of de [releasepagina](https://github.com/tthostkit/tthostkit/releases).

---

## 16. Als er iets misgaat

### Hoe controleer ik of alles werkt?
About → **Test with TikTok**. Het controleert elk account, verbindt met een live als er een bezig is, en neemt een korte tijd op. TikTok moet daarvoor bereikbaar zijn.

### De zijbalk zegt Offline. Wat doe ik?
TikTok is niet bereikbaar. Verbind je VPN of controleer je proxy. De app probeert het zelf opnieuw en gaat verder als TikTok antwoordt.

### Er staat dat TikTok controles beperkt. Wat betekent dat?
TikTok antwoordt voorlopig zonder gegevens, meestal omdat er te veel verzoeken van je verbinding kwamen. De app laat die controles rusten, elke keer langer, en probeert het zelf opnieuw. Lives, chat en opnemen blijven meestal werken. Langere controletijden in Settings → Monitoring helpen.

### Een gast wordt als een getal getoond. Waarom?
TikTok stuurt gasten als gebruikers-id's. De naam wordt ingevuld zodra ze chatten, liken of in de ranglijst komen, en wordt onthouden voor latere lives.

### Waar zie ik wat de app doet?
About → **Open logs**, of **Ctrl+Shift+G** overal vandaan. De bestanden staan in `Logs` in je gegevensmap; **Open log folder** op About opent hem.

### Hoe zet ik mijn instellingen terug?
Sluit de app, hernoem `%APPDATA%\TTHostKit\settings.json` en start de app opnieuw. Je gegevens worden niet aangeraakt.

### Waar meld ik een probleem?
[Open een issue](https://github.com/tthostkit/tthostkit/issues/new/choose) met de versie uit About, wat je deed, wat er gebeurde en de laatste regels van het logboek. Verwijder gebruikersnamen die je niet openbaar wilt hebben. Meer oplossingen staan in [Problemen oplossen](troubleshooting.md).

---

## 17. Over de app

### Kan het privéaccounts volgen?
Nee. Een privéaccount wordt als privé gemeld, en er kan niets over worden gelezen.

### Is het geldbedrag exact?
Nee. Het vermenigvuldigt diamanten met de waarde die je instelt, als schatting. De uitbetaling van TikTok aan een maker is anders.

### Dekken de cijfers een hele live?
Ze dekken wat de app zag terwijl hij verbonden was. Alles van vóór hij meedeed, of terwijl hij was losgekoppeld, ontbreekt.

### Is dit verbonden met TikTok?
Nee. Het is een onafhankelijk hulpmiddel. Gebruik het verantwoord, en respecteer de rechten en privacy van makers.

---

## 18. Vastleggen en delen

### Hoe maak ik een schermafbeelding van de app?
Druk in een willekeurig venster van de app op **Ctrl+Shift+S**, of klik onderaan de zijbalk op **Capture** → **Screenshot**. Het venster vooraan wordt bewaard als PNG in `Screenshots/<account>` en gekopieerd naar het klembord.

### Hoe neem ik de app op met geluid?
Druk op **Ctrl+Shift+R**, of Capture → **Record**. Een klein rood label met een timer en een stopknop verschijnt boven de titelbalk; het staat niet in de opname. Druk nogmaals op de sneltoets of op de stopknop om af te ronden. De MP4 wordt naast de schermafbeeldingen bewaard. Geluid is wat de pc afspeelt; zet het uit met Capture → **Record sound**.

### Hoe neem ik op in de vorm van TikTok?
Capture → **Recording shape** → 9:16. Voor een beeld dat het kader vult, zet je eerst **Presentation mode** aan.

### Wat is de presentatiemodus?
Capture → **Presentation mode**, of **Ctrl+Shift+P**. De zijbalk verdwijnt, de tekst wordt groter en het venster wordt 9:16, dus een opname heeft al de vorm van TikTok en is leesbaar op een telefoon. **Esc** verlaat hem.

### Hoe leg ik maar één paneel vast?
Rechtsklik op een bord (Top gifters, een grafiek, de scorecard) → **Save as image** of **Record this**. Niets anders op het scherm komt in het resultaat.

### Hoe maak ik een bedankkaart voor mijn topgifters?
Analytics → Host → Broadcasts → kies de live → **Export** → **Share card** → **Top gifters card**. De afbeelding wordt bewaard, getoond in een voorbeeld en gekopieerd naar het klembord, samen met een voorgesteld bijschrift. Gifters verschijnen met hun profielfoto's.

### Welke andere kaarten zijn er?
**Battle result**, **Live recap** en **Milestone** (een volgersmijlpaal, of een nieuw record voor piekkijkers). **Animated card** maakt korte video's: een leaderboardrace, een diamantenteller en een herhaling van de battlescore.

### Hoe krijg ik alles voor een post in één keer?
Export → **End-of-live pack**. Eén map met de terugblikkaart, de kaart met topgifters, de bijschriften en, als de live is opgenomen, de hoogtepuntenfilm.

### Hoe verander ik de grootte van kaarten?
Settings → Capture → **Card size**: 9:16 voor TikTok, Reels en Shorts, 1:1 voor een feedpost, 16:9 voor YouTube.

### Hoe zet ik mijn kleuren en naam op alles?
Settings → Capture → **Brand kit**: twee kleuren, de vermelding van je editor en de hashtags voor bijschriften. Elk account kan een eigen hebben (Accounts → het account → zijn eigen instellingen). Schermafbeeldingen, paneelafbeeldingen en opnames van die host krijgen een smalle strook met de foto van de host, zijn naam en je vermelding.

### Wat is de veilige-zonegids van TikTok?
Hij markeert waar de eigen knoppen en het bijschrift van TikTok op een staande video zitten. Zet hem aan via het menu Capture of op een kaartvoorbeeld. Het is alleen een gids en staat nooit in een bewaard bestand. De zones zijn bij benadering: TikTok publiceert geen exacte cijfers.

### Hoe bewaar ik het moment dat net gebeurde in een live?
Druk op **Ctrl+Shift+L** (Capture → **Save the last 30 seconds**). Het knipt de laatste 30 seconden uit de opname die al loopt naar `Clips/<account>`. De live moet worden opgenomen; de app zegt het als dat niet zo is. De lengte staat in Settings → Capture.

### Waar komen de afbeeldingen van gifters vandaan?
De app bewaart de afbeelding van elke gifter zodra zijn cadeau binnenkomt. Voor lives die vóór versie 1.9.0 zijn bewaard, probeert hij de link van TikTok van toen; die links verlopen na een paar dagen, dus oudere gifters kunnen een initiaal tonen.

---

## 19. Analyse en rapporten

### Hoe is de pagina Analytics opgebouwd?
Zes lenzen boven aan: **Overview**, **Host**, **Posts**, **Gifters**, **Audience** en **Reports**, elk met eigen overzichten eronder. Elk overzicht heeft dezelfde opbouw: de vraag, het antwoord in een of twee zinnen, de kerncijfers, één grafiek, dan de tabellen.

### Waar begin ik in Analytics?
Kies een lens. Hij opent op een **Summary**: de kernantwoorden van die lens, één grafiek, en elk overzicht met wat het zegt. Druk op **See more** of **Open** om een overzicht volledig te lezen.

### Sommige knoppen van Analytics ontbreken in een klein venster. Waar zijn ze gebleven?
In **More** aan het eind van de balk (vergelijken, de waarde van een diamant, Goal), tabbladen in **More views** aan het eind van de tabrij, en lenzen in **More lenses**. Er wordt niets verwijderd: maak het venster breder en ze komen terug in de rij.

### Hoe bekijk ik één periode, of vergelijk ik er twee?
Kies de periode naast de lenzen (alles, de laatste 7, 30 of 90 dagen, deze maand, vorige maand, dit jaar, of **Custom dates…** voor twee willekeurige datums). **Compared with the period before** voegt bij elk getal de verandering ten opzichte van de periode ervoor toe. Elk overzicht op de pagina volgt beide.

### Hoe zie ik het geven over een periode, voor één account of alle?
Analytics → Gifters → **Over time**. Kies de periode op de balk. Je krijgt diamanten, waarde, cadeaus en gifters per dag, week of maand (**Steps** verandert de indeling), de topgifter van elke stap, en wie er in de periode gaf. **All accounts together** telt elk account op, en de twee tabellen onderaan zetten elk account dat je hebt toegevoegd naast elkaar. Het telt de cadeaus die de app zag terwijl hij met elke live verbonden was.

### Hoe stel ik in wat een diamant waard is?
Klik op de knop voor de waarde van een diamant op de balk van Analytics (in een smal venster staat hij onder **More**). Stel de waarde en het valutasymbool in, voor elk account of alleen voor het getoonde. Dezelfde twee staan in Settings → Insights & clips. Elk geldbedrag in de app gebruikt ze. Het is een schatting: de echte uitbetaling van TikTok varieert.

### Hoe stel ik een maanddoel in?
Analytics → **Goal**. Stel diamanten en nieuwe volgers voor de maand in. Overview → **Goals** toont dan waar je staat, waar de maand bij dit tempo eindigt en hoeveel lives er nog nodig zijn.

### Wie moet ik proberen terug te winnen?
Analytics → Gifters → **Win back**: vaste gifters die de laatste drie lives of meer hebben gemist, gerangschikt naar wat ze vroeger gaven. **Lifecycle** toont hoe lang gifters blijven en wanneer ze gewoonlijk stoppen.

### Wanneer komen cadeaus, en wat zijn battles waard?
Gifters → **Gift timing** toont het beste deel van een live en hoeveel er kwam tijdens battles of met een gast in beeld. Host → **Battles** vergelijkt diamanten per minuut in en buiten battles, per tegenstander, en toont gifters die alleen in battles geven.

### Bouwt mijn publiek op of loopt het weg?
Audience → **Loyalty**: van de mensen die in een week voor het eerst zijn gezien, hoeveel er de weken erna terug waren. **Funnel** toont hoeveel kijkers chatten, volgen en geven. **New followers** toont hoeveel mensen die volgden terugkwamen.

### Wat moet ik herhalen, en hoe lang moet ik live gaan?
Host → **What to repeat** rangschikt je lives op dag, tijd van de dag, lengte, en of er een battle of een gast was. **Length** toont waar diamanten per minuut afnemen.

### Waar praten mensen over in de chat?
Host → **Chat topics**: de meest gebruikte woorden (door minstens twee mensen) en de gestelde vragen, met wat stijgt ten opzichte van de periode ervoor.

### Hoe vergelijk ik meerdere hosts?
Reports → **Hosts side by side**: één rij per gevolgde host op dezelfde maten, elk met zijn eigen diamantwaarde.

### Hoe krijg ik een rapport om te versturen?
Voor een periode: Reports → **Make the report** opent een rapport van één pagina voor het account en de periode op de balk; **Save as PDF** bewaart het als PDF. Een maandrapport wordt ook vanzelf gemaakt vroeg in elke maand (Settings → Goals & reports). Voor één live, zie [Hoe stuur ik de host een rapport van één live?](#how-do-i-send-the-host-a-report-of-one-live)

### Wat zijn de meldingen over ongewone lives?
Na een live zegt de app het als het een record was, ver onder je gebruikelijke cijfers lag, of een topgifter na een pauze terugbracht. Kies welke je krijgt in Settings → Notifications.

### Hoe ver terug gaan deze, en wat missen ze?
Ze dekken elke bewaarde live in de periode. Cijfers dekken alleen wat de app zag terwijl hij verbonden was. Loyalty en New followers hebben lives in minstens twee verschillende weken nodig voordat ze iets zeggen.

### Hoe bedank ik de mensen die in mijn laatste live gaven?
Analytics → Gifters → **Thank-you list**. Hij toont de topgevers, eerste gevers, mensen die terugkwamen en nieuwe volgers van de nieuwste live, met drie knoppen **Copy**: een korte tekst voor een bijschrift, een langere voor een vastgezette reactie, en alleen de @handles. De **Supporters to thank** van het Dashboard heeft ook een snelle kopie. De app plaatst niets; jij plakt het.

### Hoeveel heb ik elke maand verdiend?
Analytics → Reports → **Income by month**: lives, uren, diamanten en hun geschatte waarde voor elke maand, met het aandeel van het platform en de vergoeding van het agentschap als take-home aan staat. Bewaar het als spreadsheet of als pagina om af te drukken. Het is een schatting uit de cadeaus die de app zag, niet de uitbetaling van TikTok; de laatste kolom telt lives die de app maar deels zag.

### Kan ik mijn cijfers uit TikTok Studio overnemen?
Ja, uit een bestand. Download een CSV of XLSX van de analysepagina's van TikTok Studio, dan Analytics → Audience → From TikTok Studio → **Import from TikTok Studio…**. Controleer het voorbeeld: de app is geschreven zonder voorbeeld van de bestanden van TikTok, dus hij toont elke kolom en vraagt wat elke is voordat hij iets bewaart. Geïmporteerde cijfers zijn als geïmporteerd gemarkeerd, en **Remove imported numbers…** haalt ze er weer uit. Zie de [gids](user-guide.md#numbers-from-tiktok-studio).

---

## 20. Hulpmiddelen tijdens de live en voor hosts

### Waarom synchroniseren de volgers van een account niet, en hoe zie ik wat het doet?
Open het account → Followers. De regel onder het aantal zegt wat er gebeurt: nu aan het lezen (met een draaiend pictogram, een lopende teller en een voortgangsbalk), wanneer de volgende keer lezen aan de beurt is, of waarom het wacht (TikTok is niet bereikbaar, TikTok beperkt het lezen van lijsten, monitoring is gepauzeerd, de lijst is uitgezet of privé). Lijsten worden standaard één keer per dag opnieuw gelezen; **Sync** leest nu. De zijbalk en de kop van het account tonen hetzelfde zolang een controle loopt.

### Hoe word ik gewaarschuwd als de room leegloopt?
Het paneel **Alerts** van de co-pilot waarschuwt als kijkers of het chattempo binnen een bepaalde tijd met een bepaald aandeel dalen. Settings → Live helpers → Drop alerts stelt het aandeel, de tijd, de stille periode na een waarschuwing in, en of kijkers, chat of beide worden bewaakt.

### Hoe weet ik wanneer een topsupporter binnenkomt?
De co-pilot meldt het één keer als iemand uit de segmenten die je koos binnenkomt of voor het eerst praat, met een optioneel geluid. Settings → Live helpers → Supporter arrives. TikTok stuurt niet elke binnenkomer in een grote room, dus een aankomst kan in plaats daarvan bij hun eerste reactie of cadeau verschijnen.

### Wat is de regel onder de battlebalk?
Het verschil, hoe snel elke kant scoort en wat je per minuut nodig hebt om gelijk te komen. De slotseconden worden gemarkeerd. Settings → Live helpers → Battles stelt de lengte van dat venster in.

### Wat krijg ik na elke live?
Een samenvatting: de topmomenten, de grootste dalingen in kijkers, iedereen die nieuw is onder je topgifters en tot vijf suggesties. Hij wordt bewaard in Exports en verschijnt op Activity. Settings → Live helpers → After a live.

### Hoe zet ik een doelbalk, ranglijst of recente cadeaus in OBS?
Settings → Live helpers → **Overlays for OBS**, en herstart dan de app. Open `http://127.0.0.1:8765/` voor de adressen (doelbalk, ranglijst, recente cadeaus, poll en winnaar) en voeg er een toe als Browser-bron. Ze werken alleen op deze pc en gebruiken je merkkleuren.

### Hoe zie ik wat ik overhoud na het platform en mijn agentschap?
Settings → Goals & reports → Take-home: stel het aandeel van het platform en de vergoeding van het agentschap in. Analytics → Overview toont dan take-home naast de geschatte waarde.

### Kan het livedoel vanzelf omhoog gaan?
Ja. Settings → Goals & reports → "Raise the live goal when it is reached", met de stap en een optionele limiet.

### Hoe stuur ik een bericht naar een supporter die stil is geworden?
Rechtsklik op de persoon → **Copy a message for them**. Je eigen sjabloon wordt ingevuld en gekopieerd; plak het waar je het wilt versturen. De app verstuurt niets.

### Tillen posts de volgende live op, en welk tijdsverschil werkt het best?
Analytics → Posts → **Posts and lives** vergelijkt de live na elke post met je gebruikelijke cijfers, en toont welk tijdsverschil tussen posten en live gaan het best werkte, met op hoeveel posts dat rust.

### Hoe vergelijk ik mezelf met één andere host?
Analytics → Reports → **Rival**. Kies de rivaal in Settings → Goals & reports, of laat het leeg voor de gevolgde host met wie je de meeste kijkers deelt. Het toont ook hun gifters die nooit in jouw lives zijn gezien.

### Wat is de voorspelling?
Analytics → Overview → **Forecast** schat diamanten voor de uren dat je live wilt gaan, uit je recente lives, met een waarschijnlijk bereik. Het is een schatting, geen belofte.

### Hoe verberg ik spam en markeer ik woorden in de co-pilot?
Settings → Live helpers → Spam and warn words. Een bericht dat te vaak wordt herhaald, blijft buiten de lijsten. "My warn words" is je eigen lijst; ze zegt niets over de regels van TikTok.

### Wat is de moderatorweergave?
De co-pilot zonder geldbedragen, voor iemand die helpt in de room. Je kunt ook kiezen welke panelen hij toont.

### Kan de app cadeaus hardop voorlezen terwijl ik live ben?
Ja, zolang de co-pilot voor die live open is. Klik op de luidsprekerknop in de co-pilot. Kies wat wordt gesproken en het kleinste cadeau dat een regel waard is. Het is alleen op je pc te horen; er wordt niets naar de live gestuurd. Sluit de co-pilot en het stopt. Een pc zonder geïnstalleerde stem speelt in plaats daarvan korte geluiden af.

### Hoe houd ik een eerlijke weggeefactie?
Co-pilot → Giveaway. Stel de regel in, lees hem voor en druk op Draw. De winnaar wordt gekozen door de veilige toevalsbron van de computer. "Copy proof" geeft de tijd, de regel, hoeveel mensen meededen en de winnaar. Een nieuwe trekking wordt als nieuwe trekking vastgelegd.

### Kan de app een poll of een winnaar in de chat plaatsen?
Nee. De app leest een live alleen. Het tabblad Poll toont een regel om hardop te zeggen en telt dan één stem per persoon uit de chat, zolang de co-pilot open is met de poll lopend.

### Hoe word ik herinnerd vóór een live die ik heb gepland?
Menu van de co-pilot → **Before you go live…**, of de knop **Before you go live** op de pagina Live van het account → Weekly plan. Voeg je tijdsloten toe. De melding komt 15 minuten ervoor; verander dat naast "Remind me". Ze komt alleen als de app draait.

### Kunnen andere hulpmiddelen reageren op grote cadeaus?
Settings → Live helpers → Gift-tier triggers. Er wordt een regel geschreven naar `Triggers/events.jsonl` in de gegevensmap als een cadeau een niveau bereikt, en verstuurd naar `/api/events` als overlays aan staan. Alleen op deze pc.

---

## 21. Samenwerken in een team

### Hoe laat ik een helper de telefoon-app gebruiken?
Settings → Phone app → **People who can connect**. Typ hun naam, kies **Full access** of **View only** en druk op **Add a person**. Een link en een code worden één keer getoond: ze scannen de code, of jij stuurt hun de link. Ze moeten in hetzelfde netwerk zitten als de pc. Geef niemand je eigen code. Zie [Deel het met helpers](phone.md#share-it-with-helpers-a-link-for-each-person).

### Wat kan een helper met alleen kijken zien?
Alles wat iemand met volledige toegang kan zien: lives, chat, cadeaus, supporters, opnames, analyse en overdrachtsnotities. View only beperkt wat iemand kan wijzigen, niet wat hij kan zien. Ze kunnen niet pauzeren, opnemen, een account toevoegen of, tenzij je het toestaat, notities schrijven.

### Wie kan mijn notities over kijkers lezen?
Alleen jij, op de pc, tot je Settings → Phone app → **Show notes about viewers in the phone app** aanzet. Het staat standaard uit. Eenmaal aan kan iedereen die met de telefoon-app is gekoppeld ze lezen, en wie volledige toegang heeft kan ze schrijven. Overdrachtsnotities bij een account zijn anders: die kan iedereen die is gekoppeld altijd lezen.

### Hoe stop ik één helper?
Settings → Phone app → People who can connect → de prullenbak naast hun naam. Hun link werkt niet meer en een telefoon die ze open hebben, wordt binnen seconden losgekoppeld. Niemand anders wordt geraakt. **New link** geeft hun een nieuwe link en beëindigt de oude.

### Hoe stuur ik de host een rapport van één live?
Open de eerdere live en druk op **Report** (of Analytics → Host → Broadcasts → Export → **Report to send to the host…**). Save HTML geeft één bestand dat in elke browser opent en naar PDF kan worden afgedrukt; Copy text geeft hetzelfde voor een chatapp. Het noemt kijkers en hun cadeaus, dus stuur het alleen naar mensen die dat mogen zien.

### Kunnen meldingen naar de Discord of Telegram van mijn team gaan?
Ja, met je eigen Discord-webhook of Telegram-bot: Settings → Notifications → Alerts for a team. Plak een Discord-webhooklink, of een Telegram-bottoken en chat-ID, zet het aan en stuur een test. Kies in de tabel Events welke meldingen daarheen gaan.

### Wat stuurt een melding naar Discord of Telegram, en wie ziet het?
Alleen de tekst van de meldingen die je aanvinkte: het account, wat er gebeurde en soms de naam of woorden van een kijker. Het gaat naar Discord of Telegram, en iedereen in dat kanaal of die chat kan het lezen. Er wordt niets verstuurd zolang het kanaal uit staat.

### Is mijn Discord-webhooklink of Telegram-bottoken veilig in de app?
Hij wordt bewaard in het instellingenbestand op deze pc, verborgen getypt en nooit in het logboek geschreven. De app stuurt hem alleen naar de eigen adressen van Discord en Telegram. Behandel hem als een wachtwoord; als hij lekt, verwijder dan de webhook of trek het token in.

### Waar moet een team afspraken over maken?
Wie de namen en cadeaus van kijkers mag zien, waarheen rapporten en meldingen worden gestuurd en wie bestanden na gebruik wist. Een korte lijst staat in [Privacy als een team het gebruikt](phone.md#part-3-privacy-when-a-team-uses-it).
