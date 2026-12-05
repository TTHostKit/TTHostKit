# Richtlinie zur Code-Signierung

**Status: Das Installationsprogramm ist für Windows noch nicht signiert.** TT HostKit bereitet den Antrag bei der
SignPath Foundation auf kostenlose Code-Signierung für Open-Source-Projekte vor. Bis dieser angenommen ist, ist
`TTHostKit-Setup.exe` unsigniert, Windows zeigt seine Warnung „Der PC wurde durch Windows geschützt“ an, und
jede Version veröffentlicht SHA-256-Prüfsummen, damit ein Download geprüft werden kann.

**Die Kopie aus dem Microsoft Store ist signiert.** Ab Version 2.2.4 baut jede Version aus demselben Quellcode auch ein Microsoft-Store-Paket (MSIX). Der Store signiert dieses Paket, deshalb öffnet sich eine aus dem Store installierte Kopie ohne die Warnung. Das Installationsprogramm auf GitHub ist unverändert und weiterhin unsigniert.

Unabhängig davon prüft die App ab Version 2.2.0 ihre eigenen Updates: Die Prüfsummenliste der Version
ist mit einem Schlüssel signiert, der zu diesem Projekt gehört, und die App lehnt ein Update ab, dessen Liste nicht
damit signiert ist. Das ist kein Code-Signing-Zertifikat von Windows und beseitigt die Warnung nicht.
Siehe [Der eigene Update-Schlüssel des Projekts](#the-projects-own-update-key).

Sobald das Projekt angenommen ist, tragen die Versionen diese Angabe:

> Free code signing provided by SignPath.io, certificate by SignPath Foundation

Das Zertifikat gehört der SignPath Foundation, deshalb zeigt Windows **SignPath Foundation**
als Herausgeber des Installationsprogramms an.

## Was signiert wird

Nur `TTHostKit-Setup.exe`, das Installationsprogramm, gebaut aus dem Quellcode in
[tthostkit/tthostkit](https://github.com/tthostkit/tthostkit). Es enthält nur die eigenen
Dateien dieses Projekts und nichts von anderen; die vollständige Liste steht in den
[Hinweisen zu Drittanbieter-Software](https://github.com/tthostkit/tthostkit/blob/main/THIRD-PARTY-NOTICES.md).

## Der eigene Update-Schlüssel des Projekts

`SHA256SUMS.txt`, die Prüfsummenliste für die Windows-Dateien einer Version, wird beim Build
mit einem Ed25519-Schlüssel signiert. Die Signatur wird daneben als `SHA256SUMS.txt.sig` veröffentlicht. Die private
Hälfte ist ein Geheimnis des GitHub-Repositorys und wird nur vom Build benutzt; die öffentliche Hälfte steckt in der App
(`tthostkit/update_key.py`). Vor der Installation eines Updates prüft die App die Signatur der
Liste, dann den Download gegen die Liste, und installiert nichts, wenn eines von beiden fehlschlägt.

Ab Version 2.2.0 wird die Prüfsummenliste der Mac-Dateien (`SHA256SUMS-mac-*.txt`) auf die
gleiche Weise signiert, mit ihrer Signatur daneben. Nichts prüft diese Signatur für Sie: Sie ist für
alle da, die einen Mac-Download von Hand prüfen möchten.

Was das nicht abdeckt: das Installationsprogramm, das jemand von Hand herunterlädt, die Installationszeilen für Windows und Mac
(sie prüfen nur die Prüfsumme) und einen Git-Klon. Es schützt auch nicht vor jemandem, der
das Repository selbst übernommen hat.

## So wird eine Version gebaut

1. Ein Versions-Tag (zum Beispiel `v2.0.4`) wird in das Repository gepusht.
2. GitHub Actions führt [`build-installer.yml`](https://github.com/tthostkit/tthostkit/blob/main/.github/workflows/build-installer.yml)
   auf einem von GitHub gehosteten Windows-Runner aus. Auf einem privaten Computer wird nichts gebaut.
3. Der Build packt die von git verfolgten Dateien in ein Zip und kompiliert das Installationsprogramm. Danach installiert er das Ergebnis
   in einen temporären Ordner, führt dort die Tests der App aus und deinstalliert es wieder.
4. Nach der Annahme schickt derselbe Lauf das Installationsprogramm an SignPath. Jede Signieranfrage wird
   für jede Version von Hand freigegeben, und SignPath prüft, ob die Datei aus diesem Build
   dieses Repositorys stammt.
5. Derselbe Lauf hängt das Installationsprogramm, das Zip, ihre SHA-256-Prüfsummen, die Signatur
   dieser Liste und die Installationsskripte an einen Release-Entwurf auf GitHub für den Tag an. Der einzige Schritt, den ein Mensch ausführt, ist, diesen Entwurf zu lesen und zu veröffentlichen;
   keine Datei wird von Hand erneut heruntergeladen und hochgeladen.

## Rollen im Team

| Rolle | Wer |
|---|---|
| Committer und Reviewer | [Owner der TTHostKit-Organisation](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |
| Freigebende | [Owner der TTHostKit-Organisation](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |

Das Projekt hat einen Maintainer, KIT ([@kit.surii](https://www.tiktok.com/@kit.surii)), der
den Code schreibt, jeden Beitrag von anderen prüft, bevor er übernommen wird, und jede
Signieranfrage freigibt. Alle mit Zugriff nutzen auf GitHub und auf SignPath eine Mehr-Faktor-Anmeldung.

## Datenschutzrichtlinie

TT HostKit hat kein Konto und keinen eigenen Server und sendet keine Telemetrie, keine Analysedaten und keine Absturzberichte
an irgendwen. Was es speichert, bleibt auf dem PC des Nutzers.

Um seine Aufgabe zu erfüllen, verbindet es sich mit den folgenden Diensten und mit sonst nichts:

- **TikTok**, um die vom Nutzer hinzugefügten Accounts zu prüfen, Lives abzuspielen und aufzuzeichnen und den Live-Chat zu lesen.
- **Ein Signierdienst (Euler Stream)**, den die Open-Source-Bibliothek TikTokLive nutzt, um die
  Live-Chat-Verbindung zu öffnen. Er erhält den Benutzernamen des Lives, mit dem die Verbindung aufgebaut wird.
- **GitHub**, standardmäßig einmal am Tag, um zu sehen, ob es eine neuere Version gibt; das lässt sich
  in Settings → Updates ausschalten. Ebenso der Python Package Index (PyPI): wenn sich die App selbst aktualisiert und
  standardmäßig einmal am Tag, um die Download-Werkzeuge aktuell zu halten; das lässt sich an derselben Stelle ausschalten.
- **ntfy.sh**, nur wenn der Nutzer Handy-Benachrichtigungen einschaltet. Standardmäßig ist es aus.
- **Discord oder Telegram**, nur wenn der Nutzer Alerts für ein Team mit eigenem Webhook oder
  eigenem Bot einrichtet. Standardmäßig ist es aus, und es wird nur der Text der gewählten Alerts gesendet.

Die Handy-App, ebenfalls standardmäßig aus, wird vom eigenen PC des Nutzers an Geräte im eigenen
Netzwerk ausgeliefert und sendet nichts ins Internet.

Die vollständige Erklärung steht auf der [Datenschutzseite](https://tthostkit.github.io/privacy.html), und das
Installationsprogramm verweist darauf, bevor etwas installiert wird.

## Installieren und Entfernen

Das Installationsprogramm sagt, was es hinzufügen wird (Verknüpfungen und den Start mit Windows, jeweils mit eigenem
Kontrollkästchen), bevor es etwas tut, braucht keine Administratorrechte und trägt eine Deinstallation
unter Windows Settings → Apps ein. Beim Deinstallieren bleiben die Aufnahmen, Daten und Einstellungen des Nutzers erhalten.

## Ein Problem melden

Wenn Sie glauben, dass eine für dieses Projekt signierte Datei gegen die Regeln von SignPath verstößt, schreiben Sie an
support@signpath.io. Für alles andere [eröffnen Sie ein Issue](https://github.com/tthostkit/tthostkit/issues).
