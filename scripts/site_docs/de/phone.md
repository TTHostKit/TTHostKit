# TT HostKit auf deinem Handy

Es gibt zwei getrennte Dinge, und du kannst eines oder beide nutzen. [Teil 3](#part-3-privacy-when-a-team-uses-it) ist für den Fall, dass andere bei deinen Lives helfen: wer was sehen kann und was für ein Team gute Praxis ist.

| | Handy-Alarme | Handy-App |
|---|---|---|
| Was es ist | Eine Nachricht auf deinem Handy, sobald etwas passiert | Ein Begleiter zur App auf deinem PC: TT HostKit selbst, im Handyformat, in jedem Browser |
| Wofür | "Nova is LIVE", neue Beiträge, eine fertige Aufnahme | Nachschlagen, ein Live mit seinem Chat wiedergeben, Gifter, Analytics, eine Aufnahme starten |
| Funktioniert wo | Überall, wo dein Handy Internet hat | Zu Hause, im selben WLAN wie dein PC |
| Braucht auf dem Handy | Die kostenlose App **ntfy** | Nichts zu installieren: nur einen Browser. Ein Tablet oder ein anderer Computer geht auch |
| Braucht auf dem PC | TT HostKit läuft | TT HostKit läuft |
| Einrichten unter | Settings → **Notifications** | Settings → **Phone app** |

Der PC erledigt in beiden Fällen die ganze Arbeit. Ist der PC aus oder im Ruhezustand oder ist TT HostKit geschlossen, wird nichts geprüft und beides hat nichts anzuzeigen.

---

## Teil 1. Handy-Alarme

Alarme werden über **ntfy** gesendet, einen kostenlosen Benachrichtigungsdienst. Dein PC schickt jeden Alarm an einen privaten Kanal, und die ntfy-App auf deinem Handy zeigt ihn an.

### Einrichten

1. Installiere auf deinem Handy **ntfy** aus dem Play Store (Android) oder dem App Store (iPhone).
2. Öffne auf deinem PC TT HostKit → **Settings** → **Notifications**. Oben wird ein Code angezeigt.
3. Tippe in der ntfy-App auf **+** und scanne den Code. Öffnet die Kamera deines Handys stattdessen eine Webseite, tippe auf dieser Seite auf **Subscribe**.
4. Schalte zurück am PC **ntfy push to phone** ein.
5. Drücke **Send test to phone**. Dein Handy sollte innerhalb weniger Sekunden brummen.

### Ohne Handy ansehen

Settings → Notifications → **See it on a phone** zeigt den Sperrbildschirm eines Handys mit Beispielen der Alarme, die deine Schalter senden würden, in den Worten der App. Es wird nichts gesendet. Das genaue Aussehen hängt vom Handy ab; **Send test to phone** prüft ein echtes.

### Wähle, was auf dein Handy kommt

- **Welche Ereignisse.** Settings → Notifications hat für jede Art von Ereignis eine Zeile mit einem Schalter für den PC und einem für das Handy.
- **Welche Accounts.** Öffne einen Account → seine eigenen Einstellungen → **Alerts on**, um einen Account stummzuschalten, ohne die anderen anzufassen.
- **Wann.** **Quiet hours** hält Alarme über Nacht zurück; **Do not disturb** hält alles zurück, bis du es ausschaltest.
- **Wie laut.** Jedes Ereignis hat eine Priorität von 1 bis 5. Die ntfy-App kann hohe Prioritäten anders behandeln, zum Beispiel sie durch das eigene Nicht-stören deines Handys lassen.

### Privat halten

Der Kanalname ist lang und zufällig und funktioniert wie ein Passwort: **Jeder, der ihn kennt, kann deine Alarme lesen**. Poste keinen Screenshot des Codes. Wenn er vielleicht durchgesickert ist, drücke **New topic** in Settings → Notifications und scanne den neuen Code.

Alarme laufen über den Dienst ntfy.sh im Internet. Sie enthalten, was du im Alarm siehst: den Namen des Accounts und was passiert ist. Wenn du keinen öffentlichen Dienst nutzen möchtest, kann ntfy auf deinem eigenen Server laufen; trage seine Adresse bei **ntfy server** ein.

### Handy-Alarme: wenn etwas nicht stimmt

| Was du siehst | Warum | Was zu tun ist |
|---|---|---|
| Der Test kommt nie an | Das Handy hat diesen Kanal nicht abonniert | Scanne den Code in der ntfy-App erneut und prüfe, ob der Kanal in der Liste der App zum Link auf dem PC passt. |
| Der Test kommt an, echte Alarme nicht | Der Handy-Schalter dieses Ereignisses ist aus oder die Alarme des Accounts sind aus | Settings → Notifications: Schalte die Handy-Spalte für die gewünschten Ereignisse ein. Prüfe **Alerts on** des Accounts. |
| Zu bestimmten Zeiten kommt nichts an | Quiet hours oder Do not disturb in TT HostKit | Settings → Notifications → **Quiet**. **Quiet** unten in der Seitenleiste zeigt, ob Do not disturb an ist. |
| Alarme kommen auf Android spät an | Das Handy spart Akku, indem es ntfy schlafen legt | Android Settings → Apps → ntfy → Battery → **Unrestricted**. In ntfy können die Einstellungen des Kanals auch "instant delivery" nutzen. |
| Alarme kommen ohne Ton an | Die Benachrichtigungseinstellungen des Handys für ntfy | Handy Settings → Notifications → ntfy: Ton erlauben. Prüfe in ntfy, dass der Kanal nicht stummgeschaltet ist. |
| Gar nichts, und der PC zeigt in Logs "ntfy failed" | Der PC erreicht den ntfy-Server nicht | Prüfe das Internet des PCs. Wenn du ein VPN oder einen Proxy nutzt, prüfe, ob er ntfy.sh zulässt. |
| Alarme hörten nach "New topic" auf | Das Handy hört noch auf den alten Kanal | Scanne den neuen Code. Entferne den alten Kanal in der ntfy-App. |

---

## Teil 2. Die Handy-App

Schalte sie ein, und dein Handy kann TT HostKit in seinem Browser öffnen: kein App Store, nichts zu installieren und nichts wird ins Internet gesendet. Dein Handy spricht nur mit deinem eigenen PC.

Sie ist ein **Begleiter** der App auf deinem PC, keine eigene App mit eigenen Daten. Der PC beobachtet, nimmt auf und speichert weiter; der Begleiter ist ein Fenster darauf. Weil es eine Webseite ist, die dein PC bereitstellt, kann **jeder moderne Browser in deinem Heimnetz sie öffnen**: ein Handy, ein Tablet, ein Laptop oder ein anderer PC.

### Was du damit tun kannst

<table>
<tr>
<td><img src="images/phone_home.png" alt="The phone app's home: who is live now, quick buttons and recent activity"></td>
<td><img src="images/phone_replay.png" alt="A saved live on the phone: the recording with its chat in step"></td>
<td><img src="images/phone_insights.png" alt="Analytics on the phone: how gifting has gone over the period"></td>
<td><img src="images/phone_supporters.png" alt="Top supporters on the phone"></td>
</tr>
</table>

| Tab | Was dort ist |
|---|---|
| **Home** | Wer jetzt live ist, mit laufender Uhr. Die Buttons Check all, Pause und Quiet. Dann dieselben Bereiche wie im Dashboard auf dem PC, in der Reihenfolge, die du dort mit **Customise** gewählt hast: aufgenommen und verpasst, letztes Live im Vergleich zum Üblichen, diese Woche, Unterstützer, denen du danken solltest, freier Speicher, Follower-Trend, letzte Aktivität. |
| **Accounts** | Jeder Account, den du beobachtest. Öffne einen für seinen Follower-Trend, Lives, neueste Beiträge und seine drei Schalter: beobachten, Alarme, jedes Live aufnehmen. Füge mit **+** einen Account hinzu. |
| **Replays** | Jedes gespeicherte Live. Öffne eines, um **die Aufnahme abzuspielen, während Chat, Geschenke und Battles im Gleichlauf einlaufen**. Tippe auf eine beliebige Chatzeile, ein Highlight oder einen Gast, um das Video dorthin springen zu lassen. |
| **Insights** | Die Analytics vom PC: Übersicht, Ziele, Schenken, Unterstützer, wen du zurückholen kannst, Zeitpunkt der Geschenke, Battles, was wirkt, beste Länge, wie jeder Beitrag lief, Beitragswachstum, die beste Zeit zum Posten, die Dankesliste, Einnahmen nach Monat, aus TikTok Studio importierte Zahlen und mehr, für jeden Zeitraum. |
| **More** | Alle Aktivität mit Suche, Suche über Accounts und Personen hinweg, belegter Speicher, dunkel oder hell, die Sprache und "Forget this phone". |

**Sprache.** Die Handy-App hat die Sprache der App auf dem PC und ändert sich mit ihr: Wähle sie auf dem PC unter Settings → General → **Language**. Damit ein Handy eine andere Sprache hat, öffne auf diesem Handy **More → Language** und wähle eine; **Same as the PC** geht zurück. Nur dieses Handy ändert sich, und die Wahl bleibt darauf gespeichert. Zahlen und Berichte, die auf dem PC berechnet werden, bleiben in der Sprache des PCs. English steht am Anfang der Liste und wird immer "English" geschrieben. Arabisch und Urdu werden von rechts nach links gesetzt. Die Übersetzungen wurden maschinell erstellt und noch nicht von Muttersprachlern gelesen; Chat, Namen und Geschenknamen werden so gezeigt, wie TikTok sie sendet.

Wenn ein Account live ist, öffnet ein Tippen darauf in Home seinen **Live-Raum**: Zuschauer, Diamanten, Likes und Geschenke, wie sie sich ändern, die bisherigen Top-Gifter, der Chat, wie er eintrifft, und Buttons für **Record** und **Mark moment**.

### Was du brauchst

- TT HostKit 2.1 oder neuer, geöffnet auf deinem PC. Ein Link für jeden Helfer, reiner Ansichtszugriff und geteilte Notizen brauchen 2.2.
- Das Handy und der PC im **selben WLAN oder Heimnetz**.
- Ein beliebiger moderner Browser: Chrome auf Android, Safari auf iPhone oder iPad, oder Edge, Chrome oder Safari auf einem anderen Computer.

### Handy koppeln

1. Am PC: **Settings** → **Phone app** → schalte **Phone app** ein.
2. Wenn Windows ein blaues Feld **Windows Defender Firewall** zeigt, hake **Private networks** an und drücke **Allow access**. Dadurch erreicht dein Handy den PC; lass "Public networks" nicht angehakt.
3. Oben auf dieser Seite erscheint ein Code. Richte die **Kamera** deines Handys darauf und tippe auf den Link, der auftaucht.
4. TT HostKit öffnet sich im Browser des Handys. Dieses Handy ist nun gekoppelt und bleibt es.

Jedes Handy wird einmal gekoppelt. Um ein weiteres Handy oder ein Tablet zu koppeln, scanne darauf denselben Code.

### Auf einem Tablet oder anderen Computer öffnen

Ein Tablet wird wie ein Handy gekoppelt: Scanne den Code mit seiner Kamera. Ein Computer hat keine Kamera zum Draufhalten, nimm also den Link.

1. Am PC, auf dem TT HostKit läuft: Settings → Phone app → **Copy link**.
2. Schicke dir den Link selbst, zum Beispiel in einer E-Mail oder einer Notiz, die nur du lesen kannst.
3. Öffne den Link auf dem anderen Computer in dessen Browser. Er ist nun gekoppelt, genau wie ein Handy.

Der andere Computer muss im selben Netz sein. Der Link enthält den Kopplungsschlüssel, schicke ihn also nur an deine eigenen Geräte. Auf einem breiten Bildschirm bleibt der Begleiter eine ordentliche Spalte in der Mitte des Fensters.

### Zuerst am PC ausprobieren

Settings → Phone app → **Try it on this PC** öffnet die Handy-App in einem Fenster im Handyformat auf dem Computer, mit deinen eigenen Daten. Es ist kein Handy nötig, so siehst du schnell, was sie kann, und kannst einen Fehler der App von einem Fehler im Netz unterscheiden: Funktioniert es hier, aber nicht auf dem Handy, liegt es am WLAN, an der Firewall oder an einem VPN (siehe die Tabelle unten).

Das Fenster nutzt Edge oder Chrome, wenn eines installiert ist, sonst deinen üblichen Browser.

### Auf den Startbildschirm legen

Dann öffnet sie sich vom Symbol aus im Vollbild, wie jede andere App.

- **Android (Chrome):** tippe oben rechts auf **⋮** → **Add to Home screen**.
- **iPhone (Safari):** tippe auf den Button **Share** → **Add to Home Screen**.

### Nur ansehen oder ansehen und steuern

Settings → Phone app → **Let the phone make changes** (unter **Advanced** auf dieser Seite).

- **An:** Das Handy kann das Prüfen pausieren und fortsetzen, jetzt prüfen, Alarme stumm schalten, eine Aufnahme starten und stoppen, einen Moment markieren, einen Account hinzufügen und die drei Schalter eines Accounts umlegen.
- **Aus:** Das Handy kann nur ansehen.

In beiden Fällen **kann das Handy nichts löschen**, kann die anderen Einstellungen der App nicht ändern und kann deine Dateien nicht sehen: Es bekommt nur Bilder und Videos, die TT HostKit selbst gespeichert hat.

### Eine Aufnahme an ein Handy senden

Drücke auf der Seite **Recordings** des PCs die drei Punkte bei einer Aufnahme → **Send to phone…** und scanne den Code mit einem gekoppelten Handy im selben WLAN. Die Aufnahme wird dort abgespielt, und der Browser des Handys kann sie speichern. Der Code enthält keinen Schlüssel: Ein Handy, das nicht gekoppelt ist, wird zuerst zum Koppeln aufgefordert. Nur Aufnahmen und Clips können so gesendet werden.

### Mit Helfern teilen: ein Link für jede Person

Der Code oben in Settings → Phone app gehört **dir**. Wenn andere bei den Lives helfen, gib ihnen nicht deinen Code: Gib jedem einen eigenen Link mit seinem Namen. Dann siehst du, wer verbunden ist, kannst manche nur ansehen lassen und eine Person stoppen, ohne jemand anderen zu stören.

![Settings, Phone app: people who can connect, each with their own access](images/dark_phone_people.png)

![The phone app for a view-only helper](images/phone_view_only.png)

**Eine Person hinzufügen**

1. Am PC: Settings → Phone app → **People who can connect**.
2. Gib den Namen ein, wähle **Full access** oder **View only** und drücke **Add a person**.
3. Ein Code und ein Link erscheinen, **einmalig**. Die Person scannt den Code mit ihrem Handy, oder du schickst ihr den Link. Sie muss im selben WLAN wie der PC sein.

Die App behält von jedem Schlüssel nur eine verschlüsselte Form, der Link kann also nicht ein zweites Mal angezeigt werden. Geht er verloren, drücke neben dem Namen der Person **New link**; der alte Link funktioniert sofort nicht mehr.

**Was jede Art von Person tun kann**

| | Du (dein eigener Code) | Full access | View only |
|---|---|---|---|
| Sehen, wer live ist, Replays, Chat, Gifter, Unterstützer, Analytics, Aktivität | Ja | Ja | Ja |
| Die Übergabenotiz zu einem Account lesen | Ja | Ja | Ja |
| Die Notizen zu Zuschauern lesen | Nur wenn du das einschaltest | Nur wenn du das einschaltest | Nur wenn du das einschaltest |
| Pausieren, jetzt prüfen, Alarme stumm schalten, aufnehmen, einen Moment markieren, einen Account hinzufügen, die Schalter eines Accounts umlegen | Ja | Ja | **Nein** |
| Übergabenotizen schreiben, und Notizen zu Zuschauern, sobald diese geteilt sind | Ja | Ja | Nein, außer du erlaubst es |
| Etwas löschen, andere Einstellungen ändern, deine Dateien sehen, Personen hinzufügen oder entfernen | Nein. Das geschieht am PC | Nein | Nein |

Eine Person mit reinem Ansichtszugriff sieht oben auf jedem Bildschirm **View only**, und die Buttons, die etwas ändern, fehlen. Die Regel wird vom PC durchgesetzt, nicht von der Seite: Eine Änderung von einem Handy mit reinem Ansichtszugriff wird abgelehnt, egal was dieses Handy zeigt. Schaltest du **Let the phone make changes** aus, stoppt das jede Änderung von jedem Handy, auch von deinem, und das gilt auch fürs Schreiben von Notizen. Dein eigenes Handy sagt dann unter **More**, dass Änderungen von einem Handy am PC ausgeschaltet sind.

Der Bildschirm jeder Person zeigt, wer sie ist: **More** → **Signed in as Maya · view only**.

**Eine Person ändern oder entfernen**

- **Zugriff ändern:** Wähle neben dem Namen Full access oder View only. Es gilt schon für ihr nächstes Tippen.
- **Neuen Link geben:** **New link**. Der Link, den sie hatten, funktioniert sofort nicht mehr.
- **Entfernen:** der Papierkorb neben dem Namen, dann **Remove**. Ihr Link funktioniert nicht mehr, und ein Handy, das sie offen haben, wird innerhalb von Sekunden getrennt. Notizen, die sie geschrieben haben, bleiben mit ihrem Namen erhalten. Niemand sonst ist betroffen.

**New key** (neben deinem eigenen Code) ändert nur deinen eigenen Code. Es entfernt nicht die Personen der Liste: Entferne sie dort.

Die Liste zeigt, wann sich jede Person zuletzt verbunden hat. Zeige auf diese Zeile, um die Adresse in deinem Netz zu sehen, von der es kam.

### Notizen, die dein Team teilt

Es gibt zwei Arten von Notizen, und sie werden unterschiedlich geteilt.

- **Übergabenotizen** sind fürs Team. Alle Gekoppelten können sie immer lesen.
- **Notizen zu Zuschauern** bleiben auf dem PC. Kein Handy kann sie lesen oder schreiben, bis du **Show notes about viewers in the phone app** einschaltest. Es ist standardmäßig aus, damit Notizen, die du nur für dich geschrieben hast, nicht versehentlich Helfern gezeigt werden.

**Eine Notiz zu einem Zuschauer.** Hast du das eingeschaltet, öffne in der Handy-App einen Unterstützer (ein Account → **Supporters** → eine Person), um die Notiz zu ihm zu lesen und, wenn du darfst, zu schreiben: ein Geburtstag, was er mag, was versprochen wurde. Es ist dieselbe Notiz, die die App auf dem PC zeigt, wenn du diesen Unterstützer öffnest, und der PC sagt dir, welche es ist: "Private note (only on this PC)" oder eine Notiz, die Gekoppelte lesen können. Darunter steht, wer sie zuletzt geändert hat und wann, zum Beispiel "Last edited by Maya, 2 h ago", und **History** listet jede frühere Version auf. Ein kleiner Stift neben einem Namen in der Supporters-Liste bedeutet, dass diese Person eine Notiz hat.

Ändern zwei Personen im selben Moment dieselbe Notiz, gilt das spätere Speichern. Der frühere Text ist **nicht verloren**: Er steht in History, und die Person, die als Zweite gespeichert hat, erfährt, dass sich die Notiz geändert hat, während sie schrieb. Am PC fragt die App zuerst: Hat jemand eine Notiz zu einem Zuschauer geändert, während du sie offen hattest, zeigt sie seine Notiz und deine, und nichts wird gespeichert, bis du **Keep theirs**, **Keep mine** oder **Go back** wählst, um weiterzubearbeiten.

**Eine Übergabenotiz zu einem Account.** Eine kurze Notiz "für den, der als Nächster dran ist", oben auf dem Bildschirm dieses Accounts: was geplant ist, worauf zu achten ist. Alle Gekoppelten können sie lesen, was auch immer der Schalter für Zuschauernotizen sagt. Am PC steht sie oben in der Overview des Accounts. Sie hat dieselbe Zeile "last edited by" und History.

Notizen sind reiner Text, bis zu 2.000 Zeichen für einen Zuschauer und 500 für eine Übergabenotiz.

Zwei Schalter in Settings → Phone app → **Notes** (unter **Advanced** auf dieser Seite):

- **Show notes about viewers in the phone app.** Standardmäßig aus: Die Notizen zu Zuschauern bleiben auf dem PC, und kein gekoppeltes Handy kann sie lesen oder schreiben. Schalte ihn ein, und alle Gekoppelten können sie auf der Seite eines Unterstützers lesen. Lies zuerst deine Notizen: Alles, was nur für dich geschrieben wurde, sehen dann deine Helfer.
- **View-only people may write notes.** Standardmäßig aus. Schalte ihn ein, damit Personen mit reinem Ansichtszugriff Übergabenotizen und, wenn diese geteilt sind, Notizen zu Zuschauern schreiben dürfen. Alles andere können sie weiterhin nicht ändern.

### Wer was sehen kann

Klar gesagt, damit es keine Überraschungen gibt:

- **Jeder, den du gekoppelt hast**, mit deinem Code oder einem eigenen Link, sieht, was die App über die Accounts, die du beobachtest, gespeichert hat: Lives, Chat, Geschenke, Unterstützer, Aufnahmen, Beiträge, Analytics, Aktivität, wie viel Speicherplatz belegt ist, und die Übergabenotizen. View only begrenzt, was eine Person **ändern** kann, nicht, was sie **sehen** kann.
- **Notizen zu Zuschauern** sieht auf einem Handy niemand, bis du "Show notes about viewers in the phone app" einschaltest. Ist es an, sehen sie alle Gekoppelten.
- **Der Name einer Person** wird neben den Notizen, die sie schreibt, allen Gekoppelten gezeigt.
- **Du** siehst am PC den Namen jeder Person, ihren Zugriff, wann sie sich zuletzt verbunden hat und die Adresse in deinem Netz, von der sie sich verbunden hat. Nichts anderes über ihr Handy wird aufgezeichnet.
- **Niemand außerhalb deines Netzes** sieht etwas. Die Handy-App antwortet nur Geräten im selben Netz wie der PC, und nichts darin wird ins Internet gesendet. Ein Helfer in einem anderen Haus kann sie nicht nutzen; für ihn nimm Handy-Alarme oder die Team-Alarme in Settings → Notifications.
- **Eine Person auf Wunsch zu löschen** (ihre Daten, vom PC aus) entfernt auch die Notiz zu ihr und jede frühere Version davon.

### Wie sie sicher bleibt

- Sie ist **aus**, bis du sie einschaltest.
- Sie antwortet nur Geräten im eigenen Netz dieses PCs. Ein Anrufer aus dem Internet oder von der anderen Seite eines VPN wird abgewiesen, welchen Schlüssel er auch hat.
- Nichts öffnet sich ohne den **Kopplungsschlüssel**, der im Code steckt, den du scannst. Behandle ein Foto dieses Codes wie ein Passwort.
- Der Schlüssel ist viel zu lang zum Erraten. Nach zehn falschen Schlüsseln von einer Adresse in deinem Netz innerhalb von zehn Minuten wird diese Adresse aufgefordert, zehn Minuten zu warten; der richtige Schlüssel funktioniert sofort, sodass dich niemand aussperren kann.
- Um ein Handy zu entkoppeln: Tippe auf diesem Handy auf **More** → **Forget this phone**.
- Um jedes Handy zu entkoppeln, das **deinen eigenen Code** nutzte: Am PC Settings → Phone app → **New key**. Ein Handy, das in diesem Moment verbunden ist, wird innerhalb von Sekunden getrennt. Scanne dann den neuen Code auf den Handys, die du weiter behalten willst.
- Um eine hinzugefügte Person zu stoppen: Settings → Phone app → **People who can connect** → der Papierkorb neben ihrem Namen. Sie wird innerhalb von Sekunden getrennt. Der Schlüssel jeder Person gehört ihr allein, und nur eine verschlüsselte Form davon wird auf dem PC gespeichert.
- Um alle auf einmal zu stoppen: Schalte **Phone app** aus.

Eines solltest du wissen: Im Heimnetz ist die Verbindung nicht verschlüsselt, genau wie bei einem Drucker oder einem Smart-TV. Nutze sie in einem Netz, dem du vertraust. Schalte sie nicht ein, während der PC in einem öffentlichen WLAN wie in einem Café oder Hotel ist.

### Die Handy-App: wenn etwas nicht stimmt

| Was du siehst | Warum | Was zu tun ist |
|---|---|---|
| Die Seite lädt nie ("site can't be reached") | Handy und PC sind nicht im selben Netz | Bringe das Handy ins selbe WLAN wie den PC. Mobile Daten gehen nicht. Ein **Gast**-WLAN erreicht andere Geräte meist nicht: Nimm das Hauptnetz. |
| Sie lädt nie, und beide sind im selben WLAN | Die Windows-Firewall blockiert es | Am PC: Start → tippe **Allow an app through Windows Firewall** → Change settings → suche **Python** (TT HostKit läuft darauf) → hake **Private** an → OK. Versuche es dann erneut. |
| Sie lädt nie, und die Firewall ist erlaubt | Ein VPN auf dem PC schneidet es vom Heimnetz ab | Schalte in der VPN-App "allow local network access" ein (es kann LAN access oder split tunnelling heißen). Ohne das verbirgt ein VPN den PC vor deinem Handy. |
| Es ging, und lädt jetzt nicht | Der PC ging in den Ruhezustand, TT HostKit wurde geschlossen oder der Router hat dem PC eine neue Adresse gegeben | Wecke den PC und öffne TT HostKit. Klappt es immer noch nicht, scanne den Code erneut: Die Adresse darin ist immer die aktuelle. |
| Die Seite "Pair this phone" erscheint | Dieses Handy hat keinen Schlüssel, oder der Schlüssel wurde mit **New key** geändert | Scanne den Code in Settings → Phone app erneut. |
| "That code is no longer valid" | Der Code wurde von einem alten Foto oder einem alten Link gescannt | Scanne den Code so, wie er jetzt auf dem Bildschirm des PCs steht. |
| "Too many wrong tries" | Von diesem Handy kamen zehn falsche Schlüssel, meist von einem alten Link | Scanne den Code so, wie er jetzt auf dem Bildschirm des PCs steht. Der richtige Schlüssel funktioniert sofort. |
| Settings sagt "could not start on this port" | Ein anderes Programm nutzt diese Portnummer | Settings → Phone app → **Port**: Versuche 8788 oder 8790. Der Code aktualisiert sich selbst; scanne ihn erneut. |
| Es wird kein Code angezeigt | Die Handy-App ist ausgeschaltet | Schalte **Phone app** auf dieser Seite ein. |
| Ein Replay zeigt Chat, aber "No recording for this live" | Dieses Live wurde nicht aufgenommen | Schalte **Record every live** für den Account ein. Chat, Geschenke und Zahlen werden für jedes Live gespeichert, dem die App beitritt (Settings → Live → **Auto-connect to live chat**). |
| "The recording cannot play in a phone browser" | Sie wurde als MKV gespeichert, das Handys nicht abspielen | Settings → Live → **Recording format** → MP4. Aufnahmen, die ab dann entstehen, lassen sich auf dem Handy abspielen. |
| Das Video ist schwarz oder startet nicht, auf einem älteren Handy | Die Aufnahme nutzt ein neueres Videoformat, das das Handy nicht dekodieren kann | Settings → Live → Smaller recordings → **Encode with** → **H.264: plays everywhere**, für Aufnahmen, die ab dann entstehen. Spiele diese am PC ab. |
| Buttons wie Record fehlen | Die Steuerung ist ausgeschaltet | Settings → Phone app → Advanced → **Let the phone make changes**. |
| Oben steht "View only", und Buttons fehlen | Dieses Handy wurde mit einem View-only-Link gekoppelt | Der Besitzer ändert es am PC: Settings → Phone app → People who can connect → **Full access** neben deinem Namen. |
| Ein Helfer sieht plötzlich "Pair this phone" | Er wurde entfernt oder hat einen neuen Link bekommen | Schicke ihm den neuen Link oder füge ihn unter People who can connect erneut hinzu. |
| Auf der Seite eines Unterstützers gibt es keine Notiz | Notizen zu Zuschauern bleiben auf dem PC, bis du sie teilst | Settings → Phone app → Advanced → Notes → **Show notes about viewers in the phone app**. Alle Gekoppelten können sie dann lesen. |
| "Too many wrong tries" nur auf dem Handy eines Helfers | Dieses Handy hat immer wieder einen alten Link geöffnet | Gib ihm einen **New link**. Andere Personen sind nicht betroffen: Die Zählung gilt für jede Adresse in deinem Netz einzeln. |
| Der Live-Raum sagt "not connected to this live's chat" | Die App ist diesem Raum nicht beigetreten | Settings → Live → **Auto-connect to live chat**, oder öffne das Live im Viewer am PC. |
| Die Handy-App ist in einer Sprache, die ich nicht lesen kann | Die Sprache des PCs wurde geändert, oder auf diesem Handy wurde eine Sprache gewählt | Auf dem Handy: **More** (der letzte Tab) → öffne die Dropdown-Liste auf diesem Bildschirm → **English**. Es steht oben in der Liste und wird immer "English" geschrieben. Um den PC und jedes Handy, das ihm folgt, zu ändern, siehe [Fehlerbehebung](troubleshooting.md#language). |
| Zahlen wirken alt | Die Seite war im Hintergrund | Öffne sie erneut; sie aktualisiert sich selbst. Ziehe nach unten oder öffne den Tab neu, wenn nicht. |
| Es funktioniert nicht außer Haus | Das ist so gewollt | Die Handy-App ist für dein Heimnetz. Außer Haus nutze Handy-Alarme (Teil 1). |

Noch nicht gelöst? Siehe [Fehlerbehebung](troubleshooting.md) oder [melde ein Problem](https://github.com/tthostkit/tthostkit/issues/new/choose) mit dem, was du versucht hast.

---

## Teil 3. Datenschutz, wenn ein Team sie nutzt

TT HostKit speichert, was andere in öffentlichen Lives getan haben: ihre Namen, ihre Kommentare, ihre Geschenke und Aufnahmen, in denen sie vorkommen. Allein bleibt das auf deinem PC. Mit einem Team erreicht einiges davon andere Menschen. Dieser Teil sagt genau, was, und wie du es in Ordnung hältst.

### Jeder Weg, auf dem etwas eine andere Person erreicht

| Was du einschaltest oder tust | Was den PC verlässt | Wer es dann sehen kann | Wie du es stoppst |
|---|---|---|---|
| Die Handy-App, mit deinem eigenen Code | Nichts geht ins Internet. Geräte in deinem Netz, die deinen Schlüssel haben, können lesen, was die App gespeichert hat | Du, auf deinen eigenen Geräten | **New key** (es ändert nur deinen eigenen Code; Helfer behalten ihre Links), oder schalte die Handy-App aus |
| Ein Link für einen Helfer (Full access oder View only) | Dasselbe, für das Gerät dieser Person | Diese Person: Lives, Chat, Geschenke, Unterstützer, Aufnahmen, Beiträge, Analytics, Aktivität, Übergabenotizen | Der Papierkorb neben ihrem Namen |
| **Show notes about viewers in the phone app** (standardmäßig aus) | Deine Notizen zu Zuschauern, an gekoppelte Geräte | Alle Gekoppelten, mit dem Namen dessen, der jede Notiz geschrieben hat | Schalte es wieder aus |
| Handy-Alarme (ntfy) | Der Text jedes Alarms, über den Dienst ntfy | Jeder, der deinen Kanalnamen kennt | **New topic** |
| **Alerts for a team** (Discord oder Telegram) | Der Text jedes Alarms, den du angekreuzt hast, und sein Link, falls er einen hat. Keine Bilder, keine Dateien | Alle in diesem Kanal oder Chat sowie Discord oder Telegram selbst | Schalte den Kanal aus; lösche den Webhook oder widerrufe das Bot-Token |
| Ein **Report** zu einem Live, eine Dankesliste, eine exportierte Liste | Eine Datei oder ein Text, die du selbst sendest | Wer sie von dir bekommt, und wem diese Person sie weitergibt | Lässt sich nach dem Senden nicht zurücknehmen |
| **Send to phone…** | Eine Aufnahme, an ein gekoppeltes Handy in deinem Netz | Die Person, die dieses Handy hält und die Datei speichern kann | Lässt sich nach dem Speichern nicht zurücknehmen |
| **Move to another PC** | Eine Zip-Datei mit der Datenbank und dem, was du angekreuzt hast | Wer die Datei hat. Sie hat kein Passwort | Lösche die Datei nach dem Umzug |

Nichts in dieser Tabelle ist an, bis du es einschaltest oder tust. Die App hat keinen eigenen Server und keine Telemetrie.

### Was View only bedeutet und was nicht

**View only** hindert eine Person daran, etwas zu ändern: Sie kann nicht pausieren, aufnehmen, einen Moment markieren, einen Account hinzufügen oder, außer du erlaubst es, Notizen schreiben. Es verbirgt nichts. Ein Helfer mit reinem Ansichtszugriff liest denselben Chat, dieselben Geschenke, Unterstützer und Analytics wie du, Geldbeträge eingeschlossen. Soll jemand das nicht sehen, koppele ihn nicht; schicke ihm einen Bericht oder nutze Team-Alarme.

### Was du als Besitzer über Helfer sehen kannst

Den Namen jeder Person, ihren Zugriff, wann sie sich zuletzt verbunden hat und die Adresse in deinem Netz, von der sie sich verbunden hat. Nichts anderes über ihr Handy wird aufgezeichnet. Ihr Name wird neben den Notizen, die sie schreibt, allen Gekoppelten gezeigt und bleibt an diesen Notizen, auch nachdem du sie entfernt hast.

### Was wo gespeichert wird

- **Kopplungsschlüssel.** Die App behält von jedem Schlüssel eines Helfers nur eine verschlüsselte Form, ein Link kann also nicht zweimal angezeigt werden. Dein eigener Kopplungsschlüssel und die Schlüssel für Discord und Telegram liegen unverändert in der Einstellungsdatei auf dem PC: Jeder, der dein Windows-Konto öffnen kann, kann sie lesen.
- **In deinem Netz** ist die Verbindung der Handy-App nicht verschlüsselt. Nutze sie in einem Netz, dem du vertraust.
- **Eine Datei für einen anderen PC** enthält weder die Liste der Helfer noch einen Kopplungsschlüssel. Beim Importieren einer Datei bleiben die Kopplungen dieses PCs, wie sie waren; auf einem neuen PC schaltest du also die Handy-App ein und fügst deine Helfer erneut hinzu.

### Wenn ein Zuschauer bittet, entfernt zu werden

Klicke am PC mit der rechten Maustaste auf die Person → **Erase this person's data…**. Das löscht, was die App über sie gespeichert hat, einschließlich deiner Notiz zu ihr und jeder früheren Version davon, und kann verhindern, dass sie erneut gespeichert wird. Es erreicht nicht, was den PC schon verlassen hat: einen Bericht, der jemandem gesendet wurde, eine Discord- oder Telegram-Nachricht, eine Aufnahme, die auf dem Handy eines Helfers gespeichert ist, eine Datei für einen anderen PC. Bitte die Leute, die diese haben, sie zu löschen. Aufnahmen, Clips und Screenshots, die die Person zeigen, werden ebenfalls nicht verändert; lösche die Dateien, wenn sie weg sollen. Einzelheiten stehen in den [FAQ](faq.md#a-viewer-asked-me-to-remove-their-data-how-do-i-do-that).

### Gute Praxis für ein Team

1. **Ein Link pro Person.** Gib nie deinen eigenen Code oder den Link eines Helfers an eine zweite Person weiter. Dann stört das Entfernen einer Person niemand anderen, und jede Notiz trägt den richtigen Namen.
2. **Beginne mit View only.** Gib Full access nur den Personen, die wirklich pausieren, aufnehmen oder Accounts hinzufügen müssen.
3. **Lies deine Notizen, bevor du sie teilst.** Schalte Notizen zu Zuschauern erst ein, wenn alles darin für das ganze Team zum Lesen geeignet ist. Schreibe Notizen so, als könnte der Zuschauer eines Tages darum bitten, sie zu sehen.
4. **Entferne Personen, wenn sie das Team verlassen,** am selben Tag. Sieh dir "last connected" ab und zu an; entferne jeden, den du nicht erkennst, und drücke für deinen eigenen Code **New key**.
5. **Halte Team-Alarme in einem privaten Kanal.** Nutze einen Discord-Kanal oder Telegram-Chat, in dem nur das Team ist, und kreuze nur die Alarme an, die das Team braucht. Alarme können den Namen oder die Worte eines Zuschauers enthalten.
6. **Behandle Links, Codes und Schlüssel wie Passwörter.** Schicke einen Kopplungslink direkt an die Person, nie in eine Gruppe. Poste keinen Screenshot der Seite Phone app oder Notifications.
7. **Sende Berichte nur an den Host und an die Personen, die der Host nennt.** Sie listen Zuschauer und auf, was jeder gegeben hat.
8. **Lösche, was nur einmal gebraucht wurde:** eine Datei für einen anderen PC, eine an ein Handy gesendete Aufnahme, eine exportierte Liste.
9. **Aufnahmen anderer Menschen liegen in deiner Verantwortung.** Ob du das Live eines anderen aufnehmen, behalten oder posten darfst, hängt vom Recht an deinem Ort und von den Rechten der Person ab. Vereinbart im Team, wer was posten darf, und lösche eine Aufnahme, wenn die Person darin darum bittet.
10. **Nur in einem Netz, dem du vertraust.** Schalte die Handy-App aus, solange der PC in einem öffentlichen WLAN ist.
