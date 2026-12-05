# Benutzerhandbuch

Jede Seite von TT HostKit, von oben nach unten im Menü. Für Antworten Aufgabe für Aufgabe („Wie mache ich…?“) siehe die [FAQ](faq.md).

## Inhalt

1. [Orientierung](#getting-around)
2. [Dashboard](#dashboard)
3. [Live](#live)
4. [Browse](#browse)
5. [Accounts](#accounts)
6. [Recordings](#recordings)
7. [Activity](#activity)
8. [Analytics](#analytics)
9. [Der Live-Co-Pilot und Werkzeuge für ein Live](#the-live-co-pilot-and-tools-for-a-live)
10. [Search](#search)
11. [Aufnehmen und teilen](#capture-and-share)
12. [Settings](#settings)
13. [Die Handy-App](#the-phone-app)
14. [Im Team arbeiten](#working-with-a-team)
15. [About und Logs](#about-and-logs)
16. [Datenverwaltung](#data-management)
17. [Tray-Symbol](#tray-icon)
18. [Tastenkürzel](#keyboard-shortcuts)
19. [Bei TikTok anmelden (optional)](#signing-in-to-tiktok-optional)
20. [Was die Zahlen abdecken und was nicht](#what-the-numbers-do-and-do-not-cover)
21. [Daten anderer Personen](#other-peoples-data)

## Orientierung

### Das Menü

Das Menü links hat zwei Gruppen. **Monitor**: Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search. **App**: Settings und About. Darüber findet **Jump to…** alles durch Eintippen.

Unten in der Seitenleiste sagt eine Karte, was die App gerade tut (Watching, Someone is live, Recording, Paused, Offline oder Do not disturb) und wie viele Accounts live sind und aufgezeichnet werden. Darunter sind vier Buttons:

| Button | Was er tut |
|---|---|
| **Pause** / **Resume** | Hält jede Prüfung an und startet sie wieder |
| **Capture** | Öffnet das Capture-Menü: Screenshot, Aufnahme, Präsentationsmodus |
| **Quiet** | Nicht stören: Die Prüfungen laufen weiter, die Alerts hören auf |
| **Light** / **Dark** | Wechselt das Farbschema |

Die Stecknadel oben in der Seitenleiste hält sie offen oder lässt sie auf Symbole schrumpfen; verkleinert gleitet sie auf, wenn Sie mit der Maus darauf zeigen.

Teile, die Sie nie benutzen, können Sie aus dem Menü nehmen: siehe [Show these areas](#show-these-areas).

**Menü links oder rechts.** Der Button neben der Stecknadel oben im Menü schiebt es auf die andere Seite. Dieselbe Wahl gibt es unter Settings → General → **Sidebar side**: Left, Right oder Follow the language (rechts für Arabisch und Urdu, links für jede andere Sprache). Es wechselt sofort, ohne Neustart.

### Back and Forward

*Geändert in 2.3.1 (5. Dezember 2026): Die Reihe früherer Seiten ist weg; klicken Sie mit der rechten Maustaste auf **Back**, um die letzten Seiten zu sehen. Solange ein Account gewählt ist, sagt das der Anfang der Leiste ("Showing @… only"), mit **Show all accounts**. Die Einstellung für die Back- und Forward-Leiste blendet jetzt nur Back und Forward aus: Der Account-Schalter bleibt immer.*

Eine Leiste am oberen Rand jeder Seite zeigt, woher Sie gekommen sind: die letzten Seiten, dann die aktuelle Seite in Fettschrift. Klicken Sie auf eine frühere Seite, um direkt dorthin zurückzugehen. **Back** und der Vorwärtspfeil sind oben rechts. Jede Seite kommt so zurück, wie Sie sie verlassen haben: derselbe Account, derselbe Tab und dieselbe Stelle auf der Seite. **Alt+Left** und **Alt+Right** sowie die Zurück- und Vorwärts-Seitentasten einer Maus tun dasselbe (in Browse gehen diese Tasten in der Webseite zurück und vor). Settings → General → **Back and Forward bar** blendet die Leiste aus; die Tasten und Maustasten funktionieren weiterhin.

### Ein Account oder alle

*Geändert am 5. Dezember 2026, nach 2.3.0: Activity, Recordings, Search und Analytics haben kein eigenes Account-Feld mehr; der Schalter oben ist der einzige. Solange er All accounts zeigt, nennt Analytics neben seinem Titel den Account, den es zeigt.*

Der **Account-Schalter** oben auf jeder Seite, neben Back, sagt, wessen Zahlen die App zeigt: **All accounts** oder ein Account. Wählen Sie einen, und jede Seite folgt ihm: die Karten und Zähler des Dashboards, Activity, Recordings, Search, die Liste auf der Live-Seite und Analytics. Der Schalter ist hervorgehoben, solange ein Account gewählt ist, und das **✕** daneben geht zurück zu allen Accounts. Wenn Sie im Account-Feld von Activity, Recordings, Search oder Analytics einen Account wählen, stellt das auch den Schalter ein. Die Accounts-Seite behält ihre ganze Liste und zeigt den gewählten Account. Alerts kommen weiterhin für jeden Account. Die Wahl wird beim Schließen der App gemerkt.

### Vier Gewohnheiten, die überall funktionieren

1. **Der Pfeil und die drei Punkte.** In einer Tabelle hat jede Zeile am Ende einen Pfeil, der sie öffnet, und drei Punkte, die ihr Menü öffnen. Doppelklick und Enter öffnen sie ebenfalls. Ein einzelner Klick wählt die Zeile nur aus.
2. **Rechtsklick.** Jeder Account, jede Person, jedes vergangene Live und jeder Activity-Eintrag hat ein Menü mit allen Wegen dorthin. Es ist dasselbe Menü, das die drei Punkte öffnen.
3. **Ctrl+K.** „Jump to…“ findet beim Tippen jeden Account, Zuschauer, Follower, jede Seite und Aktion.
4. **Mauszeiger.** Jeder Button und jede Einstellung hat einen Tipp in einer Zeile.

![Zu allem springen](images/dark_jump.png)

### Listen und Tabellen

Lange Listen zeigen 100 Zeilen auf einmal, mit **Show more** darunter. Seiten passen sich einem kleinen Fenster an: Reihen von Buttons umbrechen und nebeneinanderliegende Bereiche werden gestapelt.

**Personen haben ihr Bild** neben dem Namen in jeder Tabelle, oder ihren Anfangsbuchstaben, wenn kein Bild gespeichert wurde. Wörter, die eine Zeile einer Art zuordnen, wie „regular“, „rising“, „finished“ oder „above“, werden als kleine farbige Etiketten dargestellt. Ein Strich (–) heißt, dass die App keine Zahl hat, nicht null.

**Jede Liste exportieren.** Klicken Sie mit rechts auf eine Liste oder Tabelle und wählen Sie **Export this list (CSV)** oder **Copy this list**. Die ganze Liste wird gespeichert, nicht nur die sichtbaren Zeilen, im Ordner `Exports`. Viele Listen haben außerdem einen **Export**-Button.

**Die Farbe zeigt, wie eine Zahl dasteht.** Eine Zahl mit einem Urteil wird in ihrer Farbe dargestellt, und das Wort bleibt immer daneben: grün für über Ihrem Üblichen, einen Anstieg („+12%“) oder einen durchstartenden Beitrag, rot für unter Ihrem Üblichen oder einen Rückgang („−8%“). Auch die Zahlenkarten im Dashboard und in Analytics haben einen farbigen Rand und eine farbige Zahl: im Dashboard rot, wenn ein Account live ist oder ein Account nicht geprüft werden kann, gelb, wenn etwas anderes Ihre Aufmerksamkeit braucht, grün, wenn alles in Ordnung ist und Aufnahmen gemacht wurden; in Analytics grün oder rot je nach Veränderung gegenüber dem Zeitraum davor.

**Nur ganze Zeilen.** Eine Zeile, die am oberen oder unteren Rand einer Tabelle oder Liste nicht ganz passt, wird erst gezeichnet, wenn sie passt, und das Mausrad hält am Rand einer Zeile an. Eine Tabelle, die breiter ist als ihr Bereich, scrollt seitlich, und wenn Sie auf eine Zelle zeigen, deren Text abgeschnitten ist, sehen Sie den ganzen Text.

**Sortieren und Größe.** Klicken Sie auf eine Spaltenüberschrift, um die ganze Liste zu sortieren (noch einmal zum Umkehren, ein drittes Mal zum Aufheben). Ziehen Sie am Rand einer Überschrift, um die Spalte zu verändern, und an der Lücke zwischen zwei Bereichen, um deren Größe zu ändern. Die App merkt sich, wo Sie einen Trenner gelassen haben.

**Details.** Rechtsklick auf eine Zeile → **Details** zeigt, was hinter ihren Zahlen steckt: die Geschenke und Kommentare einer Person, wer ein Geschenk geschickt hat, was bei einem Highlight passiert ist, wie ein Battle verlief.

![Details: die Geschenke einer Person in einem Live](images/dark_details.png)

### Angeheftete Accounts

Öffnen Sie einen Account und drücken Sie **Pin**, oder klicken Sie ihn irgendwo mit rechts an → **Pin to the top of every list**. Ein angehefteter Account steht in jeder Account-Liste der App ganz oben, mit einer kleinen Stecknadel neben dem Namen. Heften Sie so viele an, wie Sie möchten; **Unpin** gibt es an denselben Stellen.

## Dashboard
![Dashboard](images/dark_dashboard.png)

Ihr Startbildschirm. Er begrüßt Sie und hat oben rechts **Customise**, **Add account** und **Check all**.

*Geändert in 2.3.1 (5. Dezember 2026): **Needs attention** zeigt **All good**, wenn nichts Aufmerksamkeit braucht, und ein Klick auf **Live right now**, **Recorded** oder **New posts** öffnet Live, Recordings oder Activity. **Check all** ist jetzt eine gewöhnliche Schaltfläche.*

**Vier Zähler** stehen zuerst: gerade live, aufgezeichnet in 7 Tagen, neue Beiträge in 7 Tagen und wie viele Dinge Ihre Aufmerksamkeit brauchen. Zeigen Sie auf **Needs attention**, um zu lesen, was das ist.

Darunter besteht die Seite aus Abschnitten. Ein Abschnitt ist nur da, wenn er etwas zu zeigen hat.

| Abschnitt | Was er zeigt |
|---|---|
| **Live now** | Alle, die live sind, jeweils mit einem **Watch**-Button. Rechtsklick auf eine Zeile für das Account-Menü. |
| **Recorded and missed** | Die neuesten Aufnahmen mit Länge und Größe; ein Klick spielt eine mit ihrem Chat ab. Darunter jedes Live der letzten 7 Tage, das nicht aufgezeichnet wurde, mit dem Grund. |
| **Last live against usual** | Für jeden Account die Diamanten, Spitzenzuschauer und Länge seines neuesten beendeten Lives, markiert als darüber, darunter oder wie üblich. Ein Klick auf eine Zeile öffnet dieses Live. |
| **This week** | Diamanten, und der Auszahlungsbetrag, wenn Sie ihn eingeschaltet haben, für Accounts, die in den letzten 7 Tagen Geschenke erhalten haben. |
| **Supporters to thank** | Die Top-Schenker der neuesten Lives. **Copy thank-you list** kopiert die Namen als einfachen Text. |
| **Space left** | Freier Platz auf dem Laufwerk mit Ihren Daten, mit einer Warnung, bevor die Aufnahme stoppen würde, und einem **Manage data**-Button. |
| **Follower trend** | Ein Diagramm für einen Account über 24 Stunden, 7 Tage, 30 Tage oder die ganze Zeit. |
| **Recent activity** | Die neuesten Ereignisse. Rechtsklick auf eines, um den Moment abzuspielen oder den Account zu öffnen; **View all** öffnet Activity. |

„Üblich“ ist der mittlere Wert der zehn Lives dieses Accounts davor. Ein Live zählt ab 40 % darüber oder darunter als darüber oder darunter, und bei weniger als drei früheren Lives steht im Abschnitt, dass es noch nicht genug sind.

**Customise** blendet Abschnitte aus und ändert ihre Reihenfolge: Entfernen Sie das Häkchen, um einen auszublenden, ziehen Sie oder nutzen Sie **Move up** und **Move down**. **Reset** in diesem Fenster bringt alles zurück. Die Startseite der Handy-App zeigt dieselben Abschnitte in derselben Reihenfolge.

## Live
![Live](images/dark_live.png)

Zwei Aufgaben auf einer Seite: sehen, wer gerade live ist, und vergangene Lives wiederholen.

### Die Liste links
Jeder Account, den Sie beobachten. **Live now** kommt zuerst, mit der Dauer, wie lange sie schon live sind, wie viele zusehen und einer REC-Markierung, während aufgezeichnet wird. **Offline** folgt, mit dem Zeitpunkt des letzten Lives und der Zahl der gespeicherten Lives. Angeheftete Accounts stehen in jeder Gruppe vorn. Suche oben rechts; Rechtsklick auf einen Account für sein Menü.

### Ein Live ansehen
Wählen Sie einen Account, der live ist. Das Video läuft links, und die Tabs sitzen rechts. In einem schmalen Fenster rutschen die Tabs unter das Video. Wenn die Tabs wenig Platz haben, werden ihre Namen kürzer, und dann sieht man nur ihre Symbole; zeigen Sie auf ein Symbol, um seinen Namen zu sehen.

| Tab | Was er zeigt |
|---|---|
| Chat | Kommentare, Geschenke, Follows und Beitritte, während sie passieren. Ein Klick auf einen Namen öffnet das Menü dieser Person. |
| Gifts | Jedes Geschenk, das neueste zuerst. |
| Top gifters | Alle, die seit der Verbindung der App etwas geschenkt haben: Diamanten, Geschenke und Anteil. |
| Ranking | Die eigene Rangliste von TikTok für den Raum. TikTok sendet seine aktuellen besten Plätze; die App behält alle, die sie eingestuft hat. |
| People | Alle, die im Raum gesehen wurden, und was jeder getan hat. Nach Rolle filtern oder nach Namen suchen. |
| Guests | Wer mit dem Host auf dem Bildschirm ist. Namen erscheinen, sobald TikTok oder der Chat sie verrät. |
| Stats | Jetzt dabei, Spitze, Zuschauer insgesamt, Zeit live, Kommentare, Geschenke, Diamanten, Gifter, Follows und Likes. |

![Battle-Leiste: ein Team-Battle, eins gegen eins, vier Seiten und ein beendetes Battle](images/battle_bars.png)

Über dem Video:

1. **Battle bar.** In einem Battle: beide Punktestände, die Aufteilung, die verbleibende Zeit und die besten Unterstützer jeder Seite, dann das Ergebnis. In einem Team-Battle ist jedes Team eine Seite, benannt nach seinen Hosts, mit den eigenen Punkten jedes Hosts darunter. Drei oder mehr Seiten werden als Rangliste gezeigt.
2. **Game board.** In einem Live mit mehreren Gästen: die Punkte aller auf dem Bildschirm, der Beste zuerst, mit markiertem Host.

Bedienelemente im Kopf des Viewers: Stummschalten und Lautstärke, **Record**, **Mark** (Ctrl+M), um einen Moment zu markieren, der Co-Pilot, in Browse öffnen und schließen.

**Before you go live** auf der Live-Seite eines Accounts öffnet Ihre Checkliste und Ihren Wochenplan. Siehe [Before you go live](#before-you-go-live).

### Past lives
![Vergangene Lives eines Accounts](images/dark_live_past.png)

Wählen Sie einen beliebigen Account und dann **Past lives** (für einen Offline-Account ist das die einzige Ansicht). Jedes gespeicherte Live ist eine Zeile mit Datum, Länge, Spitzenzuschauern, Diamanten, Gifter, Kommentaren und ob eine Aufnahme existiert. Klicken Sie auf eine Überschrift zum Sortieren und nutzen Sie das Feld, um ein Live zu finden. Drücken Sie den Pfeil am Zeilenende (oder Doppelklick, oder Enter), um das Live zu öffnen, und die drei Punkte für sein Menü.

![Der Stats-Tab eines vergangenen Lives](images/dark_pastlive_stats.png)

Ein vergangenes Live hat vier Tabs:

1. **Replay.** Die Aufnahme, bei der sich alles andere im Gleichlauf bewegt. Siehe unten.
2. **Stats.** Sechs Kennzahlen, ein Diagramm Minute für Minute, die Battles und Spiele dieses Lives und Highlights.
3. **Gifts.** Top-Gifter, größte Geschenke und Geschenkarten für das ganze Live.
4. **People.** Alle, die gesehen wurden, die aktivsten Chatter, Gäste und neue Follower.

Öffnen Sie in diesen Tabs ein Geschenk, einen Gast, ein Battle oder ein Highlight (Pfeil oder Doppelklick), um Replay an diesen Moment springen zu lassen. **Report** erstellt eine Seite über dieses Live, die Sie an den Host schicken können: siehe [A report of a live to send](#a-report-of-a-live-to-send).

### Replay
![Replay mit dem Chat im Gleichlauf](images/dark_replay.png)

Replay ist aufgebaut wie der Live-Viewer, mit denselben sieben Tabs in derselben Reihenfolge. Jeder Tab zeigt das Live so, wie es im gerade abgespielten Moment stand: Top gifters, Ranking, Guests und Stats ändern sich also, während die Aufnahme läuft, und die Battle-Leiste und das Spielbrett erscheinen über dem Video, wenn sie vorhanden waren.

1. **Timeline.** Lila zeigt aufgezeichnete Abschnitte. Gelbe Markierungen sind die größten Geschenke, blaue sind beitretende Gäste, rote markieren den Beginn oder das Ende eines Battles. Ein Schlüssel unter der Leiste benennt jede Farbe mit einer Anzahl. Zeigen Sie nahe an eine Markierung, und eine Beschriftung über der Leiste nennt die Zeit und was es ist; klicken Sie, um dorthin zu springen. Ein Klick auf eine Markierung beginnt drei Sekunden davor, damit Sie sehen, wie es passiert. Klicken Sie irgendwo anders, um an diese Stelle zu springen, oder ziehen Sie.
2. **Chat-Tab.** Filtern nach allem, Chat, Geschenken oder Follows, Gästen und Battles. Suchen nach Wort oder Person. Klicken Sie auf eine Zeile, um dorthin zu springen. **Follow the video** hält die Liste beim aktuellen Moment.
3. **Controls.** Abspielen, 10 Sekunden zurück und vor, Geschwindigkeit von 0,5× bis 4×, Lautstärke und die Datei öffnen.
4. **Mehrere Aufnahmen** eines Lives werden auf einer Zeitleiste zusammengefügt. Wo es keine Aufnahme gibt, laufen Chat und Geschenke ohne Video weiter.
5. **Gar keine Aufnahme?** Replay geht den Chat und die Geschenke auf ihrer eigenen Uhr durch.

![Die Replay-Zeitleiste: eine Beschriftung über einer Markierung und der Farbschlüssel unter der Leiste](images/dark_replay_timeline.png)

![Top-Gifter im gerade abgespielten Moment](images/dark_replay_gifters.png)

**Whole live.** Der letzte Tab ist der, der sich nicht mit dem Video bewegt. Er deckt das Live von Anfang bis Ende ab:

1. Zehn Zahlen: Zeit live, Spitzen- und Gesamtzuschauer, Diamanten und ihr geschätzter Wert, Geschenke, Gifter, Kommentare, neue Follows und Likes.
2. **What stands out**: der Top-Gifter und sein Anteil, wie wenige Leute die Hälfte der Diamanten gegeben haben, das größte Geschenk, die lebhafteste Minute und wie viel während der Battles gegeben wurde.
3. **Top gifters, whole live**: alle, die geschenkt haben, nach Rang, mit Anteil, Geschenken, größtem Geschenk und erstem Geschenk.
4. **How gifting was spread**: der Anteil der Top 1, 5 und 10 Gifter, Geschenke nach Größe und der Anteil, der in den ersten und letzten zehn Minuten gegeben wurde.
5. **Biggest gifts**, **Gift types**, das Diagramm Minute für Minute, **Battles**, **Games on screen**, **Most active in chat** und **Highlights**.

Öffnen Sie eine Zeile, um diesen Moment abzuspielen. Im Tab Top gifters wechseln Sie zwischen **Up to this moment** und **Whole live**.

![Das ganze Live, von Anfang bis Ende](images/dark_replay_whole.png)

Replay bleibt auch bei sehr lebhaften Lives schnell: Eines mit über 100.000 gespeicherten Momenten öffnet sich in weniger als einer Sekunde.

### Ein Clip mit Untertiteln
In einem Replay schneidet **Clip with captions…** einen Abschnitt der Aufnahme, bis zu zehn Minuten, als Hochformat-Video (1080×1920) mit eingebranntem Chat dieses Abschnitts und Geschenken als hervorgehobenen Zeilen. Wählen Sie die Position (oben, Mitte oder unten, frei von den eigenen Buttons von TikTok), die Größe, einen dunklen Kasten hinter jeder Zeile und wie viele Zeilen gleichzeitig zu sehen sind.

Was es nicht tut: Die Untertitel sind der Chat, nicht das Gesprochene. Die App macht aus Sprache keinen Text. Der Button ist nur da, wenn das Live aufgezeichnet wurde, und er braucht ffmpeg. Die Aufnahme selbst wird nicht verändert, und ein Clip ersetzt nie einen älteren. Clips werden unter `Clips/<account>` im Datenordner gespeichert.

![Einen Clip mit Untertiteln machen: der Abschnitt, die Position und die Größe](images/dark_clip_captions.png)

### Ein Bericht über ein Live zum Senden

Öffnen Sie ein vergangenes Live und drücken Sie **Report**; in Analytics ist es Host → Broadcasts → **Export** → **Report to send to the host…**. Sie erhalten eine Seite über dieses Live: wann es war und wie lange, Spitzen- und Durchschnittszuschauer, Diamanten und ihr geschätzter Wert (und der Auszahlungsbetrag, wenn er eingeschaltet ist), neue Follower und Kommentare; wem zu danken ist (Top-Schenker, Leute, die zum ersten Mal geschenkt haben, Unterstützer, die zurückgekommen sind); die größten Geschenke, Gäste und Battle-Ergebnisse; was zu wiederholen ist; und wie das Live im Vergleich zum Üblichen des Accounts abschnitt.

**Save HTML** speichert ihn als eine Datei, die sich in jedem Browser öffnen lässt, auch auf einem Handy. Für ein PDF öffnen Sie ihn in einem Browser und drucken ihn. **Copy text** legt denselben Bericht als einfachen Text für eine Chat-App in die Zwischenablage. **Summary card** erstellt das Rückblickbild. Solange **Digest after every live** eingeschaltet ist (Settings → Live helpers, standardmäßig an), wird der Bericht nach jedem Live, dem die App gefolgt ist, auch von selbst im Ordner Exports gespeichert, und der Alert „After the live“ hat einen **Report**-Button, der ihn öffnet.

Der Bericht nennt Zuschauer und was sie geschenkt haben. Senden Sie ihn nur an Leute, die das sehen sollen. Die App sendet ihn an niemanden: Sie tun es. Er wird aus dem erstellt, was die App sah, während sie verbunden war; wo es zu wenig zum Vergleichen gibt, steht „not enough yet“.

![Ein Bericht über ein Live, bereit zum Senden an den Host](images/dark_live_report.png)

## Browse
Ein vollständiger TikTok-Browser in der App, gebaut auf Chromium. Ihre beobachteten Accounts stehen links; klicken Sie auf einen, um sein Profil zu öffnen, und wechseln Sie dann zwischen Profil, Videos und Live. Klicken Sie auf ein Video, um es im Bereich rechts abzuspielen, wo Sie es auch speichern können. Die Adressleiste nimmt jeden TikTok-Link.

## Accounts
![Accounts](images/dark_accounts.png)

Die Liste links zeigt jeden Account mit seinem Follower-Trend und einem Etikett für Live, Issue, Pending oder Disabled. Angeheftete Accounts stehen zuerst. Rechtsklick auf einen Account für sein Menü.

**Add account** nimmt @Benutzernamen und TikTok-Profil-Links, einen oder viele, und sonst nichts. Während Sie einfügen, sagt das Feld, welche Accounts es hinzufügen wird und welche Teile kein Benutzername sind. Nur öffentliche Accounts können beobachtet werden, und es wird kein Login verwendet.

Für den gewählten Account:

1. **Header:** Name, @Benutzername, Bio, Follower, Following, Likes und Beiträge, und **Pin**.
*Geändert in 2.3.1 (5. Dezember 2026): Die Schaltflächen sind **Watch live** (während eines Lives), **Check now**, **More** und der Schalter **Monitoring**. **More** enthält **Browse their TikTok**, **Overrides…** und **Stop watching and remove…**; der Papierkorb neben dem Schalter ist weg.*

2. **Buttons:** **Check now**, **Watch live** (solange live), **Browse**, **Overrides**, der **Monitoring**-Schalter und der Papierkorb.
3. **Overview:** die Übergabenotiz, der Follower-Verlauf und die neuesten Beiträge.
4. **Posts & stories:** alles Gespeicherte. Rechtsklick für Open, Save a copy, Show in folder, Download now, Download all not yet saved, Open in browser tab und Copy link.
5. **Recordings:** die aufgezeichneten Lives dieses Accounts. Öffnen Sie eines, um es mit Chat und Geschenken abzuspielen. Die Aufnahmen aller Accounts zusammen stehen auf der Seite [Recordings](#recordings).
6. **Chat logs:** der gespeicherte Chat jedes Lives mit Verbindung. Auswählen und Delete drücken zum Entfernen; sie gehen in den Papierkorb. Der Chat eines Lives, dessen Aufnahme mit Keep for ever markiert ist, wird in Ruhe gelassen, außer Sie sagen etwas anderes.
7. **Followers** und **Following:** die gespeicherten Listen, 100 auf einmal, mit Suche, **Current** und **No longer listed**, **Sync** und **Export CSV**. Die Liste passt ihre Größe dem Fenster an.

**Overrides** gibt einem Account eigene Prüfzeiten, Aufnahme, Downloads und Alerts.

**Die Übergabenotiz** ist eine kurze Notiz „für den, der als Nächstes dran ist“: was geplant ist, worauf zu achten ist. Alle, die mit der Handy-App gekoppelt sind, können sie lesen. Siehe [Im Team arbeiten](#working-with-a-team).

*Geändert in 2.3.1 (5. Dezember 2026): Einen Account entfernen Sie mit **More** → **Stop watching and remove…**; der Rest ist wie unten beschrieben.*

**Einen Account entfernen** (der Papierkorb) fragt zuerst. Das Fenster öffnet sich sofort und zählt die Dateien des Accounts im Hintergrund; dann bietet es **Also remove its library** mit der Zahl der Dateien und ihrer Größe an. Setzen Sie das Häkchen, und seine Beiträge, Stories, Aufnahmen, Chat-Protokolle, Clips und Exporte gehen in den Papierkorb. Ein Ordner mit Aufnahmen, die mit Keep for ever markiert sind, bleibt, wo er ist, ebenso Ordner, die ein anderer Account mitbenutzt.

## Recordings

![Recordings: jede Aufnahme von jedem Account in einer Liste](images/dark_recordings.png)

Jede Aufnahme von jedem Account in einer Liste, die neueste zuerst. Suchen Sie nach Account-Name oder Datum (ein Wochentag geht auch), oder wählen Sie oben einen Account. Die Spalten sind Account, Datum, Länge, Größe, Status und Datei.

| Was Sie tun wollen | Wie |
|---|---|
| Mit Chat und Geschenken abspielen | **Play**, der Pfeil, Doppelklick oder Enter |
| In Ihrem eigenen Videoplayer öffnen | Die drei Punkte → **Open in your video player** |
| Die Datei finden | **Show in folder** |
| Vor jeder Bereinigung schützen | **Keep for ever** |
| Auf einem Handy abspielen oder speichern | Die drei Punkte → **Send to phone…** |
| Löschen | **Delete** oder die Entf-Taste. Nach einer Rückfrage geht sie in den Papierkorb |

**Keep for ever.** Keine Bereinigung, weder von Hand noch automatisch, entfernt eine behaltene Aufnahme, den Chat und die Geschenke ihres Lives oder ein daraus gemachtes Bild. „Recordings to keep per account“ überspringt sie ebenfalls. Eine behaltene Aufnahme von Hand zu löschen, fragt vorher mit ihrem Namen nach.

**Send to phone…** zeigt einen Code. Scannen Sie ihn mit einem Handy, das mit der Handy-App gekoppelt und im selben WLAN ist: Die Aufnahme läuft dort, und der Browser des Handys kann sie speichern. Der Code enthält keinen Schlüssel, deshalb wird ein nicht gekoppeltes Handy zuerst um die Kopplung gebeten. Er braucht die eingeschaltete Handy-App (Settings → Phone app).

### Status und verpasste Lives

Der zweite Tab der Seite und die Leiste neben den Tabs beantworten „Funktioniert die Aufnahme?“.

**Recording status** sagt **Recording**, **Armed** (Lives werden von selbst aufgezeichnet) oder **Not armed**, in einem Satz, mit dem freien Platz auf dem Aufnahme-Laufwerk. **Accounts** listet jeden Account auf, ob er von selbst aufgezeichnet wird oder nicht, mit dem Grund. Ein Problem, wie ein fehlendes ffmpeg oder ein volles Laufwerk, wird mit einem Button gezeigt, der es behebt.

**Missed lives** listet drei Arten:

| Art | Bedeutung | Alert? |
|---|---|---|
| **Not recorded** | Ein Live fand statt und es wurde keine Aufnahme gemacht, zum Beispiel weil das Laufwerk voll war, ffmpeg nicht gefunden wurde oder die App nicht beitreten konnte | Ja |
| **Recorded in part** | Die Aufnahme begann spät, brach ab oder erreichte ihre maximale Länge. Der Eintrag sagt, wie viel fehlt | Ja |
| **May have been missed** | Die App konnte zwanzig Minuten oder länger nicht nachsehen: Sie war geschlossen, der PC im Ruhezustand, die Prüfung angehalten, oder TikTok war nicht erreichbar oder begrenzte die Prüfungen | Nein, nur aufgelistet |

Was sie nicht kann: Die App kann nicht wissen, ob jemand live ging, während sie nicht lief. „May have been missed“ sagt Ihnen, wann sie nicht nachgesehen hat, nicht, dass ein Live stattfand. Ein Account, dessen Aufnahme ausgeschaltet ist, wird ohne Alert als „Recording was off for this account“ aufgeführt.

![Aufnahmestatus und die Liste der verpassten Lives](images/dark_recordings_status.png)

## Activity
Die Zeitleiste von allem, was die App bemerkt hat. Filtern Sie nach Art (Live, Posts, Profile, Guests & audience, System), nach Account, nach Zeitraum oder nach Text. Öffnen Sie einen Eintrag mit seinem Pfeil oder per Doppelklick. Die drei Punkte oder ein Rechtsklick bieten **Replay this moment of the live**, die Geschenke und Personen des Lives, den Beitrag oder die Datei und Untermenüs für die beteiligte Person und den Account.

## Analytics

Für Hosts und Cutter. Alles hier wird aus Lives berechnet, mit denen die App verbunden war, beobachten Sie also Ihren eigenen Account, um Ihre eigenen Zahlen zu bekommen. Wählen Sie den Account oben rechts.

Die Seite hat eine Leiste, der jede Ansicht folgt: der **Zeitraum**, ob **mit dem Zeitraum davor verglichen** wird, was **ein Diamant wert ist** und das monatliche **Goal** des Accounts. Darunter sind sechs Blickwinkel.

| Blickwinkel | Ansichten |
|---|---|
| **Overview** | Overview, Goals, Forecast |
| **Host** | Broadcasts, Scorecard, What to repeat, Length, Best times, Battles, Chat topics |
| **Posts** | Scoreboard, Growth, Best time to post, Post by post, Posts and lives |
| **Gifters** | Over time, Gifters, Gifts, Gift timing, Lifecycle, Win back, Supporters, Thank-you list |
| **Audience** | Funnel, Loyalty, Followers, New followers, Guests, Shared audience, From TikTok Studio |
| **Reports** | Reports (one-page report, PDF, year in review), Hosts side by side, Rival, Income by month |
| **Explore** | Die gespeicherten Lives beliebig aufschneiden (siehe [Explore](#explore-slice-and-dice)) |

Jede Ansicht beantwortet eine Frage und hat dieselbe Form: die Antwort in ein bis zwei Sätzen, die Kennzahlen, ein Diagramm, dann die Tabellen. Tabellen lassen sich sortieren, exportieren und öffnen Details wie alle anderen.

![Analytics-Übersicht](images/dark_analytics_overview.png)

**Summary.** Jeder Blickwinkel öffnet sich mit seiner **Summary**, dem ersten Tab seiner Reihe: die zwei oder drei wichtigsten Antworten dieses Blickwinkels mit ihrer Hauptzahl, ein Diagramm und eine Liste aller Ansichten des Blickwinkels mit dem, was sie sagen. **See more** unter einer Antwort oder **Open** neben einer Ansicht zeigt diese Ansicht vollständig. Die Summary wird im Hintergrund berechnet, die Seite öffnet sich also sofort und sagt das, solange sie arbeitet.

![Eine Summary eines Blickwinkels: die wichtigsten Antworten, ein Diagramm und jede Ansicht des Blickwinkels](images/dark_analytics_summary.png)

**In einem schmalen Fenster** bleiben die Leiste und die Tabs jeweils in einer Zeile. Ein Bedienelement, das nicht passt, wandert in **More** am Ende der Leiste; Tabs, die nicht passen, warten unter **More views**, und Blickwinkel unter **More lenses**. Nichts wird entfernt.

**Der Zeitraum** kann die ganze Zeit sein, die letzten 7, 30 oder 90 Tage, dieser Monat, letzter Monat, dieses Jahr, oder **Custom dates…** für zwei beliebige Daten.

**Host → Broadcasts** ist die Liste der Lives: eine Zeile pro gespeichertem Live mit Datum, Länge, Spitzenzuschauern, Diamanten, Gifter, Kommentaren und ob es eine Aufnahme gibt. Klicken Sie auf eine Zeile für ihren Bericht darunter; drücken Sie den Pfeil am Zeilenende (oder Doppelklick, oder Enter), um das Live mit seinem Replay zu öffnen, und die drei Punkte für sein Menü. Dieselbe Liste wird überall verwendet, wo die App vergangene Lives auflistet.

**Gifters → Over time** ist das Schenken über den Zeitraum, in Tage, Wochen oder Monate geschnitten (für Sie gewählt, oder wählen Sie mit **Steps**): Diamanten, Wert, Geschenke, Gifter und der Top-Gifter jedes Schritts, dann wer über den Zeitraum gegeben hat. Stellen Sie **This account** auf **All accounts together**, um alle Accounts zu addieren. Darunter wird jeder Account, den Sie hinzugefügt haben, nebeneinander gezeigt, Schritt für Schritt und insgesamt, jeweils mit seinem eigenen Diamantenwert.

![Schenken im Zeitverlauf](images/dark_analytics_giving.png)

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

Einige der Ansichten und die Frage, die jede beantwortet:

| Ansicht | Was sie beantwortet |
|---|---|
| Host → Broadcasts | Wie lief ein Live? Bericht, Highlights, Clips, Replay, Highlight-Reel und Exporte. |
| Host → Scorecard | Wie laufen meine Lives insgesamt? Erkenntnisse, acht Kennzahlen mit Veränderung, ein Diagramm Live für Live, jedes Live in einer Tabelle, Zuschauerbindung und die Battle-Bilanz. |
| Host → Best times | Wann laufen meine Lives am besten? Eine Heatmap Woche mal Stunde. |
| Gifters → Gifters | Wer schenkt, und wie ändert sich das? Jeder Gifter mit Segment und Trend, aufsteigend, abwandernd, neue Gifter und wer wiederkommt. |
| Gifters → Gifts | Was bekomme ich? Summen und Wert, Geschenkarten, Größen, Zeitpunkte, Serien und Segmente. |
| Gifters → Supporters | Wer ist da? Alle, die geschenkt oder gechattet haben, mit Notizen und **Gone quiet**. |
| Audience → Followers | Welches Live oder welcher Beitrag brachte Follower, und auf welches folgten Verluste? |
| Audience → Guests | Was passierte, während jeder Gast auf dem Bildschirm war? Welche Hosts teilen ein Publikum? |
| Reports → Rival | Wie schneide ich im Vergleich zu einem anderen Host ab, den ich beobachte? |

![Scorecard](images/dark_scorecard.png)

![Gifters-Board](images/dark_gifters.png)

### Posts: Scoreboard, Wachstum und beste Zeit

Der Blickwinkel **Posts** entsteht aus dem, was die Beitragsprüfung ohnehin speichert: die öffentlichen Aufruf- und Like-Zahlen jedes neueren Beitrags, etwa stündlich festgehalten in seinen ersten 14 Tagen (Settings → Posts → Performance). Es wird nichts zusätzlich abgerufen, und Stories werden nicht gezählt.

| Ansicht | Was sie zeigt |
|---|---|
| **Scoreboard** | Jeder Beitrag mit seinen Aufrufen, Likes und seiner Like-Rate und seinen Aufrufen nach 1 Stunde, 24 Stunden und 7 Tagen. Jeder der drei ist mit **above**, **below** oder **usual** markiert. |
| **Growth** | Ob jeder Beitrag **still growing** oder **finished** ist, wann ein beendeter Beitrag abflachte, wie ein neuer Beitrag gerade im Vergleich zu Ihrem Üblichen abschneidet, und eine Kurve der Aufrufe seit dem Posten für die neuesten Beiträge. |
| **Best time to post** | Wochentag und Stunde des Postens gegen Aufrufe nach 24 Stunden. |

**Kommentare, Shares und Engagement.** Dieselben Messungen halten jetzt auch die Kommentare und Shares jedes Beitrags fest, aus der Auflistung, die die Beitragsprüfung ohnehin abruft. Das Scoreboard zeigt sie in drei Spalten am Ende der Tabelle, **Comments**, **Shares** und **Engagement** (Likes, Kommentare und Shares addiert, geteilt durch Aufrufe, ab 100 Aufrufen), mit einer Karte für jede darüber. Bei einem Beitrag, der nur vor dieser Version gemessen wurde, steht – statt 0.

![Posts-Scoreboard: jeder Beitrag gegen das Übliche des Accounts](images/dark_analytics_scoreboard.png)

Wie man sie liest:

1. **Ihr Übliches** ist der mittlere Wert, im selben Alter, der 20 neuesten anderen Beiträge des Accounts. Ein Beitrag wird nur dann als darüber oder darunter bezeichnet, wenn mindestens 5 andere Beiträge in diesem Alter eine Messung haben; bis dahin zeigt er nur die Zahl. Darüber ist mindestens das 1,25-Fache des Üblichen, darunter höchstens das 0,8-Fache.
2. **Ein Strich (–) heißt unbekannt.** Die Messungen liegen etwa eine Stunde auseinander, also werden „Aufrufe nach 24 Stunden“ zwischen den Messungen auf beiden Seiten berechnet. Wenn keine Messung nah genug liegt, wie bei einem Beitrag, der schon alt war, als Sie den Account hinzugefügt haben, oder einem, der gepostet wurde, während die App geschlossen war, zeigt die App – und rät nicht.
3. **Finished** heißt, dass die Messungen der letzten 24 Stunden weniger als 2 % zu den Aufrufen des Beitrags hinzugefügt haben. Bei weniger als 24 Stunden Messungen ist ein Beitrag **too new to say**.
4. **Bester Tag und beste Stunde** werden nur genannt, wenn mindestens zwei Tage (oder Stunden) je 3 Beiträge haben; sonst sagt die Ansicht „not enough posts yet“. Tag und Stunde sind die Zeit Ihres Computers. Sie zeigt, wann Ihre Beiträge gut liefen, nicht warum.
5. **Like-Rate** sind Likes geteilt durch Aufrufe, gezeigt ab 100 Aufrufen.

Die drei Zahlen (5 Beiträge für ein Übliches, 3 Beiträge für einen Tag oder eine Stunde und das Vielfache darunter) stehen unter Settings → Goals & reports → Analytics.

**Ein Beitrag startet durch.** Wenn ein Beitrag, der zwischen 1 Stunde und 3 Tage alt ist, mindestens 100 Aufrufe hat und mindestens das Dreifache der Aufrufe, die Ihre Beiträge im selben Alter üblicherweise haben, sagt die App es Ihnen einmal für diesen Beitrag, am PC und auf Ihrem Handy, und fügt es zu Activity hinzu. Die Schalter für Pop-up und Handy stehen unter Settings → Notifications → **A post is taking off**. Das Vielfache lässt sich pro Account einstellen. Der Alert braucht eine frische Messung, er kommt also nur, solange die App läuft.

Dieselben drei Ansichten gibt es in der Handy-App unter **Insights**: Posts, Post growth und Best time to post.

### Explore: aufschneiden und würfeln

![Explore: Diamanten nach Wochentag und Tageszeit, als Heatmap](images/dark_insights_explore.png)

**Explore** beantwortet Fragen, die keine feste Ansicht stellt. Wählen Sie, was gezählt wird (Geschenke, Kommentare, Follows, Shares oder Lives), wie es zusammengerechnet wird (Anzahl, Diamanten, Wert, verschiedene Personen, pro Live oder Anteil am Ganzen), was jede Zeile ist und, wenn Sie möchten, was jede Spalte ist. Der Account und der Zeitraum sind die aus der Leiste, wie bei jeder anderen Ansicht.

| Zeilen und Spalten können sein | |
|---|---|
| Zeit | Wochentag, Tageszeit (Vier-Stunden-Bänder), Stunde, Tag, Woche, Monat, das Live, Minuten im Live (in Zehnerschritten) |
| Personen und Geschenke | Person, Gifter-Segment (whale, regular, new…), Geschenk, Geschenkgröße |
| Was los war | Während eines Battles (ja oder nein), Gast auf dem Bildschirm (ja oder nein) |

1. **Zwei Dimensionen erscheinen als Heatmap**: je dunkler die Zelle, desto größer die Zahl, mit Summen am Ende jeder Zeile und Spalte. Eine Dimension erscheint als Balken. **Show as** wechselt jederzeit zur einfachen Tabelle.
2. **Klicken Sie auf eine Zelle, einen Balken, eine Zeile oder eine Spalte**, und **Behind the numbers** listet die Geschenke, Kommentare oder Follows auf, aus denen sie besteht. Doppelklick auf einen spielt diesen Moment in Replay ab; Rechtsklick auf eine Person für ihr Menü.
3. **Filters**: während Battles oder außerhalb, mit Gast oder ohne, Geschenke ab so vielen Diamanten, eine Person, ein Geschenk. **Clear filters** zeigt wieder alles.
4. **Verglichen mit dem Zeitraum davor**: Wenn die Leiste vergleicht, sagt die Zusammenfassung, wie sich die Summe verändert hat, und ein Schnitt nach einer Dimension, die kein Datum ist, bekommt die Spalten **Period before** und **Change**.
5. **Views**: sechs Vorlagen (wann Diamanten eingehen, Geschenke im Verlauf eines Lives, wer in Battles schenkt, Geschenkarten nach Monat, Chat nach Tageszeit, Segmente und Gäste) und die Ansichten, die Sie mit **Save view** speichern. Rechtsklick auf eine eigene zum Umbenennen, Ersetzen oder Löschen. Der gezeigte Schnitt wird beim Schließen der App gemerkt.
6. **Export** speichert die Tabelle des Schnitts als CSV-Datei.

„Stands out“ nennt die größte Zelle, wenn sie mindestens das Anderthalbfache der mittleren Zelle ist; es sagt, wo man hinschauen soll, nicht warum. Ein Fakt ohne Wert für eine Dimension (ein Kommentar hat kein Geschenk) wird unter – aufgeführt. Es werden nur gespeicherte Lives gezählt.

### Thank-you list

**Gifters → Thank-you list** wird nach jedem Live erstellt, für das neueste Live im Zeitraum der Leiste. Sie listet die Top-Schenker und was sie geschickt haben, Leute, die zum ersten Mal geschenkt haben, Unterstützer, die nach dem Verpassen von drei oder mehr Lives zurückkamen, Leute, die in drei oder mehr Lives hintereinander geschenkt haben, neue Follower und Gäste. Drei **Copy**-Buttons legen fertigen Text in die Zwischenablage: einen kurzen für eine Beschreibung, einen längeren für einen angehefteten Kommentar und die @Handles allein.

Die Namen stehen so, wie jeder Zuschauer sie geschrieben hat. „First time“ und „back“ werden an den Lives gemessen, die die App gespeichert hat, nicht an Lives, die sie nicht aufgezeichnet hat. Die App postet nichts: Sie fügen den Text dort ein, wo Sie ihn haben möchten.

### Income by month

**Reports → Income by month** addiert jeden Monat eines Jahres: Lives, Stunden live, Diamanten, ihren geschätzten Wert zu Ihrem Wert eines Diamanten und, wenn **Show take-home money** eingeschaltet ist (Settings → Goals & reports → Take-home), den Anteil der Plattform, die Gebühr der Agentur und was übrig bleibt. Sie zeigt das Jahr, in dem der Zeitraum der Leiste endet. **Save as a spreadsheet (CSV)** und **Save a page to print** schreiben die Tabelle in den Ordner Exports, mit dem Diamantenwert, den Anteilen, der Währung, dem Datum und den Accounts oben angegeben.

Das sind Schätzungen aus den Geschenken, die die App in gespeicherten Lives gesehen hat. Es sind nicht die Auszahlungszahlen von TikTok. Ein Live, das die App nicht aufgezeichnet hat, fehlt, und ein Live, das sie nur teilweise gesehen hat, ist unvollständig: Die letzte Spalte zählt die Lives eines Monats, in denen die App die Verbindung verlor, fünf Minuten oder länger nichts hörte oder vor dem Ende aufhörte. Die App kann nicht erkennen, wann sie einem Live beigetreten ist, nachdem es begonnen hatte.

![Income by month: eine Schätzung aus den Geschenken, die die App gesehen hat](images/dark_analytics_income.png)

### Zahlen aus TikTok Studio

**Audience → From TikTok Studio** zeigt Zahlen, die der Besitzer des Accounts von TikTok heruntergeladen hat, neben dem, was die App selbst gemessen hat. Die App meldet sich dafür nicht bei TikTok an; Sie wählen die heruntergeladene Datei.

1. Öffnen Sie in TikTok Studio (im Web, angemeldet als Besitzer des Accounts) die Analytics-Seiten. Jede hat eine Möglichkeit, ihre Daten für einen Datumsbereich als CSV- oder XLSX-Datei herunterzuladen. TikTok verschiebt diese Buttons von Zeit zu Zeit, suchen Sie also nach **Download data** oder **Export** in der Nähe des Datumsbereichs.
2. Öffnen Sie in TT HostKit Analytics → Audience → From TikTok Studio und drücken Sie **Import from TikTok Studio…**, dann wählen Sie die Datei.
3. Prüfen Sie die Vorschau. Sie listet jede Spalte der Datei mit Beispielen und sagt, welche die App dem Namen nach kannte. Legen Sie fest, was eine unbekannte Spalte ist, behalten Sie sie unter ihrem eigenen Namen oder lassen Sie sie weg. Wenn sich die Daten auf zwei Arten lesen lassen (03/04 als 3. April oder 4. März), wählen Sie aus, welche.
4. Drücken Sie **Import**. Vorher wird nichts gespeichert. Dieselbe Datei erneut zu importieren, ändert nichts; eine neuere Datei ersetzt die Zahlen für die Tage, die sie abdeckt.

Lesen Sie die Vorschau sorgfältig. Die App wurde ohne eine Probe von TikToks eigenen Dateien geschrieben, die Spaltennamen, die sie kennt, sind also beste Vermutungen, und TikTok kann sie in Ihrer Sprache anders nennen oder ändern. Darum wird nichts gespeichert, bevor Sie jede Spalte gesehen haben.

Dateien mit einer Zeile pro Tag funktionieren am besten. Die App liest die Datei auf Ihrem Computer und sendet sie nirgendwohin, berechnet nie Formeln darin und weist Dateien zurück, die viel zu groß oder keine einfache Tabelle sind. Importierte Zahlen sind immer als Zahlen markiert, die Sie von TikTok importiert haben: Die App hat sie nicht gemessen und kann sie nicht prüfen. **Remove imported numbers…** nimmt sie für diesen Account wieder heraus und berührt sonst nichts.

Die Thank-you list, Income by month und die Studio-Zahlen gibt es auch in der Handy-App unter **Insights** (eine Datei importiert man am PC).

### Gifter-Profil
![Gifter-Profil](images/dark_gifter_profile.png)

Klicken Sie mit rechts auf einen Gifter und wählen Sie **Gifter profile**. Ein Fenster zeigt das Schenken eines Zuschauers an einen Host: Segment, Trend, Diamanten, Wert, Rang und Anteil, Lives, in denen er geschenkt hat, größtes Geschenk, wann im Live er üblicherweise schenkt, Schenken während Battles oder mit einem Gast auf dem Bildschirm, Lieblingsgeschenke und eine Tabelle Live für Live. Wechseln Sie zwischen **All time**, 90, 30 oder 7 Tagen und **One live**; in einem Live sehen Sie jedes Geschenk mit einem Sprung zu diesem Moment.

### Bei einer Sendung
Wählen Sie ein Live unter Host → Broadcasts:

1. **Replay** spielt die Aufnahme mit Chat und Geschenken ab.
2. **Highlight reel** schneidet die besten Momente zu einem Hochformat-Video zusammen. Das Live muss aufgezeichnet worden sein.
3. **Clip**, neben jedem Highlight, schneidet diesen Moment mit ffmpeg heraus.
4. **Export** liefert den Bericht zum Senden an den Host, den Sendungsbericht (HTML), die Kapitelliste, die Marker-CSV, die DaVinci-Resolve-EDL, Chat-Untertitel (SRT) und die Chat-CSV sowie die Share-Karten.

### Buttons oben in Analytics
1. **Weekly digest** erstellt jetzt die einseitige Zusammenfassung dieser Woche. Sie wird auch an dem Tag und zu der Zeit erstellt, die unter Settings → Weekly digest stehen.
2. **Co-pilot** öffnet den Co-Pilot, der als Nächstes beschrieben wird.

## Der Live-Co-Pilot und Werkzeuge für ein Live

Der Co-Pilot ist ein kleines Fenster, das immer im Vordergrund bleibt, für Ihr eigenes Live: unbeantwortete Fragen, Unterstützer, die zurück sind, Leute, die neu im Chat sind, Alerts und Ihr Ziel. Öffnen Sie ihn mit **Co-pilot** in Analytics oder dem Auge-Button im Live-Viewer. Er kann sich von selbst öffnen, wenn Ihr eigener Account live geht (Settings → Live co-pilot).

Eines gilt für alles hier: **Die App liest ein Live nur. Sie kann nicht im Chat schreiben.** Regeln und Ergebnisse sagen Sie selbst laut an.

Der Menü-Button oben wählt, welche Bereiche gezeigt werden; ein leerer Bereich sagt, was darin erscheinen wird. Das Fenster hat drei Tabs: **Chat**, **Giveaway** und **Poll**.

![Der Co-Pilot mit seinen Tabs Giveaway und Poll und dem Lautsprecher-Button](images/copilot_tools.png)

### Before you go live

Öffnen Sie es über **Before you go live** auf der Live-Seite eines Accounts oder über das Menü des Co-Piloten.

1. **Checklist.** Ihre eigene Liste zum Abhaken, bevor Sie beginnen. Die Häkchen werden gelöscht, wenn das Live vorbei ist.
2. **Weekly plan.** Ihre Live-Termine für die Woche. Vor jedem Termin bekommen Sie einen Alert, 15 Minuten vorher, wenn Sie **Remind me** nicht ändern, als Pop-up am PC und, wenn Handy-Alerts an sind, auf Ihrem Handy. Der Plan sagt, ob der letzte Termin stattgefunden hat.
3. **Suggested time.** Sobald drei Lives gespeichert sind, wird aus Ihren Best times eine Zeit vorgeschlagen.

Was es nicht tut: Es startet kein Live und postet nichts, und eine Erinnerung kommt nur, solange die App läuft. „No live was seen“ heißt, dass die App keines bemerkt hat; ein Live, das sie nicht gesehen hat, wird nicht gezählt.

### Sprach- und Tonalarme

Klicken Sie im Co-Piloten auf den **Lautsprecher**-Button. Solange der Co-Pilot für ein Live offen ist, kann der PC ein Geschenk ab einer von Ihnen gewählten Größe ansagen („Maya sent a Lion“), das Eintreffen eines Top-Unterstützers und, wenn Sie sie einschalten, neue Follower und Fragen. Jedes Ereignis kann stattdessen ein kurzer Ton sein. Die Einstellungen stehen auch unter Settings → Live helpers → Voice alerts.

1. Zeilen überlappen sich nie. In einem Geschenke-Sturm werden die ältesten wartenden Zeilen verworfen, und eine Zeile, die zu lange gewartet hat, wird übersprungen.
2. Der Lautsprecher-Button schaltet sofort stumm.
3. Namen werden so vorgelesen, wie der Zuschauer sie geschrieben hat, ohne Emoji. Personen, die Sie gelöscht haben, werden nie genannt.

Was es nicht tut: Es funktioniert nur, solange der Co-Pilot für dieses Live offen ist, und es ist nur an Ihrem PC zu hören; nichts wird an das Live gesendet. Wenn Ihr Stream den Ton des PCs aufnimmt, hören ihn auch Ihre Zuschauer. Ein PC ohne installierte Stimme spielt stattdessen die kurzen Töne.

### Giveaway

Legen Sie im Tab **Giveaway** fest, wer teilnimmt: Leute, die ein Stichwort getippt, ein Geschenk geschickt (jeder Größe oder ab einer Zahl von Diamanten) oder während des Lives gefolgt sind. Wählen Sie einen Eintrag pro Person oder einen pro Aktion, wie viele Gewinner es gibt und ob frühere Gewinner ausgeschlossen werden. Der Tab zeigt, wie viele Leute dabei sind. **Draw** zieht mit der sicheren Zufallsquelle des Computers.

Jede Ziehung und jede erneute Ziehung wird im **draw log** auf diesem PC mit ihrer Regel und der Zahl der Teilnehmer aufbewahrt; eine erneute Ziehung ist als solche markiert. **Copy proof** liefert die Zeit, die Regel, wie viele teilgenommen haben und den Gewinner, zum Einfügen an einer Stelle, wo Ihre Zuschauer es sehen können.

Was es nicht tut: Es gibt den Gewinner nicht bekannt und kontaktiert ihn nicht, und es zählt nur, was die App im Chat gesehen hat, solange sie verbunden war.

### Poll

Schreiben Sie im Tab **Poll** zwei bis acht Optionen, legen Sie fest, wie lange sie läuft, drücken Sie **Start poll** und lesen Sie die gezeigte Zeile vor. Zuschauer stimmen ab, indem sie die Nummer oder das Wort einer Option tippen. Eine Stimme pro Person wird gezählt, die erste oder die letzte, wie Sie wählen. Eine Zeile, die zwei Optionen nennt, wird ignoriert.

Was es nicht tut: Die App kann die Umfrage nicht im Chat posten, und sie zählt nur Kommentare, die eintreffen, während der Co-Pilot mit laufender Umfrage offen ist.

### Umfrage und Gewinner in Ihrem Stream

Mit eingeschalteten Overlays (Settings → Live helpers → **Overlays for OBS**) sind `/poll` und `/winner` Browserquellen-Seiten für die laufende Umfrage und den Namen des Gewinners, neben dem Zielbalken, der Rangliste und den letzten Geschenken. Sie erscheinen erst, nachdem Sie **Show on overlay** gedrückt haben. Overlays werden nur auf diesem PC ausgeliefert.

## Search
![Search](images/dark_search.png)

Finden Sie jeden Kommentar, jedes Geschenk, jeden Follow, jeden Gast oder jedes Battle in jedem gespeicherten Live.

1. Tippen Sie Wörter: Jedes Wort muss in der Nachricht, im Geschenknamen oder im Namen der Person vorkommen.
2. Engen Sie nach Art, Account, Zeitraum, Person (**From**) und Geschenkgröße ein.
3. Die Zusammenfassungszeile zählt Ergebnisse, Personen, Lives und Diamanten.
4. Öffnen Sie ein Ergebnis (der Pfeil oder Doppelklick), um genau diesen Moment abzuspielen. Die drei Punkte bieten das Menü der Person oder **Only this person**.
5. **Export CSV** speichert die Ergebnisse.

## Aufnehmen und teilen

**Capture** unten in der Seitenleiste öffnet das Capture-Menü. Seine Tastenkürzel funktionieren in jedem Fenster der App.

| Was Sie tun wollen | Wie | Ergebnis |
|---|---|---|
| Screenshot | **Ctrl+Shift+S** | PNG des vorderen Fensters, in die Zwischenablage kopiert |
| Aufnahme | **Ctrl+Shift+R** zum Starten und Stoppen | MP4 mit dem Ton des PCs |
| Die letzten 30 Sekunden speichern | **Ctrl+Shift+L** | Ein Clip, geschnitten aus der laufenden Live-Aufnahme |
| Präsentationsmodus | **Ctrl+Shift+P**, **Esc** zum Verlassen | Keine Seitenleiste, größerer Text, ein 9:16-Fenster |
| Ein Bereich | Rechtsklick auf ein Board → **Save as image** oder **Record this** | Nur dieses Board |

Aufnahmen werden unter `Screenshots/<account>` im Datenordner gespeichert; Clips unter `Clips/<account>`.

![Präsentationsmodus](images/dark_presentation.png)

**Share-Karten.** Analytics → Host → Broadcasts → **Export** → **Share card** erstellt ein Bild aus den Zahlen des Lives: Top-Gifter mit ihren Profilbildern, ein Battle-Ergebnis, einen Meilenstein oder den Live-Rückblick. **Animated card** erstellt ein kurzes Video vom Rennen der Rangliste, dem Hochzählen der Diamanten oder dem Battle-Stand. **End-of-live pack** legt die Rückblickkarte, die Top-Gifter-Karte, die Beschreibungen und das Highlight-Reel in einen Ordner. Jede Karte öffnet sich in einer Vorschau und wird mit einer vorformulierten Beschreibung in die Zwischenablage kopiert.

<table>
<tr>
<td width="34%"><img src="images/card_gifters.png" alt="Top gifters card"></td>
<td width="34%"><img src="images/card_safe_zones.png" alt="The same card with the TikTok safe-zone guide"></td>
<td><img src="images/card_recap_square.png" alt="Live recap card, square"><br><img src="images/card_battle_wide.png" alt="Battle result card, wide"></td>
</tr>
</table>

**Brand kit.** Settings → Capture: zwei Markenfarben, Ihr Credit und Hashtags, für die ganze App oder pro Account. Die Größen sind 9:16, 1:1 und 16:9.

**Safe-zone guide.** Zeigt, wo die Buttons und die Beschreibung von TikTok sitzen. Er wird nur in Vorschauen und im Präsentationsmodus gezeichnet, nie in einer gespeicherten Datei.

## Settings
![Settings](images/dark_settings_notifications.png)

Jeder Timer und Schalter, gespeichert, sobald Sie ihn ändern. Jeder hat eine Erklärung in einer Zeile, und das Suchfeld oben findet eine Einstellung nach ihrem Namen. Die Bereiche sind Essentials, General, Monitoring, Live, Guests & audience, Followers & following, Insights & clips, Goals & reports, Live helpers, Live co-pilot, Weekly digest, Posts, Notifications, Phone app, Capture, TikTok account, Network, Storage und Updates. Siehe die [Einstellungsreferenz](settings.md).

### Essentials und Advanced

Der erste Eintrag, **Essentials**, zeigt die zwei Dutzend Einstellungen, die die meisten brauchen, auf einer Seite. In jedem anderen Bereich stehen diese zuerst, und der Rest sitzt unter **Advanced: N more settings**, das sich mit einem Klick öffnet und so bleibt, wie Sie es verlassen haben. **Show all advanced** neben dem Suchfeld öffnet sie überall. Die Suche sieht immer alle Einstellungen an, sagt, wie viele sie gefunden hat, und öffnet alles, was passt.

![Settings: die Seite Essentials](images/dark_settings_essentials.png)

### Show these areas

Unter Essentials und in General. Es blendet die Teile der App aus, die Sie nicht benutzen: Browse, Analytics, Search, Activity, Recordings und den Live-Co-Piloten. Eine ausgeblendete Seite verlässt das Menü, und ihr Ctrl+Zahl tut nichts. Nichts wird gelöscht; schalten Sie es jederzeit wieder ein. Settings und About werden immer gezeigt.

### Einrichtung beim ersten Start

Wenn die App zum ersten Mal ohne Accounts startet, bieten vier kurze Schritte an, einen Account hinzuzufügen, zu wählen, was aufgezeichnet wird, Alerts und ruhige Zeiten festzulegen und die Handy-App einzuschalten. Der erste Schritt hat die Liste Language ganz oben. Jeder Schritt lässt sich überspringen, und jede Wahl ist eine gewöhnliche Einstellung. **Run setup again** unten in Essentials öffnet sie jederzeit.

### Sprache

Die App gibt es in 26 Sprachen: English, Gujarati und Nepali, dann Arabic, Bengali, Chinese (Simplified), Chinese (Traditional), Dutch, Filipino, French, German, Hindi, Indonesian, Italian, Japanese, Korean, Malay, Polish, Portuguese, Russian, Spanish, Thai, Turkish, Ukrainian, Urdu und Vietnamese. Bis Sie wählen, nutzt sie die Sprache Ihres PCs, wenn sie sie hat, und sonst Englisch.

![Settings, General: die Liste Language mit dem Button English daneben](images/dark_settings_language.png)

![Das Dashboard auf Gujarati](images/dark_dashboard_gujarati.png)

![Das Dashboard auf Arabisch, von rechts nach links gesetzt](images/dark_dashboard_arabic.png)

In diesen beiden Bildern sind die Activity-Zeilen noch auf Englisch: Sie wurden gespeichert, bevor die Sprache geändert wurde, und gespeicherte Zeilen behalten die Sprache, in der sie geschrieben wurden.

Es gibt drei Stellen zum Wählen:

1. **Settings → General → Language**, die erste Einstellung auf dieser Seite. Sie ist auch in Essentials.
2. Der erste Bildschirm der Einrichtung beim ersten Start.
3. Das Menü des Tray-Symbols → **Language**. In einer anderen Sprache zeigt der Eintrag sein eigenes Wort und „Language“ zusammen, und English steht mit einem Globus an erster Stelle der Liste.

Jede Sprache wird in ihrer eigenen Schrift mit ihrem englischen Namen aufgeführt. Die App wechselt sofort, ohne Neustart: das Menü, jede Seite, das Tray und die Alerts. Ein Fenster, das schon für sich offen ist (ein Replay, der Co-Pilot, der Live-Viewer), behält seinen Text, bis Sie es neu öffnen.

**Der Button English.** Neben der Liste ist ein Button mit der Aufschrift **English**. Er ist in Englisch geschrieben, egal in welcher Sprache die App ist, damit auch jemand, der den Bildschirm nicht lesen kann, ihn findet. Ein Klick schaltet die App zurück auf Englisch.

Was der Sprache folgt:

- **Rechts nach links.** In Arabisch und Urdu wird das ganze Fenster von rechts nach links aufgebaut. Diagramme, die Replay-Zeitleiste und das Video behalten ihre Richtung, weil die Zeit in beiden gleich verläuft.
- **Daten, Zahlen und Mehrzahlen.** Monats- und Tagesnamen, die Reihenfolge eines Datums, wie Ziffern gruppiert werden, und Formen wie „1 gift“ und „5 gifts“. Die Ziffern sind immer 0 bis 9.
- **Die Handy-App.** Sie folgt dem PC. Auf einem Handy wählt **More → Language** eine andere, nur für dieses Handy.
- **Was Sie senden.** Ein Bericht, eine Share-Karte, eine exportierte Liste und ein Alert an Discord oder Telegram werden in der Sprache geschrieben, in der die App in diesem Moment ist. Dateinamen und die Daten in einer CSV-Datei behalten in jeder Sprache eine Form, damit sie überall sortiert und geöffnet werden können.
- **Listen, die Sie tippen.** In Add accounts, bei Chat-Stichwörtern und in den Listeneinstellungen des Co-Piloten und von Analytics trennt das Komma einer japanischen, chinesischen, arabischen oder Urdu-Tastatur Einträge wie das gewöhnliche Komma.

Was es nicht tut:

- **Die Übersetzungen wurden maschinell erstellt.** Noch kein Muttersprachler hat sie durchgelesen, daher wird manche Formulierung steif oder falsch sein. Um eine zu korrigieren, siehe [Die App in anderen Sprachen](translating.md#8-translating-a-language) oder [eröffnen Sie ein Issue](https://github.com/tthostkit/tthostkit/issues).
- **Die Website und diese Hilfe gibt es nur auf Englisch**, ebenso das Installationsprogramm und die Installationszeilen.
- **Chat, Namen, Geschenknamen und Live-Titel werden so gezeigt, wie TikTok sie sendet.** Die App übersetzt nicht, was Leute geschrieben haben, und Ihre eigenen Notizen bleiben so, wie Sie sie getippt haben.
- **Einige der eigenen Buttons des Systems** (Yes, No, Cancel) bleiben auf Englisch.
- **Getippte Stichwörter bleiben Englisch.** Wo eine Einstellung Sie bittet, ein Stichwort aus einer gezeigten Liste zu tippen, tippen Sie das gezeigte englische Wort.
- **Alte Einträge behalten ihre Sprache.** Ein Alert in Activity, das draw log eines Giveaways und die Checkliste eines Plans bleiben in der Sprache, in der sie erstellt wurden.

### Auf einen anderen PC umziehen

**Settings → Storage → Move to another PC.** Es kopiert Ihre Daten einmal; es hält zwei PCs danach nicht im Gleichstand.

1. Drücken Sie auf dem alten PC **Make a file to take to another PC**. Die Datenbank, Ihre Einstellungen und die Bilder der beobachteten Accounts sind immer dabei. Setzen Sie ein Häkchen bei dem, was Sie sonst noch möchten: Chat und Geschenke der Lives (nötig für Replay, Search und Analytics vergangener Lives), gespeicherte Beiträge, Aufnahmen. Jedes zeigt vor dem Start seine Größe, und der freie Platz auf dem gewählten Laufwerk wird geprüft.
2. Kopieren Sie die Datei auf den neuen PC und drücken Sie dort **Import a file from another PC**. Sie sehen, was in der Datei ist, neben dem, was auf diesem PC ist, bevor sich etwas ändert.
3. Starten Sie TT HostKit neu, wenn es danach fragt. Die importierten Listen nehmen bei diesem Neustart ihren Platz ein.

Der Import **ersetzt** die Accounts, Lives, Beiträge, Activity und Personen auf diesem PC durch die aus der Datei. Zwei Bestände lassen sich nicht zusammenführen. Eine Kopie der früheren Datenbank bleibt im Ordner Backups des Datenordners. Aufnahmen, Chat-Dateien und Beiträge, die schon auf diesem PC sind, werden nie gelöscht oder überschrieben.

Was nicht in der Datei ist: die Einstellungen der Handy-App, Ihr Kopplungsschlüssel und die Liste der Leute, die sich verbinden können (schalten Sie die Handy-App ein und koppeln Sie erneut; ein Import behält die Kopplungen und die Liste des PCs, auf dem er läuft), die Ordner, der Proxy und der ffmpeg-Pfad des alten PCs und, wenn Sie nicht **Include my alert keys** ankreuzen, Ihr ntfy-Topic und -Token, Ihr Discord-Webhook-Link und Ihr Telegram-Bot-Token und die Chat-ID.

Halten Sie die Datei privat. Sie ist eine gewöhnliche Zip-Datei ohne Passwort. Sie enthält den Chat, die Namen und die Geschenke anderer Personen aus Ihren Lives und Ihre Notizen über Zuschauer. Löschen Sie sie, sobald der Umzug erledigt ist.

## Die Handy-App

**Settings → Phone app** schaltet ein TT HostKit in Handy-Größe ein, das Ihr eigener PC an Handys in Ihrem Heimnetzwerk ausliefert. Scannen Sie den Code auf dieser Seite mit der Kamera eines Handys, um es zu koppeln. Das Handy zeigt dieselben Startabschnitte wie das Dashboard, wer live ist, jedes gespeicherte Live mit seiner Aufnahme und seinem Chat, Gifter und Analytics und kann (wenn **Let the phone make changes** an ist) pausieren, jetzt prüfen, aufnehmen, einen Moment markieren und einen Account hinzufügen. Es kann nie etwas löschen. Die Handy-App ist in der Sprache des PCs; **More → Language** auf einem Handy wählt eine andere, nur für dieses Handy. **New key** ändert nur Ihren eigenen Code: Damit gekoppelte Handys scannen den neuen, und Leute, die Sie hinzugefügt haben, behalten ihre eigenen Links.

Wenn andere Leute bei Ihren Lives helfen, geben Sie jedem unter **People who can connect** einen eigenen Link, mit vollem Zugriff oder nur zum Ansehen. Kopplung, Zugriff, Notizen, Sicherheit und Lösungen stehen in [TT HostKit auf Ihrem Handy](phone.md).

## Im Team arbeiten

Vier Dinge lassen andere Leute Ihren Lives folgen, ohne an Ihrem PC zu sitzen. Jedes ist aus, bis Sie es einschalten.

| Was | Wo | Wer sieht was |
|---|---|---|
| Ein Handy-App-Link für jeden Helfer | Settings → Phone app → **People who can connect** | Alle Gekoppelten sehen, was die App gespeichert hat: Lives, Chat, Geschenke, Unterstützer, Aufnahmen, Analytics. **View only** begrenzt, was eine Person ändern kann, nicht, was sie sehen kann. Nur im Heimnetzwerk. |
| Gemeinsame Notizen | Die Overview eines Accounts (Übergabenotiz); die Seite eines Unterstützers (Notiz über einen Zuschauer) | Übergabenotizen: alle Gekoppelten. Notizen über Zuschauer: niemand am Handy, bis Sie **Show notes about viewers in the phone app** einschalten. |
| Alerts an Discord oder Telegram | Settings → Notifications → **Alerts for a team** | Alle in diesem Kanal oder Chat lesen den Text der Alerts, die Sie gewählt haben. |
| Ein Bericht über ein Live | **Report** bei einem vergangenen Live | Wem auch immer Sie die Datei oder den Text senden. |

Die vollständige Darstellung, wer was sehen kann, und gute Praxis für ein Team stehen unter [Datenschutz, wenn ein Team es nutzt](phone.md#part-3-privacy-when-a-team-uses-it).

### Alerts an Discord oder Telegram eines Teams

**Settings → Notifications → Alerts for a team** sendet die Alerts, die Sie wählen, an einen Discord-Kanal oder einen Telegram-Chat, damit ein Support-Team sie sieht, ohne an diesem PC zu sitzen. Sie brauchen Ihren eigenen Discord-Webhook oder Ihren eigenen Telegram-Bot; die App bringt keines von beiden mit.

- **Discord:** Öffnen Sie in den Einstellungen des Kanals Integrations → Webhooks → New Webhook → Copy Webhook URL und fügen Sie den Link ein.
- **Telegram:** Erstellen Sie einen Bot mit @BotFather, fügen Sie den Bot Ihrer Gruppe hinzu und fügen Sie das Token des Bots und die Chat-ID der Gruppe ein.

Schalten Sie den Kanal ein und drücken Sie **Send a test message**. Welche Alerts dorthin gehen, wird pro Alert in der Tabelle **Events** gewählt (unter Advanced auf derselben Seite), in den Spalten Discord und Telegram. Zu Beginn sind diese angekreuzt: ging live, Live beendet, ein Beitrag startet durch, Aufnahme beendet, wiederholte Fehler und der Digest nach einem Live. Do not disturb, ruhige Zeiten und der Schalter „Alerts on“ eines Accounts gelten auch hierfür.

Was gesendet wird und an wen: der Text jedes Alerts, den Sie angekreuzt haben (der Account, was passiert ist und bei manchen Alerts der Name eines Zuschauers oder Worte aus dem Chat) und ein Link, wenn der Alert einen hat. Keine Bilder und keine Dateien. Es geht an Discord oder Telegram, und alle in diesem Kanal oder Chat können es lesen. Nichts wird gesendet, bevor Sie einen Kanal einschalten.

Der Webhook-Link und das Bot-Token funktionieren wie Passwörter. Sie werden in der Einstellungsdatei auf diesem PC gespeichert, verdeckt eingetippt und nie ins Log geschrieben. Wenn eines davon durchsickert, löschen Sie den Webhook in Discord oder widerrufen Sie das Token bei @BotFather und fügen Sie ein neues ein.

## About und Logs
**About** hat die Version, **Check for updates**, **Update download tools**, **Open data folder**, **Manage data**, **Settings**, **Website**, **Test with TikTok**, die Versionen der Werkzeuge und jeden Dateipfad.

**Logs** erreichen Sie über About: **Open logs** zeigt, was die App gerade tut, mit einem Stufenfilter, und **Open log folder** öffnet die Dateien. **Ctrl+Shift+G** öffnet Logs von überall.

Updates werden geprüft, bevor sie installiert werden: Die Prüfsummenliste der Version muss mit dem Schlüssel des Projekts signiert sein, und der Download muss zur Liste passen. Siehe [Updating](updating.md).

In der Kopie aus dem Microsoft Store sagt About **Updates come from the Microsoft Store** anstelle der Update-Buttons: Der Store aktualisiert die App und die Download-Werkzeuge. Siehe [die FAQ](faq.md#i-installed-it-from-the-microsoft-store-how-is-it-updated).

## Datenverwaltung
![Manage data](images/dark_manage_data.png)

About → **Manage data**. Es zeigt, was für zwölf Arten von Daten gespeichert ist: Aufnahmen, gespeicherte Beiträge, Chat und Geschenke der Lives, Clips, Exporte, Activity-Einträge, Follower-Verlauf, Beitragsmessungen, nicht mehr gelistete Follower, gemerkte Zuschauer, temporäre Dateien und Logs.

1. Setzen Sie bei einer Art ein Häkchen und sagen Sie, wie alt sie werden darf. Für Aufnahmen gibt es eine Größenbegrenzung.
2. **Would be removed** zeigt genau, was die Regeln auswählen, für alle Accounts oder einen.
3. **Clean up now** führt sie aus. Dateien gehen in den Papierkorb; temporäre Dateien, Logs und Datenbankeinträge werden endgültig gelöscht.
4. **Automatic clean-up** führt Ihre gespeicherten Regeln einige Male am Tag aus. Es ist aus, bis Sie es einschalten.

Dateien, die gerade geschrieben werden, werden nie angefasst.

**Keep for ever.** Markieren Sie eine Aufnahme auf der Seite Recordings mit **Keep for ever**. Keine Bereinigung entfernt sie, den Chat und die Geschenke ihres Lives oder ein daraus gemachtes Bild; die Vorschau sagt, wie viele behalten wurden. Behaltene Aufnahmen zählen auch nicht zur Größenbegrenzung, ein behaltener drängt also nie einen anderen hinaus. Wenn die Liste der behaltenen Aufnahmen nicht gelesen oder ein Ordner nicht bis zum Ende gelesen werden kann, entfernt die Bereinigung diesmal nichts daraus.

**Eine Person löschen.** Wenn ein Zuschauer Sie bittet, zu entfernen, was die App über ihn gespeichert hat, klicken Sie ihn mit rechts an → **Erase this person's data…**. Das Fenster zählt, was vorhanden ist, und löscht es dann endgültig aus der Datenbank, ihren täglichen Kopien, den Kopien, die ein Import von einem anderen PC in Backups hinterlassen hat, und den Chat-Protokollen und lässt die Zeilen aller anderen, wie sie waren. Was sie nicht löschen kann und wie die Liste „nicht speichern“ funktioniert, steht in der [FAQ](faq.md#a-viewer-asked-me-to-remove-their-data-how-do-i-do-that).

## Tray-Symbol
Das Symbol ändert sich mit dem Zustand:

| Zustand | Abzeichen |
|---|---|
| Jemand ist live | roter Punkt |
| Aufnahme läuft | roter Punkt mit weißer Mitte |
| Pausiert | gelb |
| Offline (TikTok nicht erreichbar) | grau |
| Nicht stören | violett |

Rechtsklick darauf für **Open TT HostKit**, **Live now**, **Recent posts**, **Check all now**, **Pause monitoring**, **Do not disturb**, **Open downloads**, **Settings**, **Language** und **Quit**. Ein Klick auf das Symbol zeigt oder verbirgt das Fenster.

**Language** öffnet die Liste der Sprachen, mit der benutzten abgehakt und English an erster Stelle. Es ist der schnellste Weg zurück, wenn die App in einer Sprache ist, die Sie nicht lesen können: siehe [Sprache](#language).

Standardmäßig beendet das Schließen des Fensters die App. Damit sie im Tray weiterläuft, schalten Sie Settings → General → **Close button hides to tray** ein.

## Tastenkürzel
| Tasten | Aktion |
|---|---|
| `Ctrl+K` | Zu jedem Account, Zuschauer, Follower, jeder Seite oder Aktion springen |
| `Ctrl+1` … `Ctrl+9` | Das Menü von oben: Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings |
| `Ctrl+0` | About |
| `Ctrl+Shift+G` | Logs |
| `F5` | Alle Accounts jetzt prüfen |
| `Ctrl+M` | Diesen Moment in einem Live markieren |
| `Enter` | Die gewählte Zeile öffnen |
| `Del` | Auf der Seite Recordings: die gewählte Aufnahme löschen |
| `Space`, `Left`, `Right` | In Replay: abspielen oder pausieren, 10 Sekunden zurück oder vor |
| `Ctrl+Shift+S`, `R`, `L`, `P` | Screenshot, Aufnahme, die letzten 30 Sekunden speichern, Präsentationsmodus |
| `Ctrl+W` | Das Fenster ausblenden |
| `Esc` | Ein Replay- oder Profilfenster schließen |

Die Nummer einer Seite, die Sie ausgeblendet haben, tut nichts; die anderen Nummern bleiben, wie sie sind.

## Bei TikTok anmelden (optional)

Alles funktioniert ohne Anmeldung. Wenn Browse zeigen soll, was Ihr eigener Account sehen kann, gehen Sie zu **Settings → TikTok account** und drücken Sie **Sign in to TikTok**. Sie melden sich auf der eigenen Seite von TikTok an; TT HostKit sieht Ihr Passwort nie. **Sign out** vergisst die Sitzung. **Use my sign-in for checks** lässt Downloads und Prüfungen Ihre Sitzung verwenden; es ist standardmäßig aus.

## Was die Zahlen abdecken und was nicht

1. **Nur was die App gesehen hat.** Alles stammt aus Lives, mit denen die App verbunden war. Alles vor ihrem Beitritt oder während sie getrennt war, fehlt.
2. **Einnahmen sind Schätzungen:** Diamanten mal dem Wert, den Sie festlegen. Die Auszahlung von TikTok ist anders. Income by month und der Auszahlungsbetrag sind dieselbe Schätzung, addiert.
3. **Stille Zuschauer** kann kein Werkzeug auflisten. Die App sieht Leute, die TikTok meldet: die chatten, schenken, liken, folgen, teilen, beitreten oder eingestuft werden.
4. **Follower-Listen sind bei großen Accounts unvollständig.** TikTok gibt von einer großen Liste nur einen Teil heraus, daher wird niemand als „no longer listed“ markiert, außer fast die ganze Liste kam zurück.
5. **Ältere Lives enthalten weniger.** Battle-Stände werden ab 1.4.0 gespeichert; Punkte bei mehreren Gästen, das Ranking von TikTok, Shares, Likes pro Person und Leute, die nur zugesehen haben, ab 1.5.0.
6. **Die Prüfungen laufen nach einem Timer,** ein Alert kann also ein bis zwei Minuten nach einem Ereignis eintreffen.
7. **Zahlen, die Sie aus TikTok Studio importiert haben,** sind die von TikTok, nicht die der App. Sie sind als importiert markiert und werden nicht geprüft.

## Daten anderer Personen

Die App speichert, was andere Leute in öffentlichen Lives getan haben: ihre Namen, Kommentare und Geschenke und Aufnahmen, in denen sie erscheinen. Es bleibt auf Ihrem PC, wenn Sie es nicht irgendwohin senden. Einiges ist wissenswert:

1. **Aufnahmen anderer Personen liegen in Ihrer Verantwortung.** Ob Sie das Live eines anderen aufzeichnen, behalten oder posten dürfen, hängt vom Gesetz an Ihrem Ort und von seinen Rechten ab. Fragen Sie, bevor Sie das Live einer anderen Person posten, und löschen Sie eine Aufnahme, wenn sie darum bittet.
2. **Ein Zuschauer kann darum bitten, entfernt zu werden.** **Erase this person's data…** löscht, was die App über ihn gespeichert hat. Es kann ihn nicht aus einer Aufnahme, einem Clip, einem Screenshot oder einer Datei nehmen, die Sie schon exportiert haben; löschen Sie diese Dateien, wenn sie ihn zeigen.
3. **Was Sie teilen, trägt ihre Namen.** Ein Bericht über ein Live, eine Thank-you list, ein Alert an Discord oder Telegram und eine Datei zum Umzug auf einen anderen PC enthalten alle die Namen von Zuschauern, und manche ihre Worte. Senden Sie sie nur an Leute, die das sehen sollen.
4. **Helfer sehen, was Sie sehen.** Alle, die Sie mit der Handy-App koppeln, können den gespeicherten Chat, die Geschenke und die Unterstützer lesen. Siehe [Datenschutz, wenn ein Team es nutzt](phone.md#part-3-privacy-when-a-team-uses-it).
