# Problemen oplossen

## Begin hier: drie controles die de meeste problemen oplossen

1. **Kijk in Logs.** About → **Open logs** (of Ctrl+Shift+G) zegt in gewone woorden wat er mislukte en waarom. De bestanden staan in `<data folder>\Logs`.
2. **Kijk onderaan de zijbalk.** Daar staat of de app kijkt, gepauzeerd is, offline is of door TikTok wordt beperkt.
3. **Controleer de versie.** **About** toont haar en heeft de updateknop. Veel fouten zijn al opgelost in de nieuwste versie.

Zoek hieronder je probleem op naar waar het gebeurt. Elke rij zegt wat je ziet, waarom, en wat je moet doen.

- [Installeren en starten](#installing-and-starting)
- [Taal](#language)
- [Verbinden met TikTok](#connecting-to-tiktok)
- [Meldingen op de pc](#alerts-on-the-pc)
- [Meldingen op je telefoon](#alerts-on-your-phone)
- [De telefoon-app](#the-phone-app)
- [Opnemen](#recording)
- [Kijken en replay](#watching-and-replay)
- [Mensen, lijsten en cijfers](#people-lists-and-numbers)
- [Opslag](#storage)
- [Bijwerken](#updating)
- [Op een Mac](#on-a-mac)
- [De instellingen terugzetten](#reset-the-settings)
- [Een probleem melden](#report-a-problem)

## Installeren en starten

| Wat je ziet | Waarom | Wat je moet doen |
|---|---|---|
| Een blauw venster: **Windows protected your PC** | Het installatieprogramma is niet ondertekend met een betaald certificaat, dus Windows waarschuwt ervoor zoals bij elk nieuw programma van een kleine ontwikkelaar | Klik op **More info** en dan op **Run anyway**. Je kunt het bestand eerst controleren: zie "Check your download" op de [downloadpagina](https://tthostkit.github.io/download.html). |
| De PowerShell-regel downloadde alles, en daarna werd er niets ingesteld | Een oudere versie van de installatieregel kon haar set-up niet uitvoeren op een pc met het standaard scriptbeleid van Windows | Voer dezelfde regel opnieuw uit: ze start de set-up nu op een manier die dat beleid toestaat, en zegt duidelijk als een stap mislukt. |
| De installatie lijkt minutenlang vast te zitten | De eerste installatie downloadt de onderdelen waarop de app draait | Laat het staan. Het heeft internet nodig en duurt meestal een paar minuten. |
| De app start niet | De bestanden of pakketten zijn beschadigd | Voer het installatieprogramma opnieuw uit; het herstelt de app en behoudt je gegevens en instellingen. Kijk daarna in `Logs\tthostkit.log`. |
| Het Desktop-pictogram doet niets, of er zijn er twee | Je Desktop wordt via OneDrive tussen pc's gedeeld en het pictogram is op een andere pc gemaakt | Gebruik het pictogram met de naam **TT HostKit (this PC's name)**, of het item in het Startmenu. Vanaf versie 2.0.6 geeft het installatieprogramma elke pc een eigen pictogram. |
| De app opent maar toont geen accounts of gegevens | Ze leest een andere gegevensmap | Settings → Storage → **Data folder**: leeg betekent de standaard. Wijs hem terug naar de map met je gegevens en start opnieuw. |
| Een pagina die ik gebruikte is weg uit het menu | Ze is verborgen met **Show these areas** | Settings → Essentials → **Show these areas**: zet haar weer aan. Er is niets verwijderd. |
| Logs staat niet in het menu | Het is verhuisd naar About | About → **Open logs**, of Ctrl+Shift+G. |
| Ctrl+nummer opent een andere pagina dan eerst | De nummers volgen het menu, dat Recordings erbij kreeg | Ctrl+1 tot Ctrl+9 zijn Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings; Ctrl+0 is About. |
| Het venster sluit maar de app draait nog | Dat is de instelling **Close button hides to tray** | Klik met rechts op het pictogram in het systeemvak → **Quit**, of zet de instelling uit in Settings → General. |

## Taal

| Wat je ziet | Waarom | Wat je moet doen |
|---|---|---|
| De app staat in een taal die ik niet kan lezen | Er is per ongeluk een taal gekozen, of de app nam de taal van de pc over | Klik met rechts op het pictogram in het systeemvak → het item met de wereldbol dat eindigt op "· Language" → **English**, de eerste in de lijst. Of open Settings → General: de knop met **English** naast de eerste instelling staat altijd in het Engels. De app verandert meteen. |
| Letters verschijnen als lege vakjes | De pc heeft geen lettertype voor dat schrift. Windows 11 heeft er een voor elke taal van de app; een oudere Windows misschien niet | Ga terug naar het Engels zoals in de rij hierboven. Het toevoegen van de taal in Windows Settings → Time & language kan de lettertypen installeren; kies haar daarna opnieuw. [Meld het](#report-a-problem) alsjeblieft met de taal en je Windows-versie. |
| Sommige tekst staat nog in het Engels | Chat, namen en cadeaunamen worden getoond zoals TikTok ze verstuurt; een paar systeemknoppen (Yes, No, Cancel) en getypte trefwoorden blijven Engels; de help en de website zijn alleen in het Engels | Dat is normaal. Een hele zin van de app die in het Engels is gebleven, is een ontbrekende vertaling: [meld het](#report-a-problem). Zie [Why is some text still in English?](faq.md#why-is-some-text-still-in-english) |
| Een vertaling is fout of leest vreemd | De vertalingen zijn door een machine gemaakt en nog niet gelezen door moedertaalsprekers | [Meld het](#report-a-problem), of verbeter het zelf: zie [A translation is wrong. How do I fix it?](faq.md#a-translation-is-wrong-how-do-i-fix-it) |
| Een venster bleef in de oude taal nadat ik hem had gewijzigd | Een venster dat los is geopend (een replay, de co-pilot, de live viewer) behoudt zijn tekst | Sluit dat venster en open het opnieuw. |
| Een oude melding in Activity staat in een andere taal | Meldingen worden bewaard in de taal waarin ze zijn gemaakt | Dat is normaal. Nieuwe meldingen gebruiken de nieuwe taal. |
| De telefoon-app staat in een andere taal dan de pc | Op die telefoon is een taal gekozen | Op de telefoon: More → Language → **Same as the PC**. |
| Een instelling negeert het woord dat ik typte | Waar een instelling trefwoorden opsomt om te typen, begrijpt ze alleen de getoonde Engelse woorden | Typ het Engelse woord dat in de hulpregel van de instelling staat. |

## Verbinden met TikTok

| Wat je ziet | Waarom | Wat je moet doen |
|---|---|---|
| De zijbalk zegt **Offline - TikTok unreachable** | De VPN staat uit, of TikTok wordt op je netwerk geblokkeerd | Verbind de VPN, of stel een proxy in via Settings → Network. De controles hervatten vanzelf. |
| Een account toont **Issue** | Verkeerde gebruikersnaam, het account is verwijderd of verbannen, of een tijdelijke blokkade | Open het account om het laatste probleem te lezen en druk dan op **Check now**. Als de gebruikersnaam is veranderd, voeg het account dan opnieuw toe onder zijn nieuwe naam. |
| Elk account mislukt bij zijn profiel- of postcontroles | TikTok heeft zijn website gewijzigd | About → **Update download tools**, en start dan opnieuw. Als het doorgaat, [meld het](#report-a-problem). |
| De zijbalk of een account zegt **TikTok is limiting checks** | TikTok antwoordt voorlopig zonder gegevens, meestal na veel verzoeken vanaf je verbinding | Je hoeft niets te doen: die controles rusten 15 minuten, daarna langer, en hervatten vanzelf. Een rust wordt onthouden als je de app opnieuw start, dus opnieuw starten verkort haar niet. Lives, chat en opnemen blijven meestal werken. Als het blijft gebeuren, verhoog dan de intervallen in Settings → Monitoring. |
| Te veel verzoeken, of botcontrolepagina's | De intervallen zijn te kort voor het aantal accounts | Verhoog de intervallen in Settings → Monitoring. |
| **Add account** zegt "Not a username" | Alleen @usernames en tiktok.com/@name-links worden geaccepteerd | Plak de gebruikersnaam (letters, cijfers, _ en ., 2 tot 24 tekens) of de profiellink. Een link naar één video of een deellink werkt niet. |
| Een account zegt dat het **is private now** | De eigenaar heeft het privé gemaakt | Zolang het privé is, kan er niets worden gelezen. De app blijft stilletjes controleren en gaat verder als het weer openbaar wordt. |

## Meldingen op de pc

| Wat je ziet | Waarom | Wat je moet doen |
|---|---|---|
| Helemaal geen pop-ups | Windows Niet storen of Focus staat aan, of pop-ups staan uit voor deze app | Windows Settings → System → Notifications → **TT HostKit**: On. Controleer in de app Settings → Notifications en of **Quiet** onderaan de zijbalk niet aan staat. |
| Geen pop-ups voor één account | Meldingen staan uit voor dat account | Open het account → zijn instellingen → **Alerts on**. |
| Pop-ups komen aan maar maken geen geluid | **Toast sound** staat uit, of het geluid is op niets gezet | Settings → Notifications → **Toast sound** en **Which sound**. |
| Mijn eigen geluidsbestand speelt niet af | Het bestand is verplaatst of is geen .wav | Kies het opnieuw in Settings → Notifications → **My own sound file**. Een ontbrekend bestand valt terug op het geluid van Windows. |
| 's Nachts komt er niets aan | Stille uren | Settings → Notifications → **Quiet**. |
| Spraakmeldingen zeggen niets | De co-pilot is gesloten, spraakmeldingen staan uit of zijn gedempt, of de pc heeft geen stem geïnstalleerd | Spraakmeldingen werken alleen zolang de co-pilot voor die live open is. Klik op de luidsprekerknop in de co-pilot. Als er geen stem is geïnstalleerd, kies dan geluiden, of voeg een stem toe in de spraakinstellingen van Windows. |
| Er komt niets aan in Discord of Telegram | Het kanaal staat uit, de link of token is fout, of die melding is niet aangevinkt | Settings → Notifications → **Alerts for a team** → **Send a test message**. Vink daarna de melding aan in de kolom Discord of Telegram van de tabel Events, onder Advanced. Do not disturb, stille uren en de "Alerts on" van een account houden deze ook tegen. |

## Meldingen op je telefoon

De volledige gids, met set-up, is [TT HostKit op je telefoon](phone.md#part-1-phone-alerts).

| Wat je ziet | Waarom | Wat je moet doen |
|---|---|---|
| De test komt nooit aan | De telefoon is niet geabonneerd op dit kanaal | Settings → Notifications: scan de code opnieuw in de ntfy-app, zet **ntfy push to phone** aan en druk op **Send test to phone**. |
| De test komt aan, echte meldingen niet | De telefoonschakelaar van die gebeurtenis staat uit | Settings → Notifications: zet de telefoonkolom aan voor de gebeurtenissen die je wilt. |
| Meldingen komen laat aan op Android | De telefoon brengt ntfy in slaap om batterij te besparen | Android Settings → Apps → ntfy → Battery → **Unrestricted**. |
| Meldingen stopten na **New topic** | De telefoon luistert nog naar het oude kanaal | Scan de nieuwe code. |

## De telefoon-app

De volledige gids, met koppelen, is [TT HostKit op je telefoon](phone.md#part-2-the-phone-app).

| Wat je ziet | Waarom | Wat je moet doen |
|---|---|---|
| De pagina laadt nooit op de telefoon | Verschillende netwerken, de firewall of een VPN | Dezelfde wifi als de pc (niet mobiele data, geen gastnetwerk). Sta **Python** toe op **Private** networks in Windows Firewall. Als de pc een VPN gebruikt, zet dan zijn "allow local network access" aan. |
| **Pair this phone** verschijnt | Deze telefoon heeft geen sleutel, of de sleutel is gewijzigd | Scan de code in Settings → Phone app. |
| Het werkte gisteren, vandaag niet | De pc slaapt, de app is gesloten of het adres van de pc is veranderd | Maak de pc wakker, open de app en scan de code opnieuw. |
| Settings zegt dat het **could not start on this port** | Een ander programma gebruikt de poort | Settings → Phone app → **Port**: probeer 8788. |
| Een helper ziet **View only** en geen knoppen | Ze zijn toegevoegd met alleen-kijken-toegang | Settings → Phone app → People who can connect → **Full access** naast hun naam. |
| Notities over kijkers verschijnen niet op de telefoon | Ze blijven op de pc totdat je ze deelt | Settings → Phone app → Advanced → **Show notes about viewers in the phone app**. Iedereen die is gekoppeld kan ze dan lezen. |
| **Send to phone** zegt "Not ready to send" | De telefoon-app staat uit of draait niet | Settings → Phone app: zet hem aan en koppel de telefoon één keer. |
| Een opname speelt niet af op de telefoon | Ze is geen MP4, of de telefoon kan haar niet decoderen | Settings → Live → **Recording format** → MP4 voor toekomstige opnames. Speel deze af op de pc. |

## Opnemen

| Wat je ziet | Waarom | Wat je moet doen |
|---|---|---|
| Opnemen start niet | ffmpeg ontbreekt | Voer `winget install Gyan.FFmpeg` uit in PowerShell, of stel het pad in via Settings → Live. Op een Mac: `brew install ffmpeg`. |
| Opnemen start niet in de Microsoft Store-versie | De Store-versie installeert ffmpeg nooit zelf | Voer één keer `winget install Gyan.FFmpeg` uit in PowerShell en start de app daarna opnieuw. |
| Lives worden niet vanzelf opgenomen | Auto-record staat uit | Settings → Live → **Auto-record lives**, of zet het aan voor één account in de instellingen van dat account. Recordings → **Status and missed lives** zegt welke accounts worden opgenomen en waarom de andere niet. |
| Ik weet niet of een live is opgenomen | De app houdt een lijst bij | Recordings → **Status and missed lives** toont elke live die niet of maar deels is opgenomen, met de reden, en de tijden waarop de app niet kon kijken. |
| "May have been missed" staat in de lijst, maar niemand was live | De app weet alleen dat ze twintig minuten of langer niet kon kijken | Je hoeft niets te doen. Het zegt wanneer de app niet keek, niet dat er een live was. |
| Een opname stopt na een paar uur | De maximale opnamelengte is bereikt | Settings → Live → **Maximum recording length**. Het kan per account worden ingesteld. |
| Oude opnames verdwijnen | **Recordings to keep per account** is ingesteld, of een opruimregel verwijdert ze | Settings → Live: 0 bewaart ze allemaal. About → Manage data toont de opruimregels. Markeer een opname op de pagina Recordings met **Keep for ever** en niets verwijdert haar. |
| **Clip with captions…** ontbreekt, of zegt dat ffmpeg het niet kan | De live heeft geen opname, of deze ffmpeg heeft geen ondertitelfilter | Clips hebben een opname van dat stuk nodig. Installeer de volledige ffmpeg: `winget install Gyan.FFmpeg`. |
| Opnames zijn erg groot | Ze worden precies bewaard zoals TikTok ze stuurde | Settings → Live → **Make recordings smaller**. De app verkleint elke opname na de live. |
| Een live werd niet opgenomen en Logs toont een fout van een oude versie | De geïnstalleerde versie is verouderd | About → update, of voer het nieuwste installatieprogramma uit. |

## Kijken en replay

| Wat je ziet | Waarom | Wat je moet doen |
|---|---|---|
| De viewer toont **Can't play this stream** | Het streamadres is verlopen, of de live is afgelopen | Sluit de viewer en open hem opnieuw. |
| Replay heeft chat maar geen video | Die live, of dat deel ervan, is niet opgenomen | Zet auto-record aan om de video in de toekomst te bewaren. Chat, cadeaus en cijfers worden bewaard voor elke live waar de app bij aansluit (Settings → Live → **Auto-connect to live chat**). |
| Een gast wordt getoond als **Guest #123456** | TikTok geeft gasten alleen als nummers | De naam wordt ingevuld zodra ze chatten, liken of in een ranglijst staan, en vanaf dan in elke live. |
| De battlebalk toont **Host 1234**, geen naam | De app sloot halverwege een battle aan; TikTok noemt hosts als een battle begint | De namen verschijnen als de volgende battle begint en worden voor die live onthouden. |
| Geen battle- of spelscore in de replay van een oude live | Scores werden niet bewaard vóór versie 1.4.0 (battles) en 1.5.0 (punten met meerdere gasten) | Lives die sindsdien zijn opgeslagen, hebben ze. |
| Het venster flikkert de eerste keer dat Browse opent | Een oude versie | Werk bij: dit is opgelost in 2.0.3. |

## Mensen, lijsten en cijfers

| Wat je ziet | Waarom | Wat je moet doen |
|---|---|---|
| De volgerslijst is korter dan het aantal van het profiel | TikTok geeft van een grote lijst maar een deel vrij, ongeveer 10.000 mensen | Dat is normaal. De app bewaart iedereen die ze heeft gekregen en markeert niemand als weg, tenzij bijna de hele lijst terugkwam. |
| Een lijst stopt bij 100 rijen | Lange lijsten laden 100 tegelijk | Druk onder de lijst op **Show more**. |
| Geldbedragen zien er verkeerd uit | De waarde van een diamant is een schatting die je kunt instellen | Settings → Insights & clips → **Value of one diamond** en **Currency symbol**. Elk account kan een eigen waarde hebben. |
| Een analyseoverzicht zegt dat er niets te tonen is | Geen lives in de gekozen periode | Kies bovenaan Analytics een langere periode. |
| Knoppen of tabbladen van Analytics ontbreken | Het venster is smal | Ze staan onder **More**, **More views** of **More lenses** aan het einde van elke rij. |
| Een TikTok Studio-bestand importeert de verkeerde cijfers | De app heeft een kolom verkeerd geraden; de kolomnamen van TikTok verschillen | **Remove imported numbers…**, importeer opnieuw en stel elke kolom zelf in via het voorbeeld. |
| Een paneel is tot een smalle streep geperst | Een oude opgeslagen scheidingslijn | Sleep de ruimte tussen de panelen. Vanaf 2.2.0 wordt een samengeperst paneel niet meer onthouden. |

## Opslag

| Wat je ziet | Waarom | Wat je moet doen |
|---|---|---|
| De schijf raakt vol | Opnames stapelen zich op | About → **Manage data**: verwijder opnames die ouder zijn dan een aantal dagen, of begrens hun totale grootte. Zie ook **Make recordings smaller** en **Recordings to keep per account**. |
| Ik heb een account verwijderd maar zijn bestanden staan er nog | Het vakje **Also remove its library** was niet aangevinkt toen het werd verwijderd | De bestanden staan in de gegevensmap onder Recordings, Downloads en ChatLogs, in een map met de naam van het account. Verwijder die mappen, of voeg het account opnieuw toe en verwijder het met het vakje aangevinkt. |
| Een bericht zegt dat de **database was restored from a backup** | Het bestand met de lijsten (accounts, lives, activiteit) was beschadigd, bijvoorbeeld door een stroomstoring of een volle schijf | Je hoeft niets te doen. De nieuwste dagelijkse kopie is op zijn plaats gezet en het beschadigde bestand is ernaast bewaard. Opnames en chatbestanden zijn los daarvan en worden niet geraakt; alles wat na de kopie van die dag is toegevoegd, ontbreekt in de lijsten. |
| Ik wil een oudere kopie van de database | De app bewaart er een per dag gedurende een week | Sluit de app. In de gegevensmap bevat `Backups` één bestand voor elke dag, met de datum in de naam (`tthostkit-<date>.sqlite3`; een kopie van vóór versie 2.2 begint met een oudere naam en werkt hetzelfde). Kopieer degene die je wilt over `tthostkit.sqlite3` in de gegevensmap en start de app. |
| `Backups` bevat een paar bestanden die op `-wal` en `-shm` eindigen die ik niet heb gemaakt | Een andere kopie van de app, gestart toen ze een lege gegevensmap zag, liet haar bijbestanden naast je database achter | Je hoeft niets te doen. Vanaf versie 2.2.1 verplaatst de app zulke bijbestanden naar `Backups` en opent ze je database zonder hen, omdat het samen openen van de twee hem leeg kon maken. Er wordt niets verwijderd en de eigen bijbestanden van je database blijven met rust. |
| De database heet `tthostkit.sqlite3` en het log `tthostkit.log`, niet de oudere namen | Versie 2.2 heeft ze hernoemd | De app hernoemt de oude bestanden bij haar eerste start na de update. Als een bestand dan in gebruik is, probeert ze het bij de volgende start opnieuw; ondertussen gaat er niets verloren. |
| Ik wil alles op een andere schijf | De gegevensmap kan worden verplaatst | Sluit de app, verplaats de map en zet daarna Settings → Storage → **Data folder** op de nieuwe plek. |
| Ik wil alles op een andere pc | Daar is een hulpmiddel voor | Settings → Storage → **Move to another PC**. Het kopieert één keer en vervangt de lijsten op de andere pc; het voegt niet samen. |
| Na het importeren van een bestand van een andere pc zijn de oude lijsten weg | Importeren vervangt accounts, lives, posts, activiteit en mensen | De database van daarvoor staat in de map `Backups` van de gegevensmap, met "replaced" in de naam. Sluit de app en kopieer hem over `tthostkit.sqlite3` om terug te gaan. Opnames en chatbestanden zijn niet aangeraakt. |

## Bijwerken

| Wat je ziet | Waarom | Wat je moet doen |
|---|---|---|
| De updateknop mislukt | De download werd onderbroken of kwam niet overeen met zijn controlesom, of een pakket kon niet worden geïnstalleerd | Er gaat niets verloren: een mislukte update zet de oude versie terug. Probeer het opnieuw, of voer het nieuwste installatieprogramma uit. |
| "This release is not signed with the project's key; nothing was installed" | De app controleert de handtekening van elke update en deze heeft er geen, of een verkeerde | Er is niets geïnstalleerd en er gaat niets verloren. Probeer het later opnieuw. Als het blijft, installeer die release dan niet met de hand: [meld het](#report-a-problem). |
| De app ging na het bijwerken terug naar de oude versie | De nieuwe versie kon niet starten op deze pc, dus de app maakte de update ongedaan | Ze installeert die versie een week lang niet meer zelf. Kijk in Logs voor de reden en [meld het](#report-a-problem); **Install and restart** op de pagina About probeert het opnieuw als je dat kiest. |
| De app toont nog de oude versie | Ze is niet opnieuw gestart | Klik met rechts op het pictogram in het systeemvak → **Quit** en open de app daarna opnieuw. |

## Op een Mac

De Mac-versie is een beta die nog niet op een echte Mac is geprobeerd. Zie [Can I use it on a Mac?](faq.md#can-i-use-it-on-a-mac)

| Wat je ziet | Waarom | Wat je moet doen |
|---|---|---|
| "No Mac download for this chip yet" | Die release heeft geen Mac-bestanden | Gebruik de nieuwste release; Mac-bestanden zitten erbij vanaf 2.0.6. |
| De app opent niet op een Mac met Apple-chip | De build is voor Intel en heeft Rosetta nodig | In Terminal: `softwareupdate --install-rosetta` |
| Opnemen start niet | ffmpeg is niet geïnstalleerd | In Terminal: `brew install ffmpeg` (Homebrew staat op brew.sh). |
| De app opnemen mislukt, of het beeld is zwart | De Mac heeft geen toestemming gekregen om het scherm op te nemen | System Settings → Privacy & Security → Screen Recording → sta TT HostKit toe en start dan opnieuw. |
| Een gedownload .dmg wordt geblokkeerd | Het is niet ondertekend | Installeer in plaats daarvan met de Terminal-regel. |
| De app sloot zichzelf bij het verlaten van de presentatiemodus | Opgelost in 2.2.3 | Werk bij naar de nieuwste versie. Dit is alleen gezien in geautomatiseerde Mac-controles. |

## De instellingen terugzetten

Sluit de app, hernoem `%APPDATA%\TTHostKit\settings.json` (op een Mac: `~/Library/Application Support/TTHostKit/settings.json`) en start de app opnieuw. Je accounts, opnames en geschiedenis staan niet in dat bestand en worden niet aangeraakt.

## Een probleem melden

[Open een issue](https://github.com/tthostkit/tthostkit/issues/new/choose) en vermeld:

1. de versie van de app, uit **About**;
2. Windows of Mac, en de versie ervan;
3. wat je deed, wat je verwachtte en wat er in plaats daarvan gebeurde;
4. de laatste 50 regels van `Logs\tthostkit.log`. Haal gebruikersnamen weg die je niet openbaar wilt hebben.
