# Referenz der Einstellungen

Jede Einstellung befindet sich auf der Seite **Settings** und wird beim Ändern sofort gespeichert. Diese Seite wird aus `tthostkit/settings_schema.py` erzeugt.

**Pro Konto** festgelegte Einstellungen lassen sich für ein einzelnes Konto unter **Accounts → Overrides** überschreiben. **Neustart** bedeutet, dass die Änderung erst nach einem Neustart der App gilt.

## General

| Einstellung | Standard | Hinweise |
|---|---|---|
| Language | auto | Die Sprache der App. Der Button English daneben schaltet immer zurück auf Englisch. |
| Theme | Dark | Dunkle oder helle Farben. 'Follow Windows' übernimmt deine Windows-Einstellung. |
| Sidebar | Pinned open | Pinned hält das Menü offen. Auto-hide verkleinert es auf Symbole und öffnet es, wenn du mit der Maus darauf zeigst. |
| Sidebar side | Follow the language | Setzt das Menü nach links oder rechts. 'Follow the language' setzt es bei Arabisch und Urdu nach rechts, sonst nach links. |
| Back and Forward bar | On | Zeigt, woher du kommst, mit Zurück und Vorwärts oben rechts. Alt+Links, Alt+Rechts und die seitlichen Maustasten funktionieren ebenfalls. |
| Start with Windows | On | Öffnet TT HostKit automatisch, wenn du dich bei Windows anmeldest, damit du kein Live verpasst. |
| Start minimised to tray | On | Wenn die App mit Windows startet, wartet sie still im Infobereich, statt ein Fenster zu öffnen. |
| Close button hides to tray | Off | An: X blendet das Fenster im Infobereich aus und die App beobachtet weiter. Aus: X beendet die App vollständig. |
| Ask before quitting | Off | Fragt 'Are you sure?' vor dem Beenden, damit du das Beobachten nicht versehentlich stoppst. |
| Log level | Info | Wie viele Details auf der Seite Logs landen. Lass es auf Info, außer du meldest ein Problem. |
| Browse | On | Zeigt Browse im Menü. Ausschalten, wenn du TikTok nie in der App ansiehst; nichts wird gelöscht. |
| Analytics | On | Zeigt Analytics im Menü. Ausschalten, wenn du Lives nur aufnimmst; nichts wird gelöscht. |
| Search | On | Zeigt Search im Menü. Ausschalten, wenn du nie Chats und Personen durchsuchst; nichts wird gelöscht. |
| Activity | On | Zeigt Activity im Menü. Ausschalten, wenn du die Ereignisliste nicht liest; sie wird trotzdem weitergeführt. |
| Recordings | On | Zeigt Recordings im Menü. Ausschalten, wenn du keine Lives aufnimmst; bereits gespeicherte Dateien bleiben. |
| Live co-pilot | On | Zeigt die Co-pilot-Buttons in Analytics und im Live-Viewer. Ausschalten, wenn du nie selbst live gehst; nichts wird gelöscht. |

## Monitoring

| Einstellung | Standard | Hinweise |
|---|---|---|
| Profile check interval | 900 s | Wie oft das Profil jeder Person auf neue Follower sowie Änderungen an Name, Bio und Bild geprüft wird. _(pro Konto)_ |
| Posts check interval | 1200 s | Wie oft nach neuen Videos und Foto-Beiträgen gesucht wird. _(pro Konto)_ |
| Stories check interval | 1800 s | Wie oft nach neuen Stories gesucht wird. Stories verschwinden nach 24 Stunden, alle 30 Minuten genügt also. _(pro Konto)_ |
| Follower / following list interval | 86400 s | Wie oft die Listen der Follower und der gefolgten Accounts neu gelesen werden. Sie sind groß, einmal am Tag ist sinnvoll. _(pro Konto)_ |
| Live check interval | 60 s | Wie oft geprüft wird, ob jemand live gegangen ist. Kürzer heißt schnellere Alarme, aber mehr Datenverkehr. _(pro Konto)_ |
| Check more often near usual live times | On | Um die Tageszeit, zu der ein Account üblicherweise live geht, wird doppelt so oft geprüft (nie unter 30 Sekunden). _(pro Konto)_ |
| Jitter | 20 % | Fügt jeder Prüfzeit etwas Zufall hinzu, damit sich die App weniger wie ein Roboter verhält. |
| Stagger between accounts | 8 s | Verteilt beim Start der App die ersten Prüfungen, statt alle Accounts auf einmal zu prüfen. |
| Concurrent requests | 3 | Wie viele Prüfungen gleichzeitig laufen dürfen. Weniger schont deine Verbindung. |
| Request timeout | 30 s | Wie lange auf eine Antwort von TikTok gewartet wird, bevor diese Prüfung aufgegeben wird. |
| Backoff base | 60 s | Nach einer fehlgeschlagenen Prüfung wird so lange gewartet, bevor es erneut versucht wird. Die Wartezeit verdoppelt sich bei jedem Fehlschlag. |
| Backoff ceiling | 600 s | Die längste Wartezeit der App zwischen Wiederholungen, wenn etwas immer wieder fehlschlägt. |
| Alert after consecutive failures | 5 | Meldet dir, wenn bei einem Account so viele Prüfungen hintereinander fehlgeschlagen sind. |
| Follower milestone step | 1000 | Meldet, wenn die Follower eine runde Zahl überschreiten, z. B. alle 1.000. 0 schaltet es aus. _(pro Konto)_ |
| Minimum gap between history points | 600 s | Wie oft ein Punkt in das Follower-Diagramm gespeichert wird, wenn sich nichts geändert hat. Änderungen werden immer gespeichert. |

## Live

| Einstellung | Standard | Hinweise |
|---|---|---|
| Auto-connect to live chat | On | Wenn jemand live geht, tritt die App still dem Chat bei (ohne Login), um Kommentare, Geschenke und Gäste zu protokollieren. _(pro Konto)_ |
| Auto-open live viewer | Off | Öffnet das Fenster des Live-Viewers automatisch, sobald jemand live geht. _(pro Konto)_ |
| Auto-record lives | Off | Nimmt jedes Live automatisch in eine Videodatei auf deinem PC auf. _(pro Konto)_ |
| Viewer starts muted | On | Der Live-Viewer öffnet sich ohne Ton. Klicke auf den Lautsprecher, um den Ton einzuschalten. |
| Viewer volume | 60 % | Startlautstärke des Live-Viewers. |
| Stream quality | Best available | Videoqualität beim Ansehen und Aufnehmen. Niedriger braucht weniger Internet und Speicherplatz. |
| Save chat logs | On | Behält eine Kopie von Chat, Geschenken und Gästen jedes Lives, damit du sie später lesen kannst. _(pro Konto)_ |
| Log viewer joins | Off | Protokolliert auch jeden, der das Live betritt. Nützlich, um Personen zu entdecken, macht die Protokolle aber viel größer. |
| Chat lines kept in viewer | 2000 | Wie viele Chat-Nachrichten der Viewer auf dem Bildschirm behält. Ältere scrollen weg. |
| Reconnect attempts | 5 | Wenn die Live-Verbindung abbricht, während die Person noch live ist, wird so oft versucht, sich neu zu verbinden. |
| End-of-live grace | 90 s | Nach dem Abbruch der Verbindung wird so lange gewartet, bevor entschieden wird, dass das Live wirklich beendet ist. |
| Chat keywords to alert on | auto | Wörter oder Namen, auf die in Live-Chats gehört wird, durch Kommas getrennt. Du bekommst einen Alarm, wenn eines fällt. _(pro Konto)_ |
| Keyword alert cooldown | 120 s | Nach einem Stichwort-Alarm bleibt die App so lange still, wenn dasselbe Wort im selben Live wieder fällt. |
| ffmpeg | auto | Das kostenlose Werkzeug, das Lives aufnimmt. Lass das Feld leer, dann findet die App es selbst. |
| Recordings to keep per account | 0 recordings | Pro Account bleiben nur die neuesten Aufnahmen erhalten; ältere kommen in den Papierkorb. 0 behält alle. _(pro Konto)_ |
| Make recordings smaller | Off: keep as recorded | Kodiert die Aufnahme nach dem Ende eines Lives neu, damit sie weniger Platz braucht. Beansprucht dafür eine Zeit lang den Prozessor des PCs. _(pro Konto)_ |
| Custom: quality number | 29 | Für Custom. 18 ist fast wie aufgenommen, 40 ist sehr klein und weich. 26 bis 32 passt für die meisten Lives. _(pro Konto)_ |
| Custom: picture size | Keep the size | Für Custom. Verkleinert das Bild selbst, was den meisten Platz spart. _(pro Konto)_ |
| Encode with | H.265: smallest | H.265 ergibt die kleinste Datei. H.264 ist größer, lässt sich aber überall abspielen, auch auf alten Handys und in Editoren. |
| Recording format | MP4 (remux after) | Dateityp der Aufnahmen. MP4 lässt sich überall abspielen. TS ist die Rohdatei und am sichersten, wenn der PC abstürzt. |
| Maximum recording length | 6.0 h | Beendet eine Aufnahme nach dieser Zeit, damit ein vergessenes Live nicht die Festplatte füllt. _(pro Konto)_ |
| Stop recording below free space | 5.0 GB | Beendet die Aufnahme, wenn deine Festplatte so nah an voll ist. |
| Warn when free space is below | 10.0 GB | Der Aufnahmestatus warnt, wenn auf dem Laufwerk der Aufnahmen weniger Platz frei ist, bevor die Aufnahme beendet werden muss. |

## Guests & audience

| Einstellung | Standard | Hinweise |
|---|---|---|
| Detect guests in watched rooms | On | Zeigt, wer in Lives mit mehreren Gästen auf dem Bildschirm zum Host dazukommt. _(pro Konto)_ |
| Alert on every guest | Off | Alarm bei jedem Gast. Aus: Alarm nur, wenn jemand, den du beobachtest, als Gast dazukommt. |
| Resolve guest names | On | Ordnet Gästen Namen zu, indem sie mit Personen aus dem Chat oder aus früheren Lives abgeglichen werden. |
| Audience spotting | On | Beobachtet Live-Chats nach den Personen, die dir wichtig sind, und meldet dir, wenn sie auftauchen. |
| Spot watched accounts in audiences | On | Erkennt auch die Accounts deiner Accounts-Liste, wenn sie im Live eines anderen auftauchen. |
| Extra people to spot | auto | Weitere @Benutzernamen, auf die in Lives geachtet wird, durch Kommas getrennt. Du musst sie nicht beobachten. |
| Spot alert cooldown per person/room | 1800 s | Nachdem jemand erkannt wurde, wird so lange gewartet, bevor im selben Live erneut über ihn gemeldet wird. |

## Followers & following

| Einstellung | Standard | Hinweise |
|---|---|---|
| Cache follower and following lists | On | Behält eine Kopie davon, wer jedem Account folgt und wem er folgt, damit du suchen und Änderungen sehen kannst. _(pro Konto)_ |
| Cache followers | On | Enthält die Liste der Personen, die ihm folgen. _(pro Konto)_ |
| Cache following | On | Enthält die Liste der Personen, denen er folgt. _(pro Konto)_ |
| Most people kept per list | 20000 | Beendet das Lesen einer Liste nach so vielen Personen. Riesige Listen brauchen lange und viele Anfragen. _(pro Konto)_ |
| Pause between pages | 1.5 s | Kurze Pause zwischen den Seiten einer Liste, damit TikTok nicht zu schnell angefragt wird. |

## Insights & clips

| Einstellung | Standard | Hinweise |
|---|---|---|
| Value of one diamond | 0.005 | Ungefähr das, was ein Geschenk-Diamant einbringt, für die Schätzung der Einnahmen. Echte Auszahlungen schwanken. _(pro Konto)_ |
| Currency symbol | $ | Das Währungssymbol neben den geschätzten Einnahmen. _(pro Konto)_ |
| Clip lead-in | 15 s | Wie viel Video vor einem Highlight erhalten bleibt, wenn du einen Clip machst. |
| Clip lead-out | 20 s | Wie viel Video nach einem Highlight erhalten bleibt, wenn du einen Clip machst. |
| Clip export | Instant, lossless | Instant ist schnell und behält die volle Qualität, beginnt aber womöglich eine Sekunde zu früh. Frame-accurate ist exakt, aber langsamer. |
| Chat subtitle display time | 4.0 s | Wie lange jede Chat-Nachricht in exportierten Chat-Untertiteln auf dem Bildschirm bleibt. |
| Gone quiet after | 3 lives | Ein Top-Unterstützer wird als 'gone quiet' markiert, wenn er so viele deiner Lives hintereinander verpasst hat. |
| Follower attribution window | 172800 s | Ein neuer oder verlorener Follower wird dem letzten Live oder Beitrag innerhalb dieser Zeit davor zugerechnet. |
| Highlight reel length | 60 s | Ungefähr, wie lang das automatische Highlight-Reel sein soll. |
| Captions on reel moments | On | Zeigt zu jedem Moment im Reel eine kurze Beschriftung, etwa 'Gift burst'. |
| Vertical reel (9:16) | On | Macht das Reel hochformatig (9:16) für TikTok, Reels und Shorts. Aus behält die Form der Aufnahme. |

## Goals & reports

| Einstellung | Standard | Hinweise |
|---|---|---|
| Monthly diamond goal | 0 | Analytics zeigt dein Tempo im Vergleich dazu. 0 = kein Ziel. Jeder Account kann ein eigenes haben. _(pro Konto)_ |
| Monthly follower goal | 0 | Neue Follower, die du in einem Monat gewinnen willst. 0 = kein Ziel. Jeder Account kann ein eigenes haben. _(pro Konto)_ |
| Make a monthly report | On | Anfang jedes Monats wird für jeden Host, der live war, ein einseitiger Bericht über den Vormonat gespeichert. |
| Tell me about unusual lives | On | Nach einem Live: ein Rekord, ein Top-Gifter, der nach einer Pause zurück ist, oder ein Live weit unter deinem Üblichen. |
| Raise the live goal when it is reached | Off | Das Ziel des Co-pilots steigt jedes Mal um den Schritt unten, wenn du es erreichst. _(pro Konto)_ |
| Raise it by | 25 % | Um wie viel höher das nächste Ziel liegt. _(pro Konto)_ |
| Never raise it past | 0 | 0 = keine Grenze. _(pro Konto)_ |
| Show take-home money | Off | Zeigt neben dem geschätzten Wert, was dir nach dem Anteil der Plattform und der Gebühr deiner Agentur bleibt. _(pro Konto)_ |
| Platform's share | 0.0 % | Der Teil des Diamantenwerts, den die Plattform behält. 0, wenn dein Diamantenwert schon das ist, was du erhältst. _(pro Konto)_ |
| Agency's fee | 0.0 % | Wird von dem abgezogen, was nach dem Anteil der Plattform übrig ist. _(pro Konto)_ |
| Show the forecast | On | Eine Schätzung der Diamanten für die geplanten Stunden, unter Analytics → Overview. |
| Hours I plan to go live | 10.0 h | Die Prognose gilt für so viele Stunden. _(pro Konto)_ |
| Base it on my last | 12 lives | Wie viele der letzten Lives die Schätzung verwendet. |
| Ideal length: lives needed | 2 lives | Ein Abschnitt eines Lives wird beurteilt, sobald mindestens so viele Lives so lange gedauert haben. |
| Ideal length: tailing off means | 40 % | Die Rate hat nachgelassen, wenn sie unter diesem Anteil deines besten Abschnitts bleibt. |
| Hosts side by side: measures | auto | Leer lassen für alle. Zur Auswahl: lives, hours, diamonds, value, rate, gifters, peak, viewers, comments, follows. |
| Rival to compare with | auto | Der @Benutzername eines anderen Hosts, den diese App beobachtet. Leer = der beobachtete Host, mit dem du die meisten Zuschauer teilst. _(pro Konto)_ |
| Posts: a live counts as following if within | 24 h | Stunden zwischen einem Beitrag und dem Beginn des nächsten Lives. |
| Posts: compare with my last | 10 lives | Dein Üblichstes ist die mittlere Rate dieser vielen Lives davor. |
| Posts: a gap needs at least | 2 posts | Ein Abstand zwischen Posten und Livegang wird nur dann als der beste bezeichnet, wenn es so viele Beiträge gibt. |
| Posts: your usual needs at least | 5 posts | Ein Beitrag gilt nur dann als über oder unter deinem Üblichen, wenn mindestens so viele andere Beiträge einen Messwert im gleichen Alter haben. |
| Posts: a best day or hour needs at least | 3 posts | Ein Tag oder eine Stunde wird nur dann als beste Zeit zum Posten genannt, wenn es dafür mindestens so viele Beiträge gibt. |
| Posts: taking off means | 3.0 times usual | Ein neuer Beitrag startet durch, wenn seine Aufrufe so viel mal das Übliche des Accounts im gleichen Alter erreichen. Niedriger meldet öfter. _(pro Konto)_ |
| Best times: diamonds per viewer hour | On | Fügt diese Kennzahl der Heatmap Best times hinzu. |
| Message for a supporter gone quiet | Hi {name}, we have missed you in {host}'s lives. Hope to see you again soon! | Wird in die Zwischenablage kopiert, damit du sie selbst senden kannst. Du kannst {name}, {username}, {host} und {days} verwenden. _(pro Konto)_ |

## Live helpers

| Einstellung | Standard | Hinweise |
|---|---|---|
| Warn when the room is emptying | On | Der Co-pilot warnt, wenn Zuschauer oder Chat schnell abnehmen. |
| Warn at a fall of | 30 % | Wie groß ein Rückgang bei Zuschauern oder Chat sein muss, um als Einbruch zu zählen. |
| Measured over | 120 s | Der Zeitraum, über den der Rückgang gemessen wird. |
| Then stay quiet for | 300 s | Damit ein Einbruch nicht immer wieder warnt. |
| Watch | Viewers and chat | Ob die Zuschauerzahl, die Chat-Rate oder beides beobachtet wird. |
| Tell me when a top supporter arrives | On | Wird im Co-pilot angezeigt, wenn jemand aus den Gruppen unten in dein Live kommt. |
| Which supporters | Whale, Regular | Gruppen aus Analytics → Gifters: Whale, Regular, New, Lapsed, One-time, Occasional. |
| Sound | No sound | Ein Ton, wenn ein Top-Unterstützer kommt, abgespielt auf diesem PC. |
| Show the battle gap | On | Unter dem Battle-Balken: der Abstand, wie schnell jede Seite punktet und was du für den Gleichstand brauchst. |
| Highlight the last | 30 s | Die Schlusssekunden eines Battles werden hervorgehoben. |
| Scoring rate measured over | 30 s | Die Punkteraten unter dem Battle-Balken werden über diese Zeit gemittelt. |
| Hide repeated messages | On | Eine zu oft wiederholte Nachricht wird aus den Listen des Co-pilots ferngehalten. |
| Repeated at least | 3 times | Wie oft dieselbe Nachricht erscheinen muss, bevor sie ausgeblendet wird. |
| Within | 60 s | Die Wiederholungen müssen innerhalb dieser Zeit stattfinden. |
| My warn words | auto | Deine eigene Liste. Der Co-pilot markiert einen Kommentar, der eines davon enthält. Er sagt nichts über die Regeln von TikTok. |
| Moderator view | Off | Der Co-pilot ohne Geldbeträge, für jemanden, der im Raum hilft. |
| Panels to show | alerts, questions, returning, first, goal | Beliebig aus: alerts, questions, returning, first, goal. |
| Digest after every live | On | Top-Momente, größte Einbrüche, neue Top-Gifter und ein paar Vorschläge, gespeichert, wenn ein Live endet. |
| Top moments to list | 5 | Wie viele der besten Momente des Lives der Digest auflistet. |
| Drop-offs to list | 3 | Wie viele der größten Einbrüche bei den Zuschauern der Digest auflistet. |
| A drop-off is a fall of | 20 % | Zuschauer, die von einer Minute zur nächsten um diesen Anteil abnehmen. |
| Top gifters to check for new faces | 5 | Der Digest nennt jeden Neuen unter so vielen Top-Gifter. |
| Overlays for OBS | Off | Stellt fünf Browserquellen-Seiten nur auf diesem PC bereit: Zielbalken, Gifter-Rangliste, letzte Geschenke, Umfrageergebnisse und Verlosungsgewinner. _(Neustart)_ |
| Port | 8765 | Die Seiten liegen unter http://127.0.0.1:<port>/ auf diesem PC. _(Neustart)_ |
| Leaderboard rows | 5 | Wie viele Gifter das Rangliste-Overlay zeigt. |
| Recent gifts shown | 6 | Wie viele der neuesten Geschenke das Overlay für letzte Geschenke zeigt. |
| Gift-tier triggers | Off | Schreibt eine Zeile nach Triggers/events.jsonl und an den Overlay-Server, wenn ein Geschenk eine Stufe erreicht, für andere Werkzeuge. |
| Tiers (diamonds) | 100, 1000, 5000 | Ein Geschenk löst die höchste Stufe aus, die es erreicht. |
| Remind me before a planned live | 15 min | Ein Alarm so lange vor einem Platz in deinem Wochenplan (Co-pilot → Before you go live). 0 = keine Erinnerungen. |
| Speak alerts during a live | Off | Solange der Co-pilot für ein Live offen ist, spricht der PC die unten gewählten Ereignisse. Ans Live selbst wird nichts gesendet. |
| Mute voice alerts for now | Off | Schaltet Sprache und Töne stumm, ohne deine Auswahl zu ändern. Der Lautsprecher-Button im Co-pilot tut dasselbe. |
| A gift arrives | Say it | Was passiert, wenn ein Geschenk in der unten genannten Größe oder darüber ankommt: Absender und Name werden gesprochen oder ein kurzer Ton erklingt. |
| Only gifts worth at least | 100 diamonds | Kleinere Geschenke bleiben stumm, damit ein Strom von Rosen nicht in dein Sprechen hineinredet. |
| A top supporter arrives | Say it | Wenn jemand aus deinen gewählten Gruppen (Supporter arrives, oben) dazukommt: 'Maya is here' oder ein kurzer Ton. |
| A new follower | Nothing | Wenn jemand während des Lives folgt. Standardmäßig aus: In einem vollen Live ist das viel Gerede. |
| A question in chat | Nothing | Wenn ein Kommentar mit einem Fragezeichen endet, wird er vorgelesen. Standardmäßig aus. |
| Voice volume | 80 % | Wie laut die Stimme ist. Töne nutzen die Lautstärke deines Systems. |
| Voice speed | 0 | 0 ist die normale Geschwindigkeit der Stimme. Niedriger ist langsamer, höher ist schneller. |
| Voice | auto | Der Name einer installierten Stimme. Leer = die Standardstimme deines Systems. Wähle aus einer Liste unter Voice alerts im Co-pilot. |
| Pause between lines | 1.5 s | Stille nach jeder gesprochenen Zeile, damit Alarme nie ineinanderlaufen. |
| Lines that may wait | 5 | Warten mehr Zeilen als diese, wird die älteste verworfen, damit ein Geschenkesturm nicht minutenlang redet. |

## Live co-pilot

| Einstellung | Standard | Hinweise |
|---|---|---|
| Goal | Diamonds | Was der Fortschrittsbalken im Co-pilot-Fenster während eines Lives zählt. |
| Goal target | 1000 | Die Zahl, die du in einem Live erreichen willst. 0 blendet den Zielbalken aus. |
| Question stays open for | 180 s | Wie lange eine unbeantwortete Frage im Co-pilot bleibt, bevor sie verschwindet. |
| Window opacity | 92 % | Wie durchsichtig das Co-pilot-Fenster ist, damit du es über anderen Apps lassen kannst. |
| Text size | 13 px | Größe des Textes im Co-pilot-Fenster. |
| Open when my account goes live | Off | Öffnet den Co-pilot automatisch, wenn der Account unten live geht. |
| My account | auto | Dein eigener @Benutzername. Der Co-pilot behandelt diesen Account als Host. |

## Weekly digest

| Einstellung | Standard | Hinweise |
|---|---|---|
| Make a weekly digest | On | Erstellt einmal pro Woche eine einseitige Zusammenfassung zu Wachstum, bestem Live, Top-Unterstützern und bester Zeit. |
| Day | Monday | An welchem Tag der Wochen-Digest erstellt wird. |
| Time | 09:00 | Zu welcher Uhrzeit der Wochen-Digest erstellt wird. |
| Send headline to phone | On | Sendet die wichtigsten Zahlen auch an dein Handy, wenn Handy-Alarme eingeschaltet sind. |
| Open the digest when it is ready | Off | Öffnet die Digest-Seite in deinem Browser, sobald sie erstellt ist. |

## Posts

| Einstellung | Standard | Hinweise |
|---|---|---|
| Track posts | On | Achtet auf neue Videos und Foto-Beiträge. _(pro Konto)_ |
| Auto-download new posts | On | Speichert jeden neuen Beitrag auf deinem PC, sobald er erscheint. _(pro Konto)_ |
| Download existing posts at first check | Off | Speichert auch die Beiträge, die schon da waren, als du den Account hinzugefügt hast. _(pro Konto)_ |
| Track stories | On | Achtet auf neue Stories. _(pro Konto)_ |
| Auto-download stories | On | Speichert Stories auf deinem PC, bevor sie nach 24 Stunden verschwinden. _(pro Konto)_ |
| Posts examined per check | 30 | Wie viele der neuesten Beiträge bei jeder Prüfung angesehen werden. 30 reicht, außer jemand postet sehr viel. |
| yt-dlp format | bv*+ba/b | Für Fortgeschrittene: Welche Videoqualität der Downloader wählt. Lass es, wie es ist, außer du weißt, dass du es ändern musst. |
| gallery-dl fallback for photo posts | On | Nutzt ein zweites Download-Werkzeug für Foto-Slideshows, wenn das erste es nicht schafft. |
| Download timeout | 600 s | Gibt einen einzelnen Download auf, wenn er länger dauert als diese Zeit. |
| Download sub-folder | {handle} | Wie Downloads in Ordner sortiert werden, z. B. ein Ordner pro Account. |
| Latest posts shown for an account | 12 posts | Wie viele Beiträge die Overview eines Accounts zunächst zeigt. Mehr fügt dieselbe Anzahl noch einmal hinzu. Jeder Account kann eine eigene Zahl haben. _(pro Konto)_ |
| Track post performance | On | Zeichnet Aufrufe und Likes jedes neueren Beitrags im Zeitverlauf auf, damit du siehst, wie schnell er gewachsen ist. _(pro Konto)_ |
| Sample views and likes every | 3600 s | Wie oft Aufrufe und Likes notiert werden. Sie werden bei der normalen Beitragsprüfung gelesen. _(pro Konto)_ |
| Track each post for | 14 days | Ältere Beiträge werden nicht mehr abgetastet. |

## Notifications

| Einstellung | Standard | Hinweise |
|---|---|---|
| Alerts on | On | Aus: keine Pop-ups und keine Handy-Alarme. Jeder Account lässt sich einzeln ausschalten; seine Aktivität wird trotzdem aufgezeichnet. _(pro Konto)_ |
| Windows toasts | On | Zeigt Pop-up-Benachrichtigungen auf diesem PC. |
| Toast sound | On | Spielt zu jedem Pop-up einen Ton. |
| Which sound | Windows default | Der Ton, den ein Alarm abspielt. Jeder Account kann einen eigenen haben, damit du ohne Hinsehen weißt, wer es ist. _(pro Konto)_ |
| My own sound file | auto | Eine .wav-Datei, die abgespielt wird, wenn 'My own sound file' gewählt ist. Jeder Account kann eine eigene haben. _(pro Konto)_ |
| ntfy push to phone | Off | Sendet Alarme mit der kostenlosen ntfy-App an dein Handy. Scanne zur Einrichtung den QR-Code oben. |
| ntfy server | https://ntfy.sh | Der zu verwendende ntfy-Dienst. Lass ntfy.sh stehen, außer du betreibst einen eigenen. |
| ntfy topic | auto | Der Name deines privaten Kanals für Handy-Alarme. Jeder, der ihn kennt, kann sie lesen, halte ihn also geheim. |
| ntfy access token | auto | Nur nötig, wenn du einen eigenen, passwortgeschützten ntfy-Server betreibst. |
| Attach cover/avatar images | On | Fügt Handy-Alarmen das Profilbild oder das Video-Cover hinzu. |
| Discord alerts for a team | Off | Sendet die unter Events angekreuzten Alarme an einen Discord-Kanal. Jeder in diesem Kanal kann sie lesen. |
| Discord webhook link | auto | Füge den Webhook-Link aus den Einstellungen des Kanals ein (Integrations, Webhooks). Halte ihn privat: Er erlaubt jedem, dort zu posten. |
| Telegram alerts for a team | Off | Sendet die unter Events angekreuzten Alarme über deinen eigenen Bot an einen Telegram-Chat. Jeder in diesem Chat kann sie lesen. |
| Telegram bot token | auto | Das Token, das BotFather dir für deinen Bot gegeben hat. Halte es privat: Es erlaubt jedem, als der Bot zu senden. |
| Telegram chat ID | auto | Die Nummer des Chats oder der Gruppe, in die der Bot postet (bei einer Gruppe beginnt sie mit -), oder ein öffentlicher @Kanalname. |
| Do not disturb | Off | Schaltet jeden Alarm stumm. Alles wird weiterhin in Activity aufgezeichnet. |
| Quiet hours | Off | Schaltet Ruhezeiten ein, zum Beispiel über Nacht. |
| Quiet from | 23:00 | Wann die Ruhezeiten beginnen. |
| Quiet until | 07:30 | Wann die Ruhezeiten enden. |
| During quiet hours | Deliver silently | Was in den Ruhezeiten passiert: Alarme kommen lautlos an, werden zurückgehalten oder nur Lives kommen durch. |
| Toast 'Mute' button duration | 60 min | Wie lange der Mute-Button an einem Pop-up Alarme stumm schaltet. |

### Per-event notifications

| Ereignis | Windows toast | Handy (ntfy) | ntfy-Priorität |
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

| Einstellung | Standard | Hinweise |
|---|---|---|
| Phone app | Off | Stellt Handys, die du per Code-Scan koppelst, ein TT HostKit im Handyformat bereit. Nur im eigenen WLAN; standardmäßig aus. |
| Let the phone make changes | On | An: Ein gekoppeltes Handy kann pausieren, prüfen, aufnehmen und Accounts hinzufügen. Aus: Es kann nur ansehen. Löschen kann es nie. |
| Port | 8787 | Der Port, auf dem die Handy-App bereitgestellt wird. Windows fragt womöglich einmal, ob er in privaten Netzwerken erlaubt werden soll: Sage Ja. |
| Pairing key | auto | Das Geheimnis im Kopplungscode. Jeder in deinem WLAN, der es hat, kann die Handy-App öffnen, halte es also privat. |
| Show notes about viewers in the phone app | Off | An: Notizen zu Zuschauern erscheinen in der Handy-App für alle Gekoppelten. Aus: Sie sind nur auf diesem PC. |
| View-only people may write notes | Off | An: Personen mit reinem Ansichtszugriff können auch Zuschauernotizen und Übergabenotizen schreiben. Sonst können sie nichts ändern. |

## Capture

| Einstellung | Standard | Hinweise |
|---|---|---|
| Screenshot shortcut | Ctrl+Shift+S | Funktioniert in jedem Fenster der App. Leer = kein Tastenkürzel. |
| Copy each screenshot to the clipboard | On | Bereit zum Einfügen in einen Chat oder Editor. |
| Screenshots folder | auto | Leer = <data>/Screenshots. Darin ein Ordner pro Account. |
| Record shortcut | Ctrl+Shift+R | Startet und stoppt eine Aufnahme des vordersten Fensters. Leer = kein Tastenkürzel. |
| Record sound | On | Was der PC abspielt (das Live oder das Replay, wie du es hörst), kommt in die Aufnahme. |
| Recording shape | As the window | Eine feste Form passt das Fenster in diesen Rahmen ein. |
| Save the last | 30 s | Wie viel eines Lives das Tastenkürzel 'Save the last seconds' aus der laufenden Aufnahme herausschneidet. |
| Save the last seconds shortcut | Ctrl+Shift+L | Leer = kein Tastenkürzel. |
| Card size | 9:16 vertical, 1080x1920 (TikTok, Reels, Shorts) | Die Form von Share-Karten und animierten Karten. |
| Show the TikTok safe-zone guide | Off | Markiert, wo die eigenen Buttons und die Beschreibung von TikTok sitzen, im Präsentationsmodus und in Kartenvorschauen. Nie in einer gespeicherten Datei. |
| Presentation mode shortcut | Ctrl+Shift+P | Leer = kein Tastenkürzel. Esc verlässt den Präsentationsmodus immer. |
| Text size in presentation mode | 125 % | Größerer Text liest sich auf einem Handy besser. 100 % ist die normale Größe. |
| Stamp captures with the brand | On | Fügt unter Screenshots, Panelbildern und Aufnahmen dieses Hosts einen schmalen Streifen mit dem Bild des Hosts, seinem Handle und deinem Credit hinzu. _(pro Konto)_ |
| Brand colour | #7C6CFF | Eine Farbe als #RRGGBB. Wird auf Karten und im Stempel verwendet. _(pro Konto)_ |
| Second brand colour | #22D3EE | Eine Farbe als #RRGGBB. _(pro Konto)_ |
| Editor's credit | auto | Zum Beispiel: Edit by @yourname. Wird klein auf Karten und im Stempel angezeigt. _(pro Konto)_ |
| Hashtags for captions | #tiktoklive #live | Wird jeder vorformulierten Beschreibung hinzugefügt. _(pro Konto)_ |

## TikTok account

| Einstellung | Standard | Hinweise |
|---|---|---|
| Use my sign-in for checks | Off | Lässt Prüfungen und Downloads sehen, was dein Account sehen kann. Aus ist am sichersten: TikTok kann Accounts einschränken, die von Werkzeugen genutzt werden. |

## Network

| Einstellung | Standard | Hinweise |
|---|---|---|
| Proxy | auto | Leer lassen, wenn dein VPN den ganzen PC abdeckt. Nur ausfüllen, wenn du eine Proxy-App nutzt. _(Neustart)_ |
| Browser impersonation | Chrome | Welchen Browser die App vortäuscht, wenn sie mit TikTok spricht. Chrome funktioniert am besten. |
| Pause checks while offline | On | Wenn TikTok nicht erreichbar ist (zum Beispiel weil das VPN aus ist), werden Prüfungen pausiert, statt Fehler anzuhäufen. |
| Offline retry | 20 s | Wie oft im Offline-Zustand geprüft wird, ob TikTok wieder erreichbar ist. |

## Storage

| Einstellung | Standard | Hinweise |
|---|---|---|
| Data folder | auto | Hauptordner für die Daten der App. Leer lassen für den Standardort von Windows. _(Neustart)_ |
| Downloads folder | auto | Wohin gespeicherte Beiträge und Stories kommen. Leer lassen, um sie im Datenordner zu behalten. _(Neustart)_ |
| Recordings folder | auto | Wohin aufgenommene Lives kommen. Wähle ein großes Laufwerk, wenn du viel aufnimmst. _(Neustart)_ |
| Chat logs folder | auto | Wohin gespeicherte Live-Chats kommen. _(Neustart)_ |
| Keep logs for | 14 days | Alte Protokolldateien werden nach so vielen Tagen gelöscht. |
| Keep cache for | 30 days | Temporäre Dateien (Bilder, Vorschauen) werden nach so vielen Tagen gelöscht. |
| Keep activity for | 365 days | Einträge in Activity, die älter sind, werden entfernt. |
| Clean up automatically | Off | Wendet die Regeln unten mehrmals am Tag selbstständig an. Aus: Nichts unten wird entfernt, bis du von Hand aufräumst. |
| Keep recordings for | 0 days | Aufnahmen, die älter sind, kommen in den Papierkorb. 0 behält sie für immer. |
| Most space for recordings | 0 GB | Brauchen Aufnahmen mehr Platz, gehen die ältesten zuerst. 0 heißt keine Grenze. |
| Keep saved posts for | 0 days | Gespeicherte Beiträge und Stories, die älter sind, kommen in den Papierkorb. 0 behält sie für immer. |
| Keep chat and gifts of lives for | 0 days | Ältere Lives verlieren Chat und Geschenke, verschwinden also aus Replay, Search und Insights. 0 behält sie für immer. |
| Keep clips for | 0 days | Clips und Highlight-Reels, die älter sind, kommen in den Papierkorb. 0 behält sie für immer. |
| Keep exports for | 0 days | Exportierte Dateien, die älter sind, kommen in den Papierkorb. 0 behält sie für immer. |
| Keep screenshots and app recordings for | 0 days | Screenshots, App-Aufnahmen und Karten, die älter sind, kommen in den Papierkorb. 0 behält sie für immer. |
| Keep follower history for | 0 days | Punkte im Follower-Diagramm, die älter sind, werden entfernt. 0 behält den gesamten Verlauf. |
| Keep post view samples for | 0 days | Messwerte zu Beitragsaufrufen, die älter sind, werden entfernt. 0 behält alle. |
| Keep "no longer listed" followers for | 0 days | Personen, die aus einer Follower-Liste verschwunden sind, werden nach dieser Zeit vergessen. 0 behält sie für immer. |
| Keep remembered viewers for | 0 days | Zuschauer, die so lange in keinem Live gesehen wurden, werden vergessen. 0 behält sie für immer. |

## Updates

| Einstellung | Standard | Hinweise |
|---|---|---|
| Check GitHub for app updates | On | Prüft einmal am Tag, ob es eine neuere Version von TT HostKit gibt. |
| Install app updates automatically | Off | Installiert neue Versionen selbstständig. Aus: Du wirst zuerst gefragt. Es wird nie mitten in einer Aufnahme aktualisiert. |
| Include pre-releases | Off | Bietet auch Testversionen an, bevor sie fertig sind. Aus lassen für Stabilität. |
| Auto-update tools | On | Hält die Download-Werkzeuge aktuell. TikTok ändert sich oft, so bleibt alles funktionsfähig. |
| Check every | 24 h | Wie oft nach Updates gesucht wird. |
| Update yt-dlp | On | Hält den Video-Downloader aktuell. |
| Update gallery-dl | On | Hält den Foto-Downloader aktuell. |
| Update TikTokLive | Within 7.x only | Hält das Werkzeug für den Live-Chat aktuell. 'Within 7.x' vermeidet große Änderungen, die Funktionen kaputtmachen könnten. |
