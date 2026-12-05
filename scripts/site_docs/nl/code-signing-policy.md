# Beleid voor codeondertekening

**Status: het installatieprogramma is nog niet ondertekend voor Windows.** TT HostKit bereidt een aanvraag voor bij de
SignPath Foundation voor gratis codeondertekening voor open-sourceprojecten. Zolang die niet is geaccepteerd,
is `TTHostKit-Setup.exe` niet ondertekend, toont Windows zijn waarschuwing "Windows protected your PC" en
publiceert elke release SHA-256-controlesommen, zodat een download kan worden gecontroleerd.

**De kopie uit de Microsoft Store is wel ondertekend.** Vanaf versie 2.2.4 bouwt elke release ook een Microsoft Store-pakket (MSIX) uit dezelfde broncode. De Store ondertekent dat pakket, dus een kopie die uit de Store is geïnstalleerd opent zonder de waarschuwing. Het installatieprogramma op GitHub is ongewijzigd en nog steeds niet ondertekend.

Daarnaast controleert de app sinds versie 2.2.0 haar eigen updates: de lijst met controlesommen van de release is
ondertekend met een sleutel van dit project, en de app weigert een update waarvan de lijst niet
met die sleutel is ondertekend. Dat is geen codeondertekeningscertificaat van Windows en haalt de waarschuwing niet weg.
Zie [De eigen updatesleutel van het project](#the-projects-own-update-key).

Zodra het project is geaccepteerd, dragen releases deze verklaring:

> Free code signing provided by SignPath.io, certificate by SignPath Foundation

Het certificaat is van de SignPath Foundation, dus Windows toont **SignPath Foundation**
als uitgever van het installatieprogramma.

## Wat wordt ondertekend

Alleen `TTHostKit-Setup.exe`, het installatieprogramma, gebouwd uit de broncode in
[tthostkit/tthostkit](https://github.com/tthostkit/tthostkit). Het bevat de eigen
bestanden van dit project en niets van anderen; de volledige lijst staat in de
[vermeldingen van derden](https://github.com/tthostkit/tthostkit/blob/main/THIRD-PARTY-NOTICES.md).

## De eigen updatesleutel van het project

`SHA256SUMS.txt`, de lijst met controlesommen voor de Windows-bestanden van een release, wordt in de build
ondertekend met een Ed25519-sleutel. De handtekening wordt ernaast gepubliceerd als `SHA256SUMS.txt.sig`. De privéhelft
is een geheim van de GitHub-repository en wordt alleen door de build gebruikt; de openbare helft zit in de app
(`tthostkit/update_key.py`). Voordat een update wordt geïnstalleerd controleert de app de handtekening op de
lijst en daarna de download tegen de lijst, en installeert niets als een van beide faalt.

Vanaf versie 2.2.0 wordt de lijst met controlesommen van de Mac-bestanden (`SHA256SUMS-mac-*.txt`) op
dezelfde manier ondertekend, met de handtekening ernaast. Niets controleert die handtekening voor u: hij is er voor
wie een Mac-download met de hand wil controleren.

Wat dit niet dekt: het installatieprogramma dat iemand met de hand downloadt, de installatieregels voor Windows en Mac
(die alleen de controlesom controleren) en een git clone. Het beschermt ook niet tegen iemand die
de repository zelf heeft overgenomen.

## Hoe een release wordt gebouwd

1. Een versietag (bijvoorbeeld `v2.0.4`) wordt naar de repository gepusht.
2. GitHub Actions voert [`build-installer.yml`](https://github.com/tthostkit/tthostkit/blob/main/.github/workflows/build-installer.yml)
   uit op een Windows-runner van GitHub. Er wordt niets op een persoonlijke computer gebouwd.
3. De build zipt de bestanden die git bijhoudt en compileert het installatieprogramma. Daarna installeert hij het resultaat
   in een tijdelijke map, voert daar de tests van de app uit en verwijdert het weer.
4. Na acceptatie stuurt dezelfde run het installatieprogramma naar SignPath. Een ondertekeningsverzoek wordt
   voor elke release met de hand goedgekeurd, en SignPath controleert of het bestand uit deze build van
   deze repository komt.
5. Dezelfde run voegt het installatieprogramma, de zip, hun SHA-256-controlesommen, de handtekening van
   die lijst en de installatiescripts toe aan een concept-GitHub-release voor de tag. De enige stap die een persoon doet, is dat concept lezen en publiceren;
   geen enkel bestand wordt met de hand opnieuw gedownload en geüpload.

## Teamrollen

| Rol | Wie |
|---|---|
| Committers en reviewers | [Eigenaars van de organisatie TTHostKit](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |
| Goedkeurders | [Eigenaars van de organisatie TTHostKit](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |

Het project heeft één beheerder, KIT ([@kit.surii](https://www.tiktok.com/@kit.surii)), die
de code schrijft, elke bijdrage van anderen beoordeelt voordat die wordt samengevoegd en elk
ondertekeningsverzoek goedkeurt. Iedereen met toegang gebruikt meervoudige verificatie bij het inloggen op GitHub en op SignPath.

## Privacybeleid

TT HostKit heeft geen account en geen eigen server, en stuurt geen telemetrie, analyses of crashrapporten
naar wie dan ook. Wat de app opslaat, blijft op de pc van de gebruiker.

Om haar werk te doen maakt de app verbinding met het volgende, en met niets anders:

- **TikTok**, om de accounts te controleren die de gebruiker heeft toegevoegd, lives af te spelen en op te nemen en de livechat te lezen.
- **Een ondertekeningsservice (Euler Stream)** die de open-sourcebibliotheek TikTokLive gebruikt om de
  verbinding met de livechat te openen. Die ontvangt de gebruikersnaam van de live waarmee verbinding wordt gemaakt.
- **GitHub**, standaard eens per dag, om te zien of er een nieuwere versie is; dit kan
  worden uitgezet in Settings → Updates. Ook de Python-pakketindex (PyPI): wanneer de app zichzelf bijwerkt, en
  standaard eens per dag om de downloadhulpmiddelen actueel te houden, wat op dezelfde plek kan worden uitgezet.
- **ntfy.sh**, alleen als de gebruiker meldingen op de telefoon aanzet. Dit staat standaard uit.
- **Discord of Telegram**, alleen als de gebruiker meldingen voor een team instelt met een eigen webhook of
  bot. Dit staat standaard uit, en alleen de tekst van de gekozen meldingen wordt verstuurd.

De telefoon-app, ook standaard uit, wordt door de eigen pc van de gebruiker aangeboden aan apparaten op het eigen
netwerk van de gebruiker en stuurt niets naar internet.

De volledige verklaring staat op de [privacypagina](https://tthostkit.github.io/privacy.html), en het
installatieprogramma verwijst ernaar voordat er iets wordt geïnstalleerd.

## Installeren en verwijderen

Het installatieprogramma zegt wat het gaat toevoegen (snelkoppelingen, en starten met Windows, elk met een eigen
selectievakje) voordat het iets doet, heeft geen beheerdersrechten nodig en registreert een verwijderprogramma
onder Windows Settings → Apps. Bij het verwijderen blijven de opnames, gegevens en instellingen van de gebruiker bewaard.

## Een probleem melden

Als u denkt dat een voor dit project ondertekend bestand de regels van SignPath overtreedt, schrijf dan naar
support@signpath.io. Voor al het andere kunt u [een issue openen](https://github.com/tthostkit/tthostkit/issues).
