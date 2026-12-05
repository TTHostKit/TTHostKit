# FAQ: Wie mache ich…?

Kurze Antworten, gruppiert danach, was du vorhast. Jede sagt dir, wo du klicken musst.

Drei Dinge funktionieren fast überall und lohnen sich als Erstes:

1. **Der Pfeil und die drei Punkte** am Ende einer Zeile: Der Pfeil öffnet sie, die Punkte öffnen ihr Menü. Ein Rechtsklick öffnet dasselbe Menü.
2. **Ctrl+K** springt mit ein paar getippten Buchstaben zu jedem Account, Zuschauer, Follower, jeder Seite oder Aktion.
3. **Fahre mit der Maus** über einen Button oder eine Einstellung für einen einzeiligen Tipp.

## Inhalt

1. [Einrichten](#1-getting-set-up)
2. [Accounts](#2-accounts)
3. [Benachrichtigungen](#3-alerts)
4. [Ein Live ansehen](#4-watching-a-live)
5. [Aufnehmen](#5-recording)
6. [Battles und Spiele](#6-battles-and-games)
7. [Ein vergangenes Live wiedergeben](#7-replaying-a-past-live)
8. [Menschen: Gifter, Zuschauer und Follower](#8-people-gifters-viewers-and-followers)
9. [Zahlen für Hosts](#9-numbers-for-hosts)
10. [Suchen](#10-searching)
11. [Beiträge und Stories](#11-posts-and-stories)
12. [Clips, Reels und Exporte](#12-clips-reels-and-exports)
13. [Sich zurechtfinden](#13-getting-around)
14. [Speicher, Aufräumen und Datenschutz](#14-storage-clean-up-and-privacy)
15. [Updates](#15-updates)
16. [Wenn etwas nicht stimmt](#16-when-something-is-wrong)
17. [Über die App](#17-about-the-app)
18. [Aufnehmen und Teilen](#18-capturing-and-sharing)
19. [Analytics und Berichte](#19-analytics-and-reports)
20. [Live-Helfer und Host-Werkzeuge](#20-live-helpers-and-host-tools)
21. [Im Team arbeiten](#21-working-with-a-team)

---

## 1. Einrichten

### Wie installiere ich es?
Am einfachsten: Lade [TTHostKit-Setup.exe](https://github.com/tthostkit/tthostkit/releases/latest/download/TTHostKit-Setup.exe) herunter, öffne sie und klicke auf **Install**. Windows zeigt eine blaue Warnung, weil die Datei nicht mit einem bezahlten Zertifikat signiert ist: Klicke auf **More info** und dann auf **Run anyway**.

Oder füge dies in PowerShell ein und drücke Enter:

```powershell
irm https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.ps1 | iex
```

Es installiert die App, legt ein Symbol auf dem Desktop und im Startmenü an und startet sie. Siehe [Erste Schritte](getting-started.md).

### Kann ich es auf einem Mac benutzen?
Ja, als **Beta, die noch nicht auf einem echten Mac ausprobiert wurde**. Sie wird nur auf den Mac-Rechnern von GitHub gebaut und getestet, also melde bitte, was dir auffällt. Öffne **Terminal**, füge diese Zeile ein und drücke Return:

```sh
curl -fsSL https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.sh | sh
```

Es legt TT HostKit im Ordner Programme deines eigenen Benutzers ab, wo Launchpad und Spotlight es finden. Es fragt nach keinem Passwort und installiert nichts anderes. Führe dieselbe Zeile erneut aus, um zu aktualisieren. Zum Entfernen hängst du ` -s -- --uninstall` ans Ende der Zeile an; deine Aufnahmen, Daten und Einstellungen bleiben erhalten.

Was auf einem Mac anders ist:

- Sie sitzt in der **Menüleiste** oben am Bildschirm, nicht im Infobereich.
- Benachrichtigungen haben Titel, Text und Ton, aber keine Buttons und kein Bild, und der Mac führt sie unter "Script Editor". Die erste Benachrichtigung bittet dich eventuell, Mitteilungen zu erlauben.
- Zum Aufnehmen braucht es **ffmpeg**, das nicht für dich installiert wird. Mit Homebrew: `brew install ffmpeg`.
- Aufnahmen der App selbst enthalten nur den Ton der Player für Live, Replay und Beiträge.
- Beim ersten Aufnehmen der App fragt der Mac, ob TT HostKit den Bildschirm aufnehmen darf: Erlaube es unter Systemeinstellungen → Datenschutz & Sicherheit → Bildschirmaufnahme und starte die Aufnahme dann erneut.
- Die Version ist für Intel-Macs gebaut. Ein Mac mit Apple-Chip führt sie über Rosetta aus, dessen Installation Apple anbietet.
- **Start with Windows** heißt dort **Start at login**.

### Ich habe zwei "TT HostKit"-Symbole auf dem Desktop, oder das Symbol tut nichts. Warum?
Dein Desktop wird über OneDrive zwischen deinen PCs geteilt. Ein Symbol, das auf einem PC erstellt wurde, zeigt auf die Dateien dieses PCs, also tut es auf dem anderen nichts. Ab Version 2.0.6 lässt das Installationsprogramm das Symbol des anderen PCs in Ruhe und gibt jedem PC sein eigenes, benannt **TT HostKit (name of the PC)**. Nimm das mit dem Namen dieses PCs oder den Startmenü-Eintrag, der nie geteilt wird.

### Brauche ich ein TikTok-Konto?
Nein. Alles funktioniert auf öffentlichen Seiten ohne Anmeldung. Die Anmeldung ist optional; siehe [Wie melde ich mich bei TikTok an?](#how-do-i-sign-in-to-tiktok)

### Wie starte ich es mit Windows?
Settings → General → **Start with Windows**. **Start minimised to tray** legt fest, ob sich das Fenster öffnet oder die App leise im Infobereich startet. Das funktioniert auch in der Kopie aus dem Microsoft Store.

### Wie lasse ich es weiterlaufen, wenn ich das Fenster schließe?
Settings → General → **Close button hides to tray**. Ist dies aus, beendet das Schließen des Fensters die App. Zum Beenden über den Infobereich klickst du mit rechts auf das Symbol und wählst **Quit**.

### Wie wechsle ich zwischen dunkel und hell?
Klicke unten in der Seitenleiste auf **Light** oder **Dark**, oder wähle Settings → General → **Theme**.

### Kann ich die App in meiner Sprache benutzen?
Ja, wenn sie zu den 26 gehört: Englisch, Gujarati, Nepalesisch, Arabisch, Bengalisch, Chinesisch (vereinfacht), Chinesisch (traditionell), Niederländisch, Filipino, Französisch, Deutsch, Hindi, Indonesisch, Italienisch, Japanisch, Koreanisch, Malaiisch, Polnisch, Portugiesisch, Russisch, Spanisch, Thailändisch, Türkisch, Ukrainisch, Urdu und Vietnamesisch. Wähle sie an einer von drei Stellen:

1. auf dem ersten Bildschirm der Einrichtung, wenn die App zum ersten Mal startet;
2. Settings → General → **Language**;
3. Rechtsklick auf das Infobereich-Symbol → **Language**.

Die App wechselt sofort, ohne Neustart, und die Handy-App folgt. Arabisch und Urdu werden von rechts nach links gesetzt. Datumsangaben, Zahlen und Mehrzahlformen folgen der Sprache. Ein Fenster, das schon für sich offen ist, etwa ein Replay oder der Co-Pilot, zeigt die neue Sprache, wenn du es erneut öffnest. Siehe [Language](user-guide.md#language) im Benutzerhandbuch.

### Wie komme ich zu Englisch zurück?
Drücke den Button mit der Aufschrift **English** neben der Sprachliste (Settings → General oder der erste Bildschirm der Einrichtung). Er steht immer auf Englisch, mit einem Globus darauf. Oder Rechtsklick auf das Infobereich-Symbol → **Language** → **English**, der erste Eintrag.

### Eine Übersetzung ist falsch. Wie behebe ich das?
Die Übersetzungen wurden maschinell erstellt und noch nicht von Muttersprachlern der jeweiligen Sprache gelesen, daher sind Korrekturen willkommen. Zwei Wege:

1. [Eröffne ein Issue](https://github.com/tthostkit/tthostkit/issues) mit der Sprache, dem Text, wie die App ihn zeigt, wo er steht und was er sagen sollte.
2. Ändere es selbst: Jede Sprache ist eine Datei, `tthostkit/locale/<code>.json`, in der neben jedem englischen Text seine Übersetzung steht. Korrigiere den Text und öffne einen Pull Request. [Die App in anderen Sprachen](translating.md#8-translating-a-language) enthält die Schritte und die Regeln, etwa dass jeder `{placeholder}` unverändert bleibt.

### Warum ist manches noch auf Englisch?
Einiges bleibt absichtlich auf Englisch oder so, wie es kam:

1. **Chat, Namen, Geschenknamen und Live-Titel** werden so gezeigt, wie TikTok sie sendet. Die App übersetzt nicht, was Leute geschrieben haben, und deine eigenen Notizen bleiben, wie du sie getippt hast.
2. **Einige Buttons des Systems selbst**, etwa Yes, No und Cancel, bleiben auf Englisch.
3. **Schlüsselwörter, die du tippst.** Wo eine Einstellung verlangt, ein Schlüsselwort aus einer gezeigten Liste zu tippen, ist das Schlüsselwort das gezeigte englische Wort: Die App versteht nur diese.
4. **Die Namen** TT HostKit, TikTok, Discord, Telegram, ntfy und ffmpeg sowie Datei- und Ordnernamen.
5. **Die Website, diese Hilfe und das Installationsprogramm** gibt es nur auf Englisch.
6. **Alte Einträge.** Eine Benachrichtigung, die schon in Activity steht, bleibt in der Sprache, in der sie geschrieben wurde.

Wenn ein ganzer Satz der App selbst auf Englisch ist, während der Rest übersetzt ist, fehlt diese Übersetzung oder wurde wegen eines Fehlers abgelehnt: Bitte [melde es](https://github.com/tthostkit/tthostkit/issues).

### Wie blende ich die Seitenleiste aus oder hefte sie an?
Klicke auf die Nadel oben in der Seitenleiste. Ist sie nicht angeheftet, schrumpft sie auf Symbole und öffnet sich, wenn du mit der Maus darüberfährst.

### Es gibt zu viele Einstellungen. Welche zählen?
Öffne Settings → **Essentials**: die zwei Dutzend, die die meisten brauchen, auf einer Seite. Alles andere steht in einem eigenen Abschnitt unter **Advanced**. Das Suchfeld durchsucht jede Einstellung und sagt dir, wie viele es gefunden hat.

### Wie blende ich Teile der App aus, die ich nie benutze?
Settings → Essentials → **Show these areas**. Schalte Browse, Analytics, Search, Activity, Recordings oder den Live-Co-Pilot aus, und er verschwindet aus dem Menü. Nichts wird gelöscht; schalte es jederzeit wieder ein.

### Wie sehe ich die Einrichtung beim ersten Start noch einmal?
Settings → Essentials → **Run setup again**, unten auf der Seite. Sie ändert dieselben Einstellungen wie die Seite Settings.

### TikTok funktioniert bei mir nur über ein VPN. Muss ich etwas einstellen?
Verbinde das VPN, und die App nutzt es. Wenn du stattdessen einen Proxy nutzt, trage ihn in Settings → Network → **Proxy** ein. Ist TikTok nicht erreichbar, steht in der Seitenleiste **Offline**, und Prüfungen warten, statt zu scheitern.

### Wie melde ich mich bei TikTok an?
1. Gehe zu Settings → **TikTok account** und drücke **Sign in to TikTok**.
2. Melde dich auf der eigenen Seite von TikTok an, die sich in der App öffnet. Die App sieht oder speichert dein Passwort nie.
3. Optional: Schalte **Use my sign-in for checks** ein, damit Downloads und Prüfungen deine Sitzung nutzen.

Abmelden kannst du an derselben Stelle.

---

## 2. Accounts

### Wie sehe ich überall nur einen Account?
Wähle ihn im Account-Umschalter oben auf jeder Seite, neben Back. Jede Seite zeigt dann nur diesen Account, bis du das **✕** neben dem Umschalter drückst oder **All accounts** wählst. Benachrichtigungen kommen weiterhin für jeden Account. Siehe [One account, or all of them](user-guide.md#one-account-or-all-of-them).

### Wie füge ich einen Account zum Beobachten hinzu?
1. Öffne **Accounts** und drücke **Add account**.
2. Füge einen @username oder einen Profil-Link ein. Du kannst mehrere auf einmal einfügen.

Es werden nur Benutzernamen und TikTok-Profil-Links angenommen. Beim Einfügen sagt das Feld, welche Accounts es hinzufügt und welche Teile kein Benutzername sind. Die erste Prüfung ist still: Vorhandene Beiträge werden notiert, nicht gemeldet.

### Wie halte ich einen Account oben in jeder Liste?
Öffne ihn und drücke **Pin**, oder Rechtsklick darauf → **Pin to the top of every list**. Angeheftete Accounts stehen in jeder Account-Liste zuerst. **Unpin** findest du an denselben Stellen.

### Wie füge ich jemanden hinzu, den ich in einer Liste sehe?
Klicke irgendwo mit rechts auf die Person (einen Gifter, einen Follower, einen Gast, einen Chat-Namen) und wähle **Start watching this account**.

### Wie höre ich auf, einen Account zu beobachten?
1. Zum Pausieren öffnest du den Account und schaltest **Monitoring** aus, oder du klickst mit rechts darauf und wählst **Pause monitoring**.
*Geändert in 2.3.1 (5. Dezember 2026): Der Papierkorb liegt jetzt beim Account unter **More** → **Stop watching and remove…**.*

2. Zum Entfernen öffnest du den Account und drückst das Papierkorb-Symbol. Das Feld zählt seine gespeicherten Dateien; hake **Also remove its library** an, dann kommen sie in den Papierkorb. Ein Ordner mit Aufnahmen, die als Keep for ever markiert sind, bleibt, wo er ist.

### Wie prüfe ich einen Account sofort?
Öffne ihn und drücke **Check now**, oder klicke mit rechts darauf und wähle **Check now**. **F5** prüft jeden Account.

### Wie gebe ich einem Account eigene Einstellungen?
*Geändert in 2.3.1 (5. Dezember 2026): **Overrides** liegt jetzt beim Account unter **More**, hier und in den Antworten unten.*

Öffne den Account und drücke **Overrides**. Du kannst seine eigenen Prüfzeiten, Aufnahme, Downloads und Benachrichtigungen festlegen. Einstellungen, die auf der Seite Settings mit **per account** markiert sind, kannst du überschreiben.

### Wie sehe ich den Follower-Verlauf eines Accounts?
Öffne den Account. Der Tab **Overview** hat das Follower-Diagramm; wähle 24 Stunden, 7 Tage, 30 Tage oder alles.

### Warum zeigt ein Account "Issue"?
Öffne ihn und lies die Zeile unter den Buttons. Die üblichen Ursachen sind ein falscher Benutzername, ein Account, der privat wurde oder entfernt wurde, oder dass TikTok die Prüfungen eine Weile begrenzt. Siehe [Wenn etwas nicht stimmt](#16-when-something-is-wrong).

---

## 3. Benachrichtigungen

### Wie schalte ich Benachrichtigungen für einen Account aus?
Accounts → Account wählen → **Overrides** → **Notifications** → stelle **Alerts on** auf Custom und schalte es aus. Dieser Account erscheint weiterhin in Activity; es gibt nur keine Pop-ups und keine Handy-Benachrichtigungen mehr.

### Wie gebe ich einem Account einen eigenen Benachrichtigungston?
Accounts → Account wählen → **Overrides** → **Notifications**. Stelle **Which sound** auf Custom und wähle einen Windows-Sound, **My own sound file** (eine .wav, die du darunter auswählst) oder **No sound**. **Hear its alert** oben spielt ihn ab. Der Ton für alle anderen steht in Settings → Notifications.

### Wie bekomme ich Benachrichtigungen auf dem Handy?
1. Installiere die kostenlose App **ntfy** aus dem Play Store oder App Store.
2. Scanne in Settings → **Notifications** den QR-Code mit dem Handy und tippe auf Subscribe.
3. Schalte **ntfy push to phone** ein und drücke **Send test to phone**.

Kommt der Test nicht an, siehe [Phone alerts: when something is wrong](phone.md#phone-alerts-when-something-is-wrong).

### Kann ich TT HostKit auf meinem Handy benutzen?
Ja, in deinem Heim-WLAN. Settings → **Phone app** → schalte **Phone app** ein, richte dann die Kamera deines Handys auf den Code und öffne den Link. Der Browser deines Handys zeigt, wer live ist, jedes gespeicherte Live mit Aufnahme und Chat, Gifter und Analytics, und kann eine Aufnahme starten. Nichts wird installiert, und nichts geht ins Internet. Die Schritt-für-Schritt-Anleitung ist [TT HostKit on your phone](phone.md#part-2-the-phone-app).

### Ist die Handy-App eine eigene App? Kann ich sie auf einem Tablet oder einem anderen Computer öffnen?
Sie ist ein Begleiter der App auf deinem PC, keine eigene App: Der PC beobachtet und nimmt auf, und der Begleiter zeigt es. Sie ist eine Webseite, die dein PC bereitstellt, also kann jeder moderne Browser in deinem Heimnetz sie öffnen. Ein Tablet scannt den Code wie ein Handy. Auf einem anderen Computer drückst du in Settings → Phone app auf **Copy link**, schickst dir den Link selbst und öffnest ihn dort. Siehe [Open it on a tablet or another computer](phone.md#open-it-on-a-tablet-or-another-computer).

### Wie koppele ich ein Handy?
1. Settings → **Phone app** → schalte **Phone app** ein. Fragt die Windows-Firewall, erlaube es in **Private** Netzwerken.
2. Bringe das Handy ins selbe WLAN wie den PC.
3. Richte die Kamera des Handys auf den Code auf dieser Seite und tippe auf den Link.

So legst du es auf den Startbildschirm: In Chrome tippst du auf **⋮** → **Add to Home screen**; in Safari tippst du auf **Share** → **Add to Home Screen**.

### Mein Handy kann die Handy-App nicht öffnen. Warum?
Fast immer liegt es an einem von drei Dingen: Das Handy ist im mobilen Netz oder in einem Gast-WLAN statt im WLAN des PCs; die Windows-Firewall blockiert es (erlaube **Python** in **Private** Netzwerken); oder ein VPN auf dem PC versteckt ihn vor deinem Heimnetz (schalte "allow local network access" des VPNs ein). Jeder Fall mit seiner Lösung steht in [The phone app: when something is wrong](phone.md#the-phone-app-when-something-is-wrong).

### Kann jemand anderes meine Handy-App öffnen?
Nur mit einem Kopplungsschlüssel und nur aus deinem eigenen Netz. Dein eigener Schlüssel steckt im Code, den du scannst: Teile kein Foto davon. Wenn er durchgesickert sein könnte, drücke in Settings → Phone app auf **New key**: Das ändert nur deinen eigenen Code, damit scannen damit gekoppelte Handys den neuen, und Leute, die du hinzugefügt hast, behalten ihre eigenen Links. Um einen Helfer hereinzulassen, gib deinen Code nicht weiter: [Gib ihm einen eigenen Link](#how-do-i-let-a-helper-use-the-phone-app). Die Handy-App kann nie etwas löschen, und wenn **Let the phone make changes** aus ist, kann sie nur ansehen.

### Wie spiele ich ein Live auf dem Handy wieder ab?
Öffne in der Handy-App **Replays**, tippe auf ein Live mit der Markierung **Recorded** und drücke auf Wiedergabe. Chat, Geschenke und Battles laufen im Takt mit dem Video; tippe auf eine Zeile, einen Höhepunkt oder einen Gast, um dorthin zu springen. Als MP4 gespeicherte Aufnahmen laufen auf einem Handy.

### Wie wähle ich, worüber ich benachrichtigt werde?
Settings → Notifications hat für jede Art von Ereignis eine Zeile, mit einem Schalter für Windows-Pop-ups und einem für dein Handy. Die Ereignisse sind: ging live, Live beendet, neuer Beitrag, neue Story, Gast beigetreten, ein beobachteter Account ist anderswo Gast, eine beobachtete Person im Publikum entdeckt, ein Schlüsselwort im Chat gesagt, Spitzname, Bio oder Avatar geändert, Follower-Meilenstein, Aufnahme fertig, ein nicht aufgenommenes Live, ein Beitrag, der durchstartet, ein geplantes Live steht bevor, Beitrag heruntergeladen, wiederholte Fehler, App-Update, wöchentliche Zusammenfassung. Einige Zeilen stehen auf dieser Seite unter **Advanced**.

### Wie schalte ich Benachrichtigungen eine Weile stumm?
Klicke unten in der Seitenleiste auf **Quiet**, oder klicke mit rechts auf das Infobereich-Symbol und wähle **Do not disturb**. Die Prüfungen laufen weiter; nur die Benachrichtigungen hören auf.

### Wie bekomme ich eine Benachrichtigung, wenn in einem Live-Chat ein Wort fällt?
Settings → Live → **Chat keywords to alert on**. Gib Wörter durch Kommas getrennt ein, zum Beispiel deinen Namen oder "collab". Das Komma einer japanischen, chinesischen, arabischen oder Urdu-Tastatur funktioniert genauso wie das gewöhnliche.

### Wie bekomme ich eine Benachrichtigung, wenn eine bestimmte Person im Live von jemandem auftaucht?
Settings → **Guests & audience** → **Extra people to spot**. Gib ihre @usernames ein. Leute, die du schon beobachtest, werden automatisch erkannt. Die App sieht Leute, die chatten, schenken, liken, folgen, teilen oder im Ranking stehen; stille Zuschauer sieht sie nicht namentlich, außer TikTok meldet ihr Beitreten.

### Wie bekomme ich eine Benachrichtigung, wenn jemand als Gast in ein Live kommt?
Gäste beobachteter Hosts werden automatisch erkannt. Um über jeden Gast Bescheid zu bekommen, schalte Settings → Guests & audience → **Alert on every guest** ein.

### Wie ändere ich, wie schnell es Dinge bemerkt?
*Korrigiert am 5. Dezember 2026: Seit Version 2.2.1 werden Lives standardmäßig jede Minute geprüft, nicht alle 2 Minuten, wie die nächste Zeile sagt.*

Settings → **Monitoring**. Standardmäßig werden Lives alle 2 Minuten geprüft, Profile alle 15, Beiträge alle 20 und Stories alle 30. Kürzere Zeiten bei vielen Accounts riskieren, dass TikTok dich begrenzt.

Um die Tageszeit herum, zu der ein Account üblicherweise live geht (von einer halben Stunde davor bis eine Stunde danach, nach seinen Lives der letzten vier Wochen), laufen seine Live-Prüfungen doppelt so oft, aber nie öfter als alle 30 Sekunden. Schalte das mit Settings → Monitoring → **Check more often near usual live times** aus. Ein einzelner fehlgeschlagener Blick nach einem Live wird nach 15 Sekunden wiederholt; nach wiederholten Fehlern beträgt die längste Wartezeit 10 Minuten. Solange TikTok gar nicht erreichbar ist, testet die App die Verbindung alle 20 Sekunden.

**Nach dem Update auf 2.2.1 haben sich meine Intervalle geändert.** Wo deine Einstellungen noch die alten Standardwerte hatten (120 Sekunden für Lives, 3600 Sekunden für die längste Wartezeit, 60 Sekunden für den Verbindungstest), wurden sie einmal auf die neuen gesetzt. Ein Wert, den du selbst gewählt hattest, blieb unberührt, und du kannst die alten Werte in Settings → Monitoring wieder einstellen.

### Ich bekomme unter Windows keine Pop-ups. Warum?
Prüfe Windows Settings → System → Notifications → TT HostKit und schalte Nicht stören oder Fokus aus. Drücke dann in Settings → Notifications auf **Test Windows toast**.

---

## 4. Ein Live ansehen

### Wie sehe ich ein Live an?
1. Öffne **Live**. Wer live ist, steht oben in der Liste.
2. Klicke auf einen. Das Video läuft links, mit Tabs rechts.

Ein Button **Watch** erscheint auch im Dashboard, in der Benachrichtigung und in jedem Rechtsklick-Menü, solange jemand live ist.

### Was sind die Tabs neben dem Video?
| Tab | Was er zeigt |
|---|---|
| Chat | Kommentare, Geschenke, Follows und Beitritte, während sie passieren |
| Gifts | Jedes Geschenk, das neueste zuerst |
| Top gifters | Alle, die geschenkt haben, seit sich die App verbunden hat, mit Diamanten, Geschenken und Anteil |
| Ranking | Die eigene Bestenliste von TikTok für den Raum |
| People | Alle, die im Raum gesehen wurden, und was jeder tat |
| Guests | Wer mit dem Host im Bild ist |
| Stats | Zuschauer jetzt, Spitze, Zuschauer gesamt, Zeit, Kommentare, Geschenke, Diamanten, Gifter, Follows, Likes |

### Wie sehe ich die Top-Gifter und die vollen Zahlen eines ganzen aufgenommenen Lives?
Öffne das Replay und wähle den Tab **Whole live**. Er hat die Endzahlen, die volle Gifter-Rangliste, wie sich das Schenken verteilte, die größten Geschenke, Geschenkarten, Battles, Spiele und die aktivsten Chatter. Im Tab **Top gifters** wechselst du von **Up to this moment** zu **Whole live** für die Endrangliste.

### Warum unterscheidet sich Top gifters von Ranking?
Sie messen verschiedene Dinge. **Top gifters** ist die eigene Zählung der App von Diamanten aus Geschenken, die sie nach dem Verbinden gesehen hat. **Ranking** ist die Bestenliste von TikTok in TikToks Punkten, die auch Schenken von vor dem Beitritt der App enthalten kann. TikTok sendet nur seine aktuellen Besten; die App behält alle, die sie im Ranking gesehen hat.

### Kann ich alle sehen, die zuschauen?
Kein Werkzeug kann jeden stillen Zuschauer auflisten. Der Tab **People** listet alle, die TikTok meldet: Leute, die chatten, schenken, liken, folgen, teilen, beitreten oder im Ranking stehen. Filtere ihn nach Gifters, Chatters, Followed or shared, Likers oder Only watched.

### Wie schlage ich jemanden aus dem Chat nach?
Klicke im Chat auf seinen Namen oder mit rechts darauf. Das Menü bietet sein Profil, sein Gifter-Profil, seine Kommentare und Geschenke und Start watching.

### Wie markiere ich einen Moment, zu dem ich zurückkehren will?
Drücke im Viewer auf **Mark**, oder **Ctrl+M**. Markierungen erscheinen als Höhepunkte für dieses Live.

### Wie öffne ich ihre TikTok-Seite?
Drücke **Profile** oder den Kompass-Button im Viewer. Sie öffnet sich im eigenen Browser der App (der Seite **Browse**).

### Wie öffnet sich der Viewer von selbst, wenn jemand live geht?
Settings → Live → **Auto-open live viewer**. Nutze Overrides, um das nur für einen Account zu tun.

---

## 5. Aufnehmen

### Wie sorge ich dafür, dass Aufnahmen weniger Platz brauchen?
Settings → Live → **Make recordings smaller**. Nach dem Ende eines Lives kodiert die App die Aufnahme noch einmal auf der Stufe, die du wählst: Light, Balanced, Strong, Smallest oder Custom mit eigenen Zahlen. Das beansprucht eine Weile den Prozessor und rührt eine Aufnahme erst an, wenn die kleinere fertig ist. Um es nur für einen Account zu tun, stelle es in den Overrides → Live & recording dieses Accounts ein.

### Wie behalte ich nur die letzten paar Aufnahmen eines Accounts?
Settings → Live → **Recordings to keep per account**. 0 behält alle. Bei 5 kommen nach jeder neuen Aufnahme die sechstneueste und ältere in den Papierkorb. Jeder Account kann in seinen Overrides eine eigene Zahl haben.

### Wie nehme ich ein Live auf?
Drücke im Viewer auf **Record**. Der Button zeigt deutlich, wenn die Aufnahme läuft. Drücke ihn erneut zum Beenden.

### Wie nehme ich jedes Live automatisch auf?
Settings → Live → **Auto-record lives**. Um nur einige Accounts aufzunehmen, lass dies aus und schalte es in den **Overrides** jedes Accounts ein.

### Wo landen die Aufnahmen?
`Recordings\<username>` in deinem Datenordner. In der App: Die Seite **Recordings** listet jede Aufnahme jedes Accounts, und der eigene Tab **Recordings** eines Accounts listet seine eigenen. About → Locations zeigt den Ordner.

### Was brauche ich zum Aufnehmen?
ffmpeg. Startet die Aufnahme nicht, führe `winget install Gyan.FFmpeg` aus oder lege den Pfad in Settings → Live → **ffmpeg** fest.

Die Kopie aus dem Microsoft Store installiert ffmpeg nie selbst (Store-Apps dürfen keine Programme herunterladen), also installiere es dort einmal mit der obigen Zeile.

### Wie verhindere ich, dass Aufnahmen meine Festplatte füllen?
1. Settings → Live → **Maximum recording length** und **Stop recording below free space**.
2. [Data management](#how-do-i-free-up-space) kann Aufnahmen entfernen, die älter als eine Anzahl Tage sind, oder Aufnahmen unter einer Größe halten.

### Kann ich die App neu starten, während sie aufnimmt?
Ja. Beendest du sie über den Infobereich oder startest nach einem Update neu, wird die Aufnahmedatei zuerst abgeschlossen. Beim erneuten Verbinden beginnt eine neue Datei, und Replay fügt beide auf einer Zeitleiste zusammen.

### Wo sehe ich jede Aufnahme?
Öffne **Recordings** im Menü (Ctrl+5): jede Aufnahme jedes Accounts, die neueste zuerst. Suche nach Name oder Datum oder wähle einen Account. **Play** öffnet sie mit Chat und Geschenken.

### Woher weiß ich, dass die Aufnahme funktioniert?
Recordings → **Status and missed lives**. Die Karte sagt in einem Satz **Recording**, **Armed** oder **Not armed**, listet auf, welche Accounts von selbst aufgenommen werden und warum die anderen nicht, und zeigt den freien Platz auf dem Laufwerk der Aufnahmen.

### Wie stelle ich sicher, dass eine Aufnahme nie gelöscht wird?
Wähle sie auf der Seite **Recordings** aus und drücke **Keep for ever** (es steht auch im Drei-Punkte-Menü und im Tab Recordings eines Accounts). Kein Aufräumen entfernt sie oder den Chat und die Geschenke ihres Lives, egal was die Regeln sagen, und "Recordings to keep per account" überspringt sie. Wenn du sie von Hand löschst, fragt dich die App zuerst mit ihrem Namen danach.

### Woher weiß ich, dass ein Live nicht aufgenommen wurde?
Du bekommst eine Benachrichtigung, die den Grund nennt, zum Beispiel, dass die Festplatte voll war oder ffmpeg nicht gefunden wurde, und das Live steht unter **Recordings → Status and missed lives** und im Dashboard. Ein nur teilweise aufgenommenes Live steht ebenfalls dort, mit dem, was fehlt.

### Die App war gestern Nacht geschlossen. Habe ich ein Live verpasst?
Die App kann es nicht wissen und sagt das auch: Accounts, die du aufnimmst, bekommen unter Recordings → Status and missed lives einen Hinweis "may have been missed" mit den Zeiten, in denen sie geschlossen war. Er wird nur notiert, wenn die App zwanzig Minuten oder länger weg war, und es gibt dafür keine Benachrichtigung.

### Wie bekomme ich eine Aufnahme auf mein Handy?
Drücke auf der Seite Recordings die drei Punkte der Aufnahme → **Send to phone…** und scanne den Code mit einem Handy, das mit der Handy-App gekoppelt ist, im selben WLAN. Sie spielt dort ab, und der Browser des Handys kann sie speichern. In diesem Code steckt kein Schlüssel, also wird ein Handy, das nicht gekoppelt ist, zuerst um die Kopplung gebeten. Die Handy-App muss eingeschaltet sein.

---

## 6. Battles und Spiele

### Wie sehe ich den Stand eines Battles?
Öffne das Live. Ist der Host in einem Battle, erscheint über dem Video ein Punktebalken mit beiden Ständen, der Restzeit und den besten Unterstützern jeder Seite. Er zeigt das Ergebnis, wenn das Battle endet.

### Was ist mit Team-Battles?
Der Balken behandelt jedes Team als eine Seite, benannt nach seinen Hosts, mit den Teamsummen und den eigenen Punkten jedes Hosts darunter. Bei drei oder mehr Hosts oder Teams wird er zu einer Rangliste. TikTok nennt die Hosts, wenn ein Battle beginnt; steigst du mitten im Battle ein, zeigt ein unbenannter Host bis zum nächsten Battle "Host" mit dem Ende seiner ID.

### Was ist die Tafel in einem Live mit mehreren Gästen?
Sind mehrere Leute im Bild, gibt TikTok jedem von ihnen Punkte. Die App zeigt sie als Rangliste über dem Video: alle im Bild, der Beste zuerst, mit markiertem Host.

### Werden Punktestände gespeichert?
Ja, mit dem Chat, ab Version 1.4.0 (Battles) und 1.5.0 (Punkte bei mehreren Gästen). Replay zeigt sie zum Zeitpunkt der Wiedergabe, und der Tab **Stats** eines vergangenen Lives listet seine Battles und Spiele. Lives, die von älteren Versionen gespeichert wurden, haben keine gespeicherten Punktestände.

---

## 7. Ein vergangenes Live wiedergeben

### Wie gebe ich ein vergangenes Live wieder?
1. Öffne **Live** und wähle den Account (Accounts offline stehen unter den Live-Accounts).
2. Wähle **Past lives** und öffne das Live: Drücke den Pfeil am Ende der Zeile oder klicke doppelt darauf.
3. Der Tab **Replay** spielt die Aufnahme ab, mit Chat und Geschenken im Gleichlauf.

Du kannst auch auf der Seite **Recordings** eine Aufnahme öffnen oder mit rechts auf ein vergangenes Live klicken und **Replay with chat and gifts** wählen.

### Was kann ich im Replay tun?
1. Klicke auf eine Zeile, um das Video dorthin springen zu lassen.
2. Nutze die Zeitleiste: Lila ist aufgenommen, gelbe Markierungen sind die größten Geschenke, blaue sind Gäste, die beitreten, rot zeigt Beginn oder Ende eines Battles. Zeige nahe an eine Markierung, um zu lesen, was sie ist; klicke, um kurz davor zu springen. Die Legende unter dem Balken benennt die Farben.
3. Nutze dieselben Tabs wie bei einem Live. Jeder zeigt das Live so, wie es zum Zeitpunkt der Wiedergabe stand, also füllen sich Top gifters und Ranking, während die Aufnahme läuft.
4. Filtere den Chat nach Art oder durchsuche ihn.
5. Ändere die Geschwindigkeit bis zu 4×. **Space** spielt und pausiert; **Left** und **Right** springen 10 Sekunden.

### Was, wenn das Live nicht aufgenommen wurde?
Replay funktioniert trotzdem. Es geht Chat und Geschenke auf ihrer eigenen Uhr durch, ohne Video.

### Wo ist die Top-Gifter-Liste für ein ganzes Live?
Öffne das vergangene Live und klicke auf den Tab **Gifts** neben Replay. **Top gifters** ist die erste Tabelle. Im Replay selbst zeigt der Tab **Top gifters** die Rangliste bis zum gerade gespielten Moment.

### Wie springe ich direkt zu einem Geschenk, einem Gast oder einem Höhepunkt?
Klicke doppelt darauf im Tab **Gifts**, **People** oder **Stats** des vergangenen Lives. Replay öffnet sich an diesem Moment.

### Wie sehe ich die Zahlen eines vergangenen Lives?
Der Tab **Stats** des vergangenen Lives: Zeit live, Spitze der Zuschauer, Kommentare, Diamanten, geschätzte Einnahmen, neue Follower, ein Minuten-Diagramm, Battles, Spiele und Höhepunkte.

---

## 8. Menschen: Gifter, Zuschauer und Follower

### Wie erfahre ich alles über einen Gifter?
Klicke in einer beliebigen Liste mit rechts darauf und wähle **Gifter profile**. Es zeigt:

1. sein Segment (Wal, Stammgast, neu, ruhend, einmalig, gelegentlich) und ob sein Schenken steigt oder nachlässt;
2. Diamanten, geschätzten Wert, Rang und Anteil, Lives, in denen er geschenkt hat, Durchschnitt pro Live und größtes Geschenk;
3. wann in einem Live er üblicherweise schenkt und wie viel während Battles oder mit einem Gast im Bild;
4. eine Tabelle Live für Live und seine Lieblingsgeschenke.

Wähle oben **All time**, 90, 30 oder 7 Tage oder **One live**; jede Zahl folgt.

### Wie sehe ich, wer meine größten Unterstützer sind?
Analytics → Gifters → **Gifters** listet jeden Gifter mit Segment und Trend; filtere nach Segment oder suche nach Namen. Gifters → **Supporters** listet alle, die geschenkt oder gechattet haben.

### Wie sehe ich, wer mehr gibt und wer abspringt?
Analytics → Gifters → Gifters hat die Listen **Rising**, **Slipping away** und **New gifters** sowie **Who comes back**: Von den Erstschenkern jedes Lives, wie viele wieder geschenkt haben.

### Wie finde ich Unterstützer, die nicht mehr kommen?
Analytics → Gifters → Supporters → **Gone quiet** listet Top-Unterstützer, die deine letzten Lives verpasst haben. Lege die Anzahl in Settings → Insights & clips → **Gone quiet after** fest.

### Wie führe ich eine private Notiz über einen Zuschauer?
Analytics → Gifters → Supporters → öffne den Zuschauer und tippe ins Notizfeld. Notizen bleiben auf deinem PC, außer du schaltest **Show notes about viewers in the phone app** ein (Settings → Phone app); dann kann sie jeder lesen, der mit der Handy-App gekoppelt ist. Das Feld sagt, was gilt: "Private note (only on this PC)" oder eine Notiz, die gekoppelte Leute lesen können.

### Wie sehe ich die Follower und Gefolgten eines Accounts?
Öffne den Account und wähle **Followers** oder **Following**. Die Liste zeigt je 100 mit **Show more**, und **Search** durchsucht die ganze Liste. **No longer listed** zeigt Leute, die gegangen sind.

### Wie exportiere ich Follower in eine Tabelle?
Öffne den Account → Followers (oder Following) → **Export CSV**.

### Warum enthält die Follower-Liste weniger Leute, als das Profil sagt?
TikTok gibt von einer großen Liste nur einen Teil heraus, und jedes Mal einen anderen. Die App behält alle, die sie bekommen hat. Deshalb wird niemand als "no longer listed" markiert, außer fast die ganze Liste kam zurück.

### Wie öffne ich das TikTok-Profil von jemandem?
Klicke mit rechts darauf und wähle **View profile** (in der App) oder **Open profile in web browser**. Ein Doppelklick auf einen Follower oder einen platzierten Zuschauer tut dasselbe.

### Wie sehe ich alles, was eine Person gesagt oder gesendet hat?
Klicke mit rechts darauf und wähle **Find their comments and gifts**. Search öffnet sich mit dieser Person über jedes gespeicherte Live.

---

## 9. Zahlen für Hosts

Alles hier wird aus Lives berechnet, mit denen die App verbunden war. Beobachte deinen eigenen Account, um deine eigenen Zahlen zu bekommen.

### Wie sehe ich, wie meine Lives insgesamt laufen?
Analytics → Host → **Scorecard**. Sie gibt die Erkenntnisse in einfachen Sätzen, acht Kennzahlen mit der Veränderung von neu gegenüber früher, ein Diagramm Live für Live, zwischen neun Messgrößen umschaltbar, jedes Live in einer Tabelle, Treue des Publikums und deine Battle-Bilanz.

### Wie sehe ich den Bericht eines Lives?
Analytics → Host → **Broadcasts** → klicke auf das Live; sein Bericht erscheint darunter. Oder öffne es über Live → Past lives.

### Wie sehe ich, welche Geschenke ich bekomme?
Analytics → Gifters → **Gifts**: Summen und Wert, Top-Gifter, Geschenkarten, größte Geschenke, Geschenkgrößen, wann Geschenke eintreffen, Serien und Gifter-Segmente.

### Wie sehe ich, welches Live oder welcher Beitrag Follower gebracht hat?
Analytics → Audience → **Followers**. Jeder Gewinn oder Verlust wird dem letzten Live oder Beitrag davor gutgeschrieben. Die Follower-Liste wird etwa einmal am Tag neu gelesen, also ist eine Änderung nur auf diese Zeit genau bekannt.

### Wie sehe ich, wie ein Beitrag läuft?
Analytics → **Posts**. Scoreboard vergleicht jeden Beitrag mit deinem Üblichen, und **Post by post** zeigt die Kurve eines Beitrags. Aufrufe und Likes werden über die Zeit abgetastet, also bauen sich die Kurven ab dem Tag auf, an dem du beginnst.

### Wie sehe ich, welche Gäste helfen?
Analytics → Audience → **Guests** vergleicht die Zeit jedes Gasts im Bild mit dem Rest desselben Lives und zeigt das Publikum, das sich beobachtete Hosts teilen.

### Wie finde ich meine beste Zeit, live zu gehen?
Analytics → Host → **Best times**: eine Heatmap aus Woche und Stunde. Eine Stunde braucht mindestens 10 Minuten Live-Zeit, um zu zählen.

### Wie nutze ich den Co-Pilot während meines eigenen Lives?
Drücke **Co-pilot** in Analytics oder den Augen-Button im Viewer. Ein kleines Fenster bleibt oben und zeigt unbeantwortete Fragen, wiederkehrende Unterstützer, Erst-Chatter und dein Ziel. Klicke auf eine Frage, sobald du sie beantwortet hast. Lege dein Ziel in Settings → **Live co-pilot** fest.

### Wie bekomme ich die wöchentliche Zusammenfassung?
Drücke in Analytics auf **Weekly digest**, um sie jetzt zu erstellen. Sie wird auch an dem Tag und zu der Zeit in Settings → **Weekly digest** erstellt, und die Schlagzeile kann an dein Handy gehen.

---

## 10. Suchen

### Wie finde ich einen Kommentar, ein Geschenk oder eine Person in einem beliebigen gespeicherten Live?
Öffne **Search**. Tippe Wörter und grenze dann ein:

1. nach Art: Chat, Geschenke, Follows, Gäste oder Battles;
2. nach Account und nach Zeitraum;
3. nach Person (**From**);
4. nach Geschenkgröße (**Gifts from N diamonds**).

Klicke doppelt auf ein Ergebnis, um genau diesen Moment wiederzugeben. **Export CSV** speichert die Ergebnisse.

### Wie finde ich die größten Geschenke über alle meine Lives?
Search → **Gifts** → stelle **Gifts from 500 diamonds** ein (oder eine beliebige Größe).

### Wie durchsuche ich, was die App bemerkt hat, nicht was gesagt wurde?
Öffne **Activity** und nutze seine Filter und das Suchfeld. Klicke einen Eintrag mit rechts an für **Replay this moment of the live**.

### Wie springe ich schnell zu einem Account oder einer Seite?
Drücke **Ctrl+K** und tippe. Es findet Accounts, Zuschauer, Follower, Seiten und Aktionen.

---

## 11. Beiträge und Stories

### Wie speichere ich neue Beiträge automatisch?
Es ist standardmäßig an: Settings → Posts → **Auto-download new posts** und **Auto-download stories**. Stories verschwinden nach 24 Stunden, also wird jede gefundene Story gespeichert.

### Wie speichere ich Beiträge, die es vor dem Hinzufügen des Accounts gab?
Settings → Posts → **Download existing posts at first check**, bevor du den Account hinzufügst. Für einen schon hinzugefügten Account klickst du mit rechts auf einen beliebigen Beitrag und wählst **Download all not yet saved**.

### Wie speichere oder öffne ich einen Beitrag?
Klicke mit rechts darauf für **Open**, **Save a copy to…**, **Show in folder**, **Download now**, **Open in browser tab** und **Copy link**.

### Wie sehe ich einen Beitrag in der App an?
Öffne **Browse**, wähle den Account und klicke auf ein Video. Es läuft im Bereich rechts.

### Wo sind gespeicherte Beiträge?
`Downloads\<username>` in deinem Datenordner oder im Tab **Posts & stories** des Accounts.

### Wie lief ein Beitrag im Vergleich zu meinem Üblichen?
Analytics → Posts → **Scoreboard** listet jeden Beitrag mit Aufrufen, Likes und Like-Rate sowie seinen Aufrufen nach 1 Stunde, 24 Stunden und 7 Tagen, jeweils markiert als über, unter oder üblich. Dein Übliches ist der mittlere Wert der 20 neuesten anderen Beiträge des Accounts im selben Alter. Siehe [Posts: scoreboard, growth and best time](user-guide.md#posts-scoreboard-growth-and-best-time).

### Warum zeigt ein Beitrag – statt seiner Aufrufe nach 1 Stunde oder 24 Stunden?
Die App notiert die Aufrufe jedes neuen Beitrags etwa stündlich und berechnet die Zahl aus den zwei Messwerten um diesen Zeitpunkt. Lief sie damals nicht oder war der Beitrag schon alt, als du den Account hinzugefügt hast, gibt es keinen Messwert nah genug, also zeigt sie – und rät nicht.

### Warum ist nichts als über oder unter markiert?
Ein Beitrag wird mit mindestens 5 anderen Beiträgen verglichen, die im selben Alter einen Messwert haben. Bis der Account so viele hat, zeigt das Scoreboard die Zahlen ohne Urteil. Ändere die 5 in Settings → Goals & reports → Analytics.

### Wächst ein Beitrag noch, oder ist er abgeschlossen?
Analytics → Posts → **Growth**. Ein Beitrag ist abgeschlossen, wenn seine letzten 24 Stunden an Messwerten weniger als 2 % zu seinen Aufrufen hinzufügten. Die Ansicht zeigt auch, wie lange abgeschlossene Beiträge brauchten, um 95 % ihrer Aufrufe zu erreichen, und eine Kurve für jeden der neuesten Beiträge.

### Was ist die Benachrichtigung "Beitrag startet durch"?
Ein Beitrag zwischen 1 Stunde und 3 Tagen alt hat mindestens 3-mal so viele Aufrufe wie deine Beiträge üblicherweise im selben Alter. Du wirst einmal pro Beitrag benachrichtigt, am PC und auf deinem Handy. Schalte es aus, oder für einen Account aus, in Settings → Notifications → **A post is taking off**. Ändere die 3 in Settings → Goals & reports → Analytics → **Posts: taking off means**.

### Wann ist die beste Zeit zum Posten?
Analytics → Posts → **Best time to post** vergleicht den Wochentag und die Stunde des Postens mit den Aufrufen nach 24 Stunden. Ein bester Tag oder eine beste Stunde wird nur genannt, wenn mindestens zwei je 3 Beiträge haben; davor steht dort "not enough posts yet". Es zeigt, was bisher gut lief, nicht, was es verursacht hat.

---

## 12. Clips, Reels und Exporte

### Wie schneide ich einen Clip aus einem Live?
Analytics → Host → Broadcasts → Live wählen → drücke **Clip** neben einem Höhepunkt. Das Live muss aufgenommen worden sein. Lege Vorlauf und Nachlauf in Settings → Insights & clips fest.

### Nutzen Clips mit Untertiteln, was ich gesagt habe?
Nein. In einem Replay brennt **Clip with captions…** den gespeicherten Chat dieses Abschnitts ein, bis zu zehn Minuten. Die App hat keine Spracherkennung. Es braucht eine Aufnahme und ffmpeg.

### Wie erstelle ich ein Highlight-Reel?
Analytics → Host → Broadcasts → Live wählen → **Highlight reel**. Es schneidet die besten Momente zu einem Hochformat-Video zusammen. Lege Länge und Untertitel in Settings → Insights & clips fest.

### Was kann ich aus einem Live exportieren?
Analytics → Host → Broadcasts → **Export**: den Sendungsbericht (HTML), eine Kapitelliste, Höhepunkt-Markierungen (CSV), DaVinci-Resolve-Markierungen (EDL), den Chat als Untertitel (SRT) und Chat und Geschenke (CSV).

### Wie exportiere ich eine Liste?
Klicke in der App mit rechts auf eine Liste oder Tabelle und wähle **Export this list (CSV)**. Die ganze Liste wird gespeichert, auch die Zeilen hinter "Show more". **Copy this list** legt sie in die Zwischenablage, bereit zum Einfügen in eine Tabelle. Top gifters, Ranking, People und die Tabellen von Whole live haben auch einen **Export**-Button.

### Wie exportiere ich Chat und Geschenke eines Replays?
Klicke im Replay mit rechts auf die Chat-Liste oder die Geschenk-Liste → **Export this list (CSV)**. Jede Zeile hat die Zeit im Live, Datum und Uhrzeit, wer, was und die Diamanten. Die Chat-Liste exportiert, was ihr Filter und ihre Suche gerade zeigen.

### Wohin gehen Exporte?
In den Ordner `Exports` in deinem Datenordner. Die App öffnet den Ordner, wenn ein Export fertig ist.

---

## 13. Sich zurechtfinden

### Was macht der Rechtsklick?
| Rechtsklick auf | Du bekommst |
|---|---|
| Einen Account | Watch, Aufnehmen, vergangene Lives, Details, Beiträge, Follower, Einblicke, Geschenkanalyse, Profil, Benutzername kopieren, jetzt prüfen, pausieren |
| Eine Person | Profil ansehen, im Webbrowser öffnen, Benutzername kopieren, Gifter-Profil, Unterstützer-Verlauf, ihre Kommentare und Geschenke, Beobachten starten |
| Ein vergangenes Live | Replay, Zahlen, Geschenke, Leute, eigenes Fenster, Exporte, die Aufnahme zeigen |
| Eine Aufnahme | Mit Chat und Geschenken abspielen, dein Videoplayer, im Ordner zeigen, aufs Handy senden, für immer behalten, löschen |
| Einen Activity-Eintrag | Diesen Moment wiedergeben, die Geschenke und Leute des Lives, den Beitrag oder die Datei öffnen, dazu die Person und den Account |
| Einen Beitrag oder eine Aufnahme | Öffnen, speichern, herunterladen, im Ordner zeigen |

### Was sind der Pfeil und die drei Punkte am Ende einer Zeile?
Der Pfeil öffnet die Zeile: Er spielt die Aufnahme ab, öffnet das Live oder springt zu diesem Moment. Doppelklick und Enter tun dasselbe. Die drei Punkte öffnen das Menü der Zeile, dasselbe, das ein Rechtsklick öffnet. Ein einzelner Klick wählt die Zeile nur aus. In den Chat- und Geschenk-Listen des Replays springt ein einzelner Klick zu diesem Moment.

### Was sind die Tastenkürzel?
| Tasten | Aktion |
|---|---|
| Ctrl+K | Zu allem springen |
| Ctrl+1 to Ctrl+9 | Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings (das Menü von oben) |
| Ctrl+0 | About |
| Ctrl+Shift+G | Logs (auch ein Button auf der Seite About) |
| F5 | Jeden Account jetzt prüfen |
| Ctrl+M | Diesen Moment in einem Live markieren |
| Space, Left, Right | Im Replay: abspielen oder pausieren, 10 Sekunden zurück oder vor |
| Ctrl+W | Das Fenster ausblenden |
| Esc | Ein Replay- oder Profilfenster schließen |

### Was steht im Infobereich-Menü?
Klicke mit rechts auf das Infobereich-Symbol für: die App öffnen, wer live ist, neueste Beiträge, jetzt alle prüfen, Überwachung pausieren, nicht stören, Downloads öffnen, Einstellungen, Sprache und beenden.

### Eine Liste hört bei 100 Leuten auf. Wie sehe ich den Rest?
Drücke unter der Liste auf **Show more** für die nächsten 100.

### Wie sortiere ich eine Liste?
Klicke auf eine Spaltenüberschrift. Klicke erneut zum Umkehren und ein drittes Mal für die ursprüngliche Reihenfolge. Die ganze Liste wird sortiert, auch die Zeilen hinter "Show more".

### Wie mache ich eine Spalte oder einen Bereich breiter?
Ziehe am Rand einer Spaltenüberschrift; Doppelklick passt sie an. Ziehe die Lücke zwischen zwei Bereichen (die Liste und das, was sie öffnet), um ihre Größe zu ändern; die App merkt sich, wo du sie gelassen hast.

### Wie sehe ich, was hinter einer Zahl steckt?
Rechtsklick auf die Zeile → **Details**. Bei einer Person: jedes Geschenk, jeder Kommentar und jedes Follow von ihr in dem Live oder den Lives, die gezeigt werden. Bei einer Geschenkart: wer sie gesendet hat. Bei einem Geschenkgrößenband, einem Höhepunkt oder einem Battle: alles darin. Klicke in Details doppelt auf eine Zeile, um diesen Moment abzuspielen.

---

## 14. Speicher, Aufräumen und Datenschutz

### Wo sind meine Dateien?
About → Locations listet jeden Ordner. Der Standard-Datenordner ist `%LOCALAPPDATA%\TTHostKit\Data`; ändere ihn in Settings → Storage. Die Einstellungen liegen in `%APPDATA%\TTHostKit\settings.json`.

### Wie schaffe ich Platz?
1. Öffne About → **Manage data** (oder Ctrl+K und tippe "manage").
2. Hake eine Datenart an und sage, wie alt sie werden darf. Du kannst auch den Platz begrenzen, den Aufnahmen brauchen.
3. Lies **Would be removed** und drücke dann **Clean up now**.

Dateien kommen in den Papierkorb. Temporäre Dateien, Logs und Datenbankeinträge werden endgültig gelöscht. Dateien, die gerade geschrieben werden, werden nie angefasst.

### Wie räume ich automatisch auf?
Lege in **Manage data** die Regeln fest, drücke **Save these rules** und schalte **Automatic clean-up** ein. Es ist aus, bis du es einschaltest, und es entfernt nur, was deine gespeicherten Regeln sagen.

### Wie räume ich nur einen Account auf?
Wähle in Manage data den Account unter **Apply to**.

### Wie lösche ich gespeicherte Chats?
Öffne den Account → **Chat logs**, wähle einen oder mehrere aus und drücke Delete, oder nutze das Menü, um alte oder alle zu entfernen. Sie kommen in den Papierkorb. Wird der Chat eines Lives entfernt, verschwindet er aus Replay, Search und Analytics.

### Ein Zuschauer hat mich gebeten, seine Daten zu entfernen. Wie mache ich das?
1. Klicke ihn in einer beliebigen Liste (Chat, Gifter, Unterstützer, Follower, Gäste, Suchergebnisse) mit rechts an, oder drücke die drei Punkte in seiner Zeile, und wähle **Erase this person's data…**.
2. Lies, was die App über ihn hält: seine Chat-Zeilen und Geschenke, seinen Platz in Gästelisten und Rankings, seinen Eintrag in der Follower-Liste, deine Notiz über ihn mit ihren früheren Fassungen, sein gespeichertes Bild.
3. Drücke **Erase**.

Es wird endgültig gelöscht, nicht in den Papierkorb verschoben. Die Zeilen aller anderen bleiben genau, wie sie waren. Sagt das Feld, dass ein Live noch läuft, lösche erneut, nachdem dieses Live endet: Der Chat eines laufenden Lives wird nicht angefasst.

**Do not store this person again** ist für dich angehakt. Damit lässt die App ihn aus jedem späteren Live, jeder Liste und jeder Benachrichtigung heraus. Um ihn zu erkennen, behält sie eine verschlüsselte Markierung seiner TikTok-ID, nicht seinen Namen. Er erscheint weiterhin im Live-Viewer, solange ein Live läuft; davon wird nichts gespeichert.

### Was bleibt, wenn ich eine Person lösche?
1. Aufnahmen, Clips, Screenshots und Karten. Aus einem Video oder Bild lässt sich nicht eine Person herausnehmen; lösche die Datei, wenn sie ihn zeigt.
2. Dateien, die du exportiert hast. Das Feld sagt dir, wie viele Dateien in `Exports` ihn nennen.
3. Was andere Leute im Chat über ihn getippt haben.
4. Die Summen eines Lives, etwa seine Diamanten und Kommentare. Sie sind schlichte Zahlen.
5. Alles, was schon gesendet wurde: ein Bericht, eine Discord- oder Telegram-Benachrichtigung, eine Datei für einen anderen PC.

Die Kopien der Datenbank in `Backups` werden ebenfalls bereinigt: die täglichen und die, die beim Import einer Datei von einem anderen PC aufbewahrt wurden (mit "before-import" oder "replaced" im Namen).

Eine Person wird über ihre TikTok-ID gefunden, also wird nie jemand mit demselben Anzeigenamen angefasst. Ein Account, den du beobachtest, wird so nicht gelöscht: [Entferne stattdessen den Account](#how-do-i-stop-watching-an-account).

### Wie speichere ich eine gelöschte Person wieder?
Klicke sie mit rechts an (im Viewer eines Lives, in dem sie ist) und wähle **Store this person's data again…**. Was gelöscht wurde, kommt nicht zurück.

### Was wird für jedes Live gespeichert?
Jeder Kommentar, jedes Geschenk, Follow und Teilen; Likes pro Person; Gäste-Wechsel; Battle- und Spielstände; das Ranking von TikTok; die Zuschauerzahl über die Zeit; und alle, die im Raum gesehen wurden. Leute, die einzeln beitreten, werden nicht gespeichert, außer du schaltest Settings → Live → **Log viewer joins** ein.

### Verlässt etwas meinen PC?
Nur dies:

1. Anfragen an TikTok;
2. der Benutzername eines Lives, dem beigetreten wird, an den Signaturdienst (Euler Stream), den die Live-Chat-Bibliothek zum Öffnen des Chats nutzt;
3. Anfragen an GitHub für Update-Prüfungen und an den Python-Paketindex, wenn sich die App oder ihre Download-Werkzeuge aktualisieren;
4. Benachrichtigungen, die du an ntfy senden lässt;
5. Benachrichtigungen, die du an deinen eigenen Discord-Kanal oder Telegram-Chat senden lässt. Beides ist aus, bis du es einrichtest.

Es gibt keine Telemetrie. Die Handy-App wird von deinem eigenen PC in dein eigenes Netz bereitgestellt und sendet nichts ins Internet. Ein Bericht, eine Dankesliste oder eine Datei für einen anderen PC verlässt ihn nur, wenn du sie selbst sendest. Die [Datenschutzseite](https://tthostkit.github.io/privacy.html) hat die vollständige Erklärung.

### Wie ziehe ich mit allem auf einen neuen PC um?
Settings → Storage → Move to another PC. Erstelle auf dem alten PC eine Datei, kopiere sie hinüber, importiere sie auf dem neuen und starte neu. Es kopiert einmal; es ist keine Synchronisierung.

### Wird beim Importieren mit dem zusammengeführt, was auf dem PC ist?
Nein. Es ersetzt dort die Accounts, Lives, Beiträge, Aktivität und Leute, nachdem es eine Kopie der alten Datenbank in Backups aufbewahrt hat. Aufnahmen, Chat-Dateien und Beiträge, die schon dort sind, werden nie gelöscht oder überschrieben.

### Was steckt in der Datei, die ich übertrage, und ist sie privat?
Die Datenbank, deine Einstellungen, die Bilder der beobachteten Accounts und was du angehakt hast: Chat, Beiträge, Aufnahmen. Sie ist eine gewöhnliche Zip-Datei ohne Passwort und enthält Namen, Kommentare und Geschenke anderer Leute sowie deine Notizen über Zuschauer. Halte sie privat und lösche sie nach dem Umzug. Dein Kopplungsschlüssel für das Handy, die Einstellungen der Handy-App und die Liste der Leute, die sich verbinden können, sind nie darin; Schlüssel für Benachrichtigungen nur, wenn du sie ankreuzt. Das Importieren einer Datei lässt die Handy-Kopplungen dieses PCs, wie sie waren.

---

## 15. Updates

### Wie aktualisiere ich die App?
About → **Check for updates**, dann **Install update**. Deine Daten und Einstellungen bleiben erhalten. Die App kann auch selbst prüfen: Settings → Updates.

### Woher weiß ich, dass ein Update das echte ist?
Die App prüft es für dich. Die Prüfsummenliste jeder Version ist mit dem Schlüssel des Projekts signiert; die App lehnt ein Update ab, dessen Liste nicht damit signiert ist, und prüft dann den Download anhand der Liste. Scheitert eine der beiden Prüfungen, wird nichts installiert. Das beginnt mit Version 2.2.0: Ältere Versionen prüfen nur die Prüfsumme. Die Installationsdatei, die du selbst herunterlädst, wird von nichts geprüft; du kannst sie von Hand mit `SHA256SUMS.txt` vergleichen. Siehe [Updating](updating.md).

### Wie aktualisiere ich die Download-Werkzeuge?
About → **Update download tools**. Das behebt die meisten Probleme, die auftreten, nachdem TikTok seine Seite ändert.

### Ich habe es aus dem Microsoft Store installiert. Wie wird es aktualisiert?
Durch den Store, wie jede Store-App. In der Store-Kopie sind die eigene Update-Prüfung der App und ihre Updates der Download-Werkzeuge (yt-dlp, gallery-dl) ausgeschaltet, und About sagt **Updates come from the Microsoft Store**: Die Store-Regeln erlauben einer App nicht, neuen Code herunterzuladen, und die Dateien einer Store-App lassen sich nicht ändern. Neue Download-Werkzeuge kommen mit jedem Store-Update.

### Kann ich zwischen der Store-Kopie und der Kopie von dieser Website wechseln?
Ja. Beide halten Einstellungen, Aufnahmen und Statistiken in denselben Ordnern, also findet jede, was die andere gespeichert hat. Das Entfernen der Store-Kopie löscht sie nicht. Die Store-Kopie ist von Microsoft signiert, also zeigt Windows bei der Installation keine blaue Warnung.

### Wie sehe ich, was sich geändert hat?
Lies das [Änderungsprotokoll](../CHANGELOG.md) oder die [Releases-Seite](https://github.com/tthostkit/tthostkit/releases).

---

## 16. Wenn etwas nicht stimmt

### Wie prüfe ich, ob alles funktioniert?
About → **Test with TikTok**. Es prüft jeden Account, verbindet sich mit einem Live, falls eines läuft, und nimmt kurz auf. Es braucht, dass TikTok erreichbar ist.

### Die Seitenleiste sagt Offline. Was tue ich?
TikTok ist nicht erreichbar. Verbinde dein VPN oder prüfe deinen Proxy. Die App versucht es selbst erneut und macht weiter, sobald TikTok antwortet.

### Es heißt, TikTok begrenzt die Prüfungen. Was bedeutet das?
TikTok antwortet vorerst ohne Daten, meist weil zu viele Anfragen von deiner Verbindung kamen. Die App lässt diese Prüfungen ruhen, jedes Mal länger, und versucht es selbst erneut. Lives, Chat und Aufnahme funktionieren meist weiter. Längere Prüfzeiten in Settings → Monitoring helfen.

### Ein Gast wird als Zahl angezeigt. Warum?
TikTok sendet Gäste als Benutzer-IDs. Der Name füllt sich, sobald sie chatten, liken oder im Ranking stehen, und wird für spätere Lives gemerkt.

### Wo sehe ich, was die App gerade tut?
About → **Open logs** oder von überall **Ctrl+Shift+G**. Die Dateien liegen in `Logs` in deinem Datenordner; **Open log folder** auf About öffnet ihn.

### Wie setze ich meine Einstellungen zurück?
Schließe die App, benenne `%APPDATA%\TTHostKit\settings.json` um und starte die App erneut. Deine Daten werden nicht angefasst.

### Wo melde ich ein Problem?
[Eröffne ein Issue](https://github.com/tthostkit/tthostkit/issues/new/choose) mit der Version aus About, was du getan hast, was passiert ist und den letzten Zeilen des Logs. Entferne Benutzernamen, die nicht öffentlich werden sollen. Weitere Lösungen stehen unter [Troubleshooting](troubleshooting.md).

---

## 17. Über die App

### Kann sie private Accounts beobachten?
Nein. Ein privater Account wird als privat gemeldet, und nichts darüber kann gelesen werden.

### Ist die Geldzahl genau?
Nein. Sie multipliziert Diamanten mit dem Wert, den du festlegst, als Schätzung. Die Auszahlung von TikTok an einen Creator ist anders.

### Decken die Zahlen ein ganzes Live ab?
Sie decken ab, was die App sah, während sie verbunden war. Alles, bevor sie beitrat oder während sie getrennt war, fehlt.

### Gehört das zu TikTok?
Nein. Es ist ein unabhängiges Werkzeug. Nutze es verantwortungsvoll und achte die Rechte und die Privatsphäre der Creator.

---

## 18. Aufnehmen und Teilen

### Wie mache ich einen Screenshot der App?
Drücke **Ctrl+Shift+S** in einem beliebigen Fenster der App oder klicke unten in der Seitenleiste auf **Capture** → **Screenshot**. Das vorderste Fenster wird als PNG in `Screenshots/<account>` gespeichert und in die Zwischenablage kopiert.

### Wie nehme ich die App mit Ton auf?
Drücke **Ctrl+Shift+R** oder Capture → **Record**. Ein kleines rotes Abzeichen mit Zeitanzeige und Stopp-Button erscheint über der Titelleiste; es ist nicht in der Aufnahme. Drücke zum Beenden das Kürzel erneut oder den Stopp-Button. Das MP4 wird neben den Screenshots gespeichert. Der Ton ist das, was der PC abspielt; schalte ihn mit Capture → **Record sound** aus.

### Wie nehme ich in der Form von TikTok auf?
Capture → **Recording shape** → 9:16. Für ein Bild, das den Rahmen füllt, schalte zuerst **Presentation mode** ein.

### Was ist der Präsentationsmodus?
Capture → **Presentation mode** oder **Ctrl+Shift+P**. Die Seitenleiste verschwindet, der Text wird größer und das Fenster wird 9:16, also ist eine Aufnahme schon in TikTok-Form und auf einem Handy lesbar. **Esc** verlässt ihn.

### Wie nehme ich nur einen Bereich auf?
Klicke mit rechts auf eine beliebige Tafel (Top gifters, ein Diagramm, die Scorecard) → **Save as image** oder **Record this**. Nichts sonst auf dem Bildschirm ist im Ergebnis.

### Wie mache ich eine Dankeskarte für meine Top-Gifter?
Analytics → Host → Broadcasts → Live wählen → **Export** → **Share card** → **Top gifters card**. Das Bild wird gespeichert, in einer Vorschau gezeigt und zusammen mit einer vorformulierten Beschreibung in die Zwischenablage kopiert. Gifter erscheinen mit ihren Profilbildern.

### Welche anderen Karten gibt es?
**Battle result**, **Live recap** und **Milestone** (ein Follower-Meilenstein oder ein neuer Rekord bei den Spitzen-Zuschauern). **Animated card** macht kurze Videos: ein Ranglisten-Rennen, einen Diamanten-Zähler und eine Wiedergabe des Battle-Stands.

### Wie bekomme ich alles für einen Beitrag auf einmal?
Export → **End-of-live pack**. Ein Ordner mit der Rückblickskarte, der Top-Gifter-Karte, den Beschreibungen und, wenn das Live aufgenommen wurde, dem Highlight-Reel.

### Wie ändere ich die Größe der Karten?
Settings → Capture → **Card size**: 9:16 für TikTok, Reels und Shorts, 1:1 für einen Feed-Beitrag, 16:9 für YouTube.

### Wie setze ich meine Farben und meinen Credit auf alles?
Settings → Capture → **Brand kit**: zwei Farben, der Credit deines Editors und die Hashtags für Beschreibungen. Jeder Account kann ein eigenes haben (Accounts → der Account → seine eigenen Einstellungen). Screenshots, Bilder von Bereichen und Aufnahmen dieses Hosts bekommen einen schmalen Streifen mit dem Bild des Hosts, dem Handle und deinem Credit.

### Was ist die TikTok-Safe-Zone-Hilfe?
Sie markiert, wo die eigenen Buttons und die Beschreibung von TikTok bei einem Hochformat-Video sitzen. Schalte sie im Menü Capture oder bei einer Kartenvorschau ein. Sie ist nur eine Hilfe und nie in einer gespeicherten Datei. Die Zonen sind ungefähr: TikTok veröffentlicht keine genauen Zahlen.

### Wie speichere ich den Moment, der gerade in einem Live passiert ist?
Drücke **Ctrl+Shift+L** (Capture → **Save the last 30 seconds**). Es schneidet die letzten 30 Sekunden aus der laufenden Aufnahme in `Clips/<account>`. Das Live muss gerade aufgenommen werden; die App sagt es, wenn nicht. Die Länge steht in Settings → Capture.

### Woher kommen die Bilder der Gifter?
Die App speichert das Bild jedes Gifters, wenn sein Geschenk eintrifft. Bei Lives, die vor Version 1.9.0 gespeichert wurden, versucht sie den Link von TikTok von damals; diese Links laufen nach ein paar Tagen ab, also zeigen ältere Gifter eventuell einen Anfangsbuchstaben.

---

## 19. Analytics und Berichte

### Wie ist die Seite Analytics aufgebaut?
Sechs Blickwinkel oben: **Overview**, **Host**, **Posts**, **Gifters**, **Audience** und **Reports**, jeder mit eigenen Ansichten darunter. Jede Ansicht hat dieselbe Form: die Frage, die Antwort in ein bis zwei Sätzen, die Kennzahlen, ein Diagramm, dann die Tabellen.

### Wo fange ich in Analytics an?
Wähle einen Blickwinkel. Er öffnet sich auf einer **Summary**: den Kernantworten dieses Blickwinkels, einem Diagramm und jeder Ansicht mit dem, was sie sagt. Drücke **See more** oder **Open**, um eine Ansicht ganz zu lesen.

### In einem kleinen Fenster fehlen einige Analytics-Buttons. Wo sind sie hin?
In **More** am Ende der Leiste (vergleichen, der Wert eines Diamanten, Goal), Tabs in **More views** am Ende der Tab-Reihe und Blickwinkel in **More lenses**. Nichts wurde entfernt: Mache das Fenster breiter, und sie kommen in die Reihe zurück.

### Wie sehe ich einen Zeitraum oder vergleiche zwei?
Wähle den Zeitraum neben den Blickwinkeln (gesamt, die letzten 7, 30 oder 90 Tage, dieser Monat, letzter Monat, dieses Jahr oder **Custom dates…** für zwei beliebige Daten). **Compared with the period before** fügt jeder Zahl ihre Veränderung gegenüber dem Zeitraum davor hinzu. Jede Ansicht der Seite folgt beiden.

### Wie sehe ich das Schenken über einen Zeitraum, für einen Account oder alle?
Analytics → Gifters → **Over time**. Wähle den Zeitraum in der Leiste. Du bekommst Diamanten, Wert, Geschenke und Gifter nach Tag, Woche oder Monat (**Steps** ändert den Schnitt), den Top-Gifter jedes Schritts und wer im Zeitraum gegeben hat. **All accounts together** addiert jeden Account, und die zwei Tabellen unten stellen jeden hinzugefügten Account nebeneinander. Es zählt die Geschenke, die die App sah, während sie mit jedem Live verbunden war.

### Wie lege ich fest, was ein Diamant wert ist?
Klicke in der Analytics-Leiste auf den Diamantwert-Button (in einem schmalen Fenster steht er unter **More**). Lege den Wert und das Währungssymbol fest, für jeden Account oder nur für den gezeigten. Dieselben zwei stehen in Settings → Insights & clips. Jede Geldzahl in der App nutzt sie. Es ist eine Schätzung: Die echte Auszahlung von TikTok schwankt.

### Wie lege ich ein Monatsziel fest?
Analytics → **Goal**. Lege Diamanten und neue Follower für den Monat fest. Overview → **Goals** zeigt dann, wo du stehst, wo der Monat in diesem Tempo endet und wie viele Lives es noch braucht.

### Wen sollte ich zurückzugewinnen versuchen?
Analytics → Gifters → **Win back**: Stammgifter, die die letzten drei Lives oder mehr verpasst haben, gereiht nach dem, was sie früher gaben. **Lifecycle** zeigt, wie lange Gifter bleiben und wann sie meist aufhören.

### Wann kommen Geschenke, und was sind Battles wert?
Gifters → **Gift timing** zeigt den besten Teil eines Lives und wie viel während Battles oder mit einem Gast im Bild kam. Host → **Battles** vergleicht Diamanten pro Minute in und außerhalb von Battles, nach Gegner, und listet Gifter, die nur in Battles geben.

### Baut sich mein Publikum auf oder wandert es ab?
Audience → **Loyalty**: Von den Leuten, die in einer Woche erstmals gesehen wurden, wie viele in den Wochen danach zurück waren. **Funnel** zeigt, wie viele Zuschauer chatten, folgen und schenken. **New followers** zeigt, wie viele Leute, die gefolgt sind, zurückkamen.

### Was sollte ich wiederholen, und wie lange sollte ich live gehen?
Host → **What to repeat** reiht deine Lives nach Tag, Tageszeit, Länge und ob es ein Battle oder einen Gast gab. **Length** zeigt, wo die Diamanten pro Minute abfallen.

### Worüber reden die Leute im Chat?
Host → **Chat topics**: die am häufigsten benutzten Wörter (von mindestens zwei Leuten) und die gestellten Fragen, mit dem, was gegenüber dem Zeitraum davor steigt.

### Wie vergleiche ich mehrere Hosts?
Reports → **Hosts side by side**: eine Zeile pro beobachtetem Host bei denselben Messgrößen, jeweils mit eigenem Diamantwert.

### Wie bekomme ich einen Bericht zum Versenden?
Für einen Zeitraum: Reports → **Make the report** öffnet einen einseitigen Bericht für den Account und den Zeitraum in der Leiste; **Save as PDF** speichert ihn als PDF. Ein Monatsbericht wird auch Anfang jedes Monats von selbst erstellt (Settings → Goals & reports). Für ein Live siehe [Wie sende ich dem Host einen Bericht über ein Live?](#how-do-i-send-the-host-a-report-of-one-live)

### Was sind die Benachrichtigungen über ungewöhnliche Lives?
Nach einem Live sagt dir die App, wenn es ein Rekord war, weit unter deinem Üblichen lag oder einen Top-Gifter nach einer Pause zurückbrachte. Wähle in Settings → Notifications, welche du bekommst.

### Wie weit zurück reichen diese, und was lassen sie aus?
Sie decken jedes gespeicherte Live im Zeitraum ab. Die Zahlen decken nur ab, was die App sah, während sie verbunden war. Loyalty und New followers brauchen Lives in mindestens zwei verschiedenen Wochen, bevor sie etwas sagen.

### Wie bedanke ich mich bei den Leuten, die in meinem letzten Live gegeben haben?
Analytics → Gifters → **Thank-you list**. Sie listet die Top-Geber, Erstgeber, Wiederkehrer und neuen Follower des neuesten Lives mit drei **Copy**-Buttons: ein kurzer Text für eine Beschreibung, ein längerer für einen angehefteten Kommentar und nur die @handles. Auch **Supporters to thank** im Dashboard hat ein schnelles Kopieren. Die App postet nichts; du fügst es ein.

### Wie viel habe ich jeden Monat verdient?
Analytics → Reports → **Income by month**: Lives, Stunden, Diamanten und ihr geschätzter Wert für jeden Monat, mit dem Anteil der Plattform und der Gebühr der Agentur, wenn Take-home eingeschaltet ist. Speichere es als Tabelle oder als Seite zum Drucken. Es ist eine Schätzung aus den Geschenken, die die App sah, nicht die Auszahlung von TikTok; die letzte Spalte zählt Lives, die die App nur teilweise sah.

### Kann ich meine Zahlen aus TikTok Studio übernehmen?
Ja, aus einer Datei. Lade eine CSV oder XLSX von den Analytics-Seiten von TikTok Studio herunter, dann Analytics → Audience → From TikTok Studio → **Import from TikTok Studio…**. Prüfe die Vorschau: Die App wurde ohne eine Probe der Dateien von TikTok geschrieben, also zeigt sie jede Spalte und fragt, was sie ist, bevor sie etwas speichert. Importierte Zahlen sind als importiert markiert, und **Remove imported numbers…** nimmt sie wieder heraus. Siehe die [Anleitung](user-guide.md#numbers-from-tiktok-studio).

---

## 20. Live-Helfer und Host-Werkzeuge

### Warum synchronisieren die Follower eines Accounts nicht, und wie sehe ich, was er tut?
Öffne den Account → Followers. Die Zeile unter der Zahl sagt, was passiert: gerade am Lesen (mit Spinner, laufender Zählung und Fortschrittsbalken), wann das nächste Lesen fällig ist oder warum sie wartet (TikTok ist nicht erreichbar, TikTok begrenzt das Lesen von Listen, die Überwachung ist pausiert, die Liste ist ausgeschaltet oder privat). Listen werden standardmäßig einmal am Tag neu gelesen; **Sync** liest jetzt. Die Seitenleiste und die Kopfzeile des Accounts zeigen dasselbe, solange eine Prüfung läuft.

### Wie werde ich gewarnt, wenn sich der Raum leert?
Das Feld **Alerts** des Co-Piloten warnt, wenn Zuschauer oder Chat-Rate innerhalb einer festgelegten Zeit um einen festgelegten Anteil fallen. Settings → Live helpers → Drop alerts legt den Anteil, die Zeit, die Ruhezeit nach einer Warnung und fest, ob Zuschauer, Chat oder beides beobachtet werden.

### Woher weiß ich, wann ein Top-Unterstützer ankommt?
Der Co-Pilot sagt es einmal, wenn jemand aus den gewählten Segmenten beitritt oder zum ersten Mal spricht, optional mit einem Ton. Settings → Live helpers → Supporter arrives. TikTok sendet nicht jeden Beitritt in einem großen Raum, also kann eine Ankunft stattdessen bei ihrem ersten Kommentar oder Geschenk erscheinen.

### Was ist die Zeile unter dem Battle-Balken?
Der Abstand, wie schnell jede Seite punktet und was du pro Minute brauchst, um gleichzuziehen. Die letzten Sekunden werden hervorgehoben. Settings → Live helpers → Battles legt die Länge dieses Fensters fest.

### Was bekomme ich nach jedem Live?
Eine Zusammenfassung: die Top-Momente, die größten Einbrüche bei den Zuschauern, alle Neuen unter deinen Top-Gifter und bis zu fünf Vorschläge. Sie wird in Exports gespeichert und erscheint in Activity. Settings → Live helpers → After a live.

### Wie bringe ich einen Zielbalken, eine Rangliste oder neueste Geschenke in OBS?
Settings → Live helpers → **Overlays for OBS**, dann starte die App neu. Öffne `http://127.0.0.1:8765/` für die Adressen (Zielbalken, Rangliste, neueste Geschenke, Umfrage und Gewinner) und füge eine als Browserquelle hinzu. Sie funktionieren nur auf diesem PC und nutzen deine Markenfarben.

### Wie sehe ich, was mir nach der Plattform und meiner Agentur bleibt?
Settings → Goals & reports → Take-home: lege den Anteil der Plattform und die Gebühr der Agentur fest. Analytics → Overview zeigt dann Take-home neben dem geschätzten Wert.

### Kann das Live-Ziel von selbst steigen?
Ja. Settings → Goals & reports → "Raise the live goal when it is reached", mit der Schrittgröße und einer optionalen Grenze.

### Wie schreibe ich einem Unterstützer, der still geworden ist?
Klicke ihn mit rechts an → **Copy a message for them**. Deine eigene Vorlage wird ausgefüllt und kopiert; füge sie dort ein, wo du sie senden willst. Die App sendet nichts.

### Heben Beiträge das nächste Live, und welcher Abstand funktioniert am besten?
Analytics → Posts → **Posts and lives** vergleicht das Live nach jedem Beitrag mit deinem Üblichen und zeigt, welcher Abstand zwischen Posten und Livegang am besten lief, mit der Zahl der Beiträge, auf der das beruht.

### Wie vergleiche ich mich mit einem anderen Host?
Analytics → Reports → **Rival**. Wähle den Rivalen in Settings → Goals & reports oder lass es leer für den beobachteten Host, mit dem du die meisten Zuschauer teilst. Es listet auch seine Gifter, die nie in deinen Lives gesehen wurden.

### Was ist die Prognose?
Analytics → Overview → **Forecast** schätzt Diamanten für die Stunden, in denen du live gehen willst, aus deinen letzten Lives, mit einer wahrscheinlichen Spanne. Es ist eine Schätzung, kein Versprechen.

### Wie blende ich Spam aus und markiere Wörter im Co-Piloten?
Settings → Live helpers → Spam and warn words. Eine Nachricht, die zu oft wiederholt wird, bleibt aus den Listen. "My warn words" ist deine eigene Liste; sie sagt nichts über die Regeln von TikTok.

### Was ist die Moderatoransicht?
Der Co-Pilot ohne Geldzahlen, für jemanden, der im Raum hilft. Du kannst auch wählen, welche Bereiche er zeigt.

### Kann die App Geschenke laut vorlesen, während ich live bin?
Ja, solange der Co-Pilot für dieses Live offen ist. Klicke auf den Lautsprecher-Button im Co-Piloten. Wähle, was gesprochen wird, und das kleinste Geschenk, das eine Zeile wert ist. Es ist nur auf deinem PC zu hören; nichts wird an das Live gesendet. Schließe den Co-Piloten, und es hört auf. Ein PC ohne installierte Stimme spielt stattdessen kurze Töne.

### Wie führe ich eine faire Verlosung durch?
Co-pilot → Giveaway. Lege die Regel fest, lies sie vor und drücke Draw. Der Gewinner wird von der sicheren Zufallsquelle des Computers gewählt. "Copy proof" gibt die Zeit, die Regel, wie viele teilnahmen und den Gewinner. Eine neue Ziehung wird als neue Ziehung festgehalten.

### Kann die App eine Umfrage oder einen Gewinner im Chat posten?
Nein. Die App liest ein Live nur mit. Der Tab Poll zeigt eine Zeile zum Laut-Sagen und zählt dann eine Stimme pro Person aus dem Chat, solange der Co-Pilot mit laufender Umfrage offen ist.

### Wie lasse ich mich vor einem geplanten Live erinnern?
Co-pilot-Menü → **Before you go live…** oder der Button **Before you go live** auf der Live-Seite des Accounts → Weekly plan. Füge deine Zeitfenster hinzu. Die Benachrichtigung kommt 15 Minuten vorher; ändere das neben "Remind me". Sie kommt nur, solange die App läuft.

### Können andere Werkzeuge auf große Geschenke reagieren?
Settings → Live helpers → Gift-tier triggers. Eine Zeile wird in `Triggers/events.jsonl` im Datenordner geschrieben, wenn ein Geschenk eine Stufe erreicht, und an `/api/events` gesendet, wenn Overlays an sind. Nur dieser PC.

---

## 21. Im Team arbeiten

### Wie lasse ich einen Helfer die Handy-App nutzen?
Settings → Phone app → **People who can connect**. Tippe seinen Namen, wähle **Full access** oder **View only** und drücke **Add a person**. Ein Link und ein Code werden einmal gezeigt: Er scannt den Code, oder du sendest ihm den Link. Er muss im selben Netz wie der PC sein. Gib niemandem deinen eigenen Code. Siehe [Share it with helpers](phone.md#share-it-with-helpers-a-link-for-each-person).

### Was kann ein Helfer mit nur Ansehen sehen?
Alles, was eine Person mit vollem Zugriff sehen kann: Lives, Chat, Geschenke, Unterstützer, Aufnahmen, Analytics und Übergabenotizen. View only begrenzt, was eine Person ändern kann, nicht was sie sehen kann. Sie kann nicht pausieren, aufnehmen, einen Account hinzufügen oder, außer du erlaubst es, Notizen schreiben.

### Wer kann meine Notizen über Zuschauer lesen?
Nur du, am PC, bis du Settings → Phone app → **Show notes about viewers in the phone app** einschaltest. Es ist standardmäßig aus. Einmal an, kann jeder, der mit der Handy-App gekoppelt ist, sie lesen, und wer vollen Zugriff hat, kann sie schreiben. Übergabenotizen zu einem Account sind anders: Die kann jeder Gekoppelte immer lesen.

### Wie stoppe ich einen Helfer?
Settings → Phone app → People who can connect → der Papierkorb neben seinem Namen. Sein Link funktioniert nicht mehr, und ein Handy, das er offen hat, wird binnen Sekunden getrennt. Niemand sonst ist betroffen. **New link** gibt ihm einen neuen Link und beendet den alten.

### Wie sende ich dem Host einen Bericht über ein Live?
Öffne das vergangene Live und drücke **Report** (oder Analytics → Host → Broadcasts → Export → **Report to send to the host…**). Save HTML gibt eine Datei, die sich in jedem Browser öffnet und als PDF drucken lässt; Copy text gibt dasselbe für eine Chat-App. Er nennt Zuschauer und ihre Geschenke, also sende ihn nur an Leute, die das sehen sollen.

### Können Benachrichtigungen an das Discord oder Telegram meines Teams gehen?
Ja, mit deinem eigenen Discord-Webhook oder Telegram-Bot: Settings → Notifications → Alerts for a team. Füge einen Discord-Webhook-Link oder ein Telegram-Bot-Token und eine Chat-ID ein, schalte es ein und sende einen Test. Wähle in der Tabelle Events, welche Benachrichtigungen dorthin gehen.

### Was sendet eine Discord- oder Telegram-Benachrichtigung, und wer sieht sie?
Nur den Text der Benachrichtigungen, die du angehakt hast: den Account, was passiert ist und manchmal den Namen oder die Worte eines Zuschauers. Sie geht an Discord oder Telegram, und jeder in diesem Kanal oder Chat kann sie lesen. Nichts wird gesendet, solange der Kanal aus ist.

### Ist mein Discord-Webhook-Link oder Telegram-Bot-Token in der App sicher?
Er wird in der Einstellungsdatei auf diesem PC gespeichert, verdeckt getippt und nie ins Log geschrieben. Die App sendet ihn nur an die eigenen Adressen von Discord und Telegram. Behandle ihn wie ein Passwort; wenn er durchsickert, lösche den Webhook oder widerrufe das Token.

### Worauf sollte sich ein Team einigen?
Wer die Namen und Geschenke der Zuschauer sehen darf, wohin Berichte und Benachrichtigungen gesendet werden und wer Dateien nach der Nutzung löscht. Eine kurze Liste steht in [Privacy when a team uses it](phone.md#part-3-privacy-when-a-team-uses-it).
