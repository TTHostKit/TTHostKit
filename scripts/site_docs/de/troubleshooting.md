# Fehlerbehebung

## Hier anfangen: drei Prüfungen, die die meisten Probleme lösen

1. **Sieh dir Logs an.** About → **Open logs** (oder Ctrl+Shift+G) sagt in einfachen Worten, was fehlgeschlagen ist und warum. Die Dateien liegen in `<data folder>\Logs`.
2. **Prüfe den unteren Rand der Seitenleiste.** Dort steht, ob die App beobachtet, pausiert, offline ist oder von TikTok eingeschränkt wird.
3. **Prüfe die Version.** **About** zeigt sie und hat den Update-Button. Viele Fehler sind in der neuesten Version schon behoben.

Finde dein Problem unten danach, wo es auftritt. Jede Zeile sagt, was du siehst, warum und was zu tun ist.

- [Installieren und Starten](#installing-and-starting)
- [Sprache](#language)
- [Verbindung zu TikTok](#connecting-to-tiktok)
- [Alarme auf dem PC](#alerts-on-the-pc)
- [Alarme auf deinem Handy](#alerts-on-your-phone)
- [Die Handy-App](#the-phone-app)
- [Aufnahme](#recording)
- [Ansehen und Replay](#watching-and-replay)
- [Personen, Listen und Zahlen](#people-lists-and-numbers)
- [Speicher](#storage)
- [Aktualisieren](#updating)
- [Auf einem Mac](#on-a-mac)
- [Einstellungen zurücksetzen](#reset-the-settings)
- [Ein Problem melden](#report-a-problem)

## Installieren und Starten

| Was du siehst | Warum | Was zu tun ist |
|---|---|---|
| Ein blaues Feld: **Windows protected your PC** | Das Installationsprogramm ist nicht mit einem kostenpflichtigen Zertifikat signiert, daher warnt Windows davor wie bei jedem neuen Programm eines kleinen Entwicklers | Klicke auf **More info**, dann auf **Run anyway**. Du kannst die Datei vorher prüfen: siehe "Check your download" auf der [Download-Seite](https://tthostkit.github.io/download.html). |
| Die PowerShell-Zeile hat alles heruntergeladen, danach wurde nichts eingerichtet | Eine ältere Kopie der Installationszeile konnte ihre Einrichtung auf einem PC mit der Standard-Skriptrichtlinie von Windows nicht ausführen | Führe dieselbe Zeile erneut aus: Sie startet die Einrichtung jetzt so, wie es diese Richtlinie erlaubt, und sagt klar, wenn ein Schritt fehlschlägt. |
| Die Installation scheint minutenlang zu hängen | Die erste Installation lädt die Teile herunter, auf denen die App läuft | Lass sie in Ruhe. Sie braucht das Internet und dauert meist ein paar Minuten. |
| Die App startet nicht | Ihre Dateien oder Pakete sind beschädigt | Führe das Installationsprogramm erneut aus; es repariert die App und behält deine Daten und Einstellungen. Sieh dann in `Logs\tthostkit.log` nach. |
| Das Desktop-Symbol tut nichts, oder es gibt zwei | Dein Desktop wird per OneDrive zwischen PCs geteilt, und das Symbol wurde auf einem anderen PC erstellt | Nutze das Symbol namens **TT HostKit (this PC's name)** oder den Eintrag im Startmenü. Ab Version 2.0.6 gibt das Installationsprogramm jedem PC sein eigenes Symbol. |
| Die App öffnet sich, zeigt aber keine Accounts oder Daten | Sie liest einen anderen Datenordner | Settings → Storage → **Data folder**: leer bedeutet der Standard. Zeige wieder auf den Ordner mit deinen Daten und starte neu. |
| Eine Seite, die ich nutzte, fehlt im Menü | Sie wurde mit **Show these areas** ausgeblendet | Settings → Essentials → **Show these areas**: schalte sie wieder ein. Nichts wurde gelöscht. |
| Logs steht nicht im Menü | Es ist in About umgezogen | About → **Open logs** oder Ctrl+Shift+G. |
| Ctrl+Zahl öffnet eine andere Seite als früher | Die Zahlen folgen dem Menü, das um Recordings gewachsen ist | Ctrl+1 bis Ctrl+9 sind Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings; Ctrl+0 ist About. |
| Das Fenster schließt sich, aber die App läuft weiter | Das ist die Einstellung **Close button hides to tray** | Klicke mit der rechten Maustaste auf das Symbol im Infobereich → **Quit**, oder schalte die Einstellung in Settings → General aus. |

## Sprache

| Was du siehst | Warum | Was zu tun ist |
|---|---|---|
| Die App ist in einer Sprache, die ich nicht lesen kann | Eine Sprache wurde versehentlich gewählt, oder die App hat die Sprache des PCs übernommen | Klicke mit der rechten Maustaste auf das Symbol im Infobereich → der Eintrag mit dem Globus, der auf "· Language" endet → **English**, der erste in der Liste. Oder öffne Settings → General: Der Button **English** neben der ersten Einstellung steht immer auf Englisch. Die App ändert sich sofort. |
| Buchstaben erscheinen als leere Kästchen | Der PC hat keine Schriftart für diese Schrift. Windows 11 hat eine für jede Sprache der App; ein älteres Windows vielleicht nicht | Gehe zurück zu Englisch wie in der Zeile oben. Die Sprache in Windows Settings → Time & language hinzuzufügen, kann ihre Schriften installieren; wähle sie dann erneut. Bitte [melde es](#report-a-problem) mit der Sprache und deiner Windows-Version. |
| Manche Texte sind noch auf Englisch | Chat, Namen und Geschenknamen werden so gezeigt, wie TikTok sie sendet; ein paar Systembuttons (Yes, No, Cancel) und getippte Stichwörter bleiben Englisch; die Hilfe und die Website sind nur auf Englisch | Das ist erwartet. Ein ganzer Satz der App auf Englisch ist eine fehlende Übersetzung: [melde sie](#report-a-problem). Siehe [Why is some text still in English?](faq.md#why-is-some-text-still-in-english) |
| Eine Übersetzung ist falsch oder liest sich seltsam | Die Übersetzungen wurden maschinell erstellt und noch nicht von Muttersprachlern gelesen | [Melde sie](#report-a-problem) oder korrigiere sie selbst: siehe [A translation is wrong. How do I fix it?](faq.md#a-translation-is-wrong-how-do-i-fix-it) |
| Ein Fenster blieb nach dem Ändern in der alten Sprache | Ein Fenster, das für sich allein offen ist (ein Replay, der Co-pilot, der Live-Viewer), behält seinen Text | Schließe dieses Fenster und öffne es erneut. |
| Ein alter Alarm in Activity ist in einer anderen Sprache | Alarme werden in der Sprache gespeichert, in der sie erstellt wurden | Das ist erwartet. Neue Alarme nutzen die neue Sprache. |
| Die Handy-App hat eine andere Sprache als der PC | Auf diesem Handy wurde eine Sprache gewählt | Auf dem Handy: More → Language → **Same as the PC**. |
| Eine Einstellung ignoriert das Wort, das ich getippt habe | Wo eine Einstellung Stichwörter zum Tippen auflistet, versteht sie nur die gezeigten englischen Wörter | Tippe das englische Wort, das in der einzeiligen Hilfe der Einstellung steht. |

## Verbindung zu TikTok

| Was du siehst | Warum | Was zu tun ist |
|---|---|---|
| Die Seitenleiste sagt **Offline - TikTok unreachable** | Das VPN ist aus, oder TikTok ist in deinem Netz blockiert | Verbinde das VPN oder setze einen Proxy in Settings → Network. Die Prüfungen laufen von selbst weiter. |
| Ein Account zeigt **Issue** | Falscher Benutzername, der Account wurde gelöscht oder gesperrt, oder eine vorübergehende Sperre | Öffne den Account, um das letzte Problem zu lesen, und drücke dann **Check now**. Hat sich der Benutzername geändert, füge den Account unter seinem neuen Namen erneut hinzu. |
| Bei jedem Account schlagen die Profil- oder Beitragsprüfungen fehl | TikTok hat seine Website geändert | About → **Update download tools**, dann neu starten. Bleibt es dabei, [melde es](#report-a-problem). |
| Die Seitenleiste oder ein Account sagt **TikTok is limiting checks** | TikTok antwortet vorerst ohne Daten, meist nach vielen Anfragen aus deiner Verbindung | Nichts zu tun: Diese Prüfungen ruhen 15 Minuten, dann länger, und laufen von selbst weiter. Eine Ruhepause wird auch nach einem Neustart der App behalten, ein Neustart verkürzt sie also nicht. Lives, Chat und Aufnahme funktionieren meist weiter. Passiert es immer wieder, erhöhe die Intervalle in Settings → Monitoring. |
| Zu viele Anfragen oder Bot-Prüfseiten | Die Intervalle sind für die Zahl der Accounts zu kurz | Erhöhe die Intervalle in Settings → Monitoring. |
| **Add account** sagt "Not a username" | Nur @Benutzernamen und tiktok.com/@name-Links werden akzeptiert | Füge den Benutzernamen (Buchstaben, Ziffern, _ und ., 2 bis 24 Zeichen) oder den Profillink ein. Ein Link zu einem einzelnen Video oder ein Teilen-Link geht nicht. |
| Ein Account sagt, er **is private now** | Sein Besitzer hat ihn auf privat gestellt | Solange er privat ist, lässt sich nichts lesen. Die App prüft still weiter und macht weiter, wenn er wieder öffentlich wird. |

## Alarme auf dem PC

| Was du siehst | Warum | Was zu tun ist |
|---|---|---|
| Überhaupt keine Pop-ups | Windows Nicht stören oder Fokus ist an, oder Pop-ups sind für diese App ausgeschaltet | Windows Settings → System → Notifications → **TT HostKit**: On. Prüfe in der App Settings → Notifications und dass **Quiet** unten in der Seitenleiste nicht eingeschaltet ist. |
| Keine Pop-ups für einen Account | Die Alarme sind für diesen Account aus | Öffne den Account → seine Einstellungen → **Alerts on**. |
| Pop-ups kommen, aber ohne Ton | **Toast sound** ist aus, oder der Ton steht auf keinen | Settings → Notifications → **Toast sound** und **Which sound**. |
| Meine eigene Sounddatei wird nicht abgespielt | Die Datei wurde verschoben oder ist keine .wav | Wähle sie erneut in Settings → Notifications → **My own sound file**. Eine fehlende Datei fällt auf den Windows-Ton zurück. |
| Nachts kommt nichts an | Ruhezeiten | Settings → Notifications → **Quiet**. |
| Sprachalarme sagen nichts | Der Co-pilot ist geschlossen, Sprachalarme sind aus oder stumm, oder der PC hat keine Stimme installiert | Sprachalarme funktionieren nur, solange der Co-pilot für dieses Live offen ist. Klicke auf den Lautsprecher-Button im Co-pilot. Ohne installierte Stimme wähle Töne oder füge in den Spracheinstellungen von Windows eine Stimme hinzu. |
| In Discord oder Telegram kommt nichts an | Der Kanal ist aus, der Link oder das Token ist falsch, oder dieser Alarm ist nicht angekreuzt | Settings → Notifications → **Alerts for a team** → **Send a test message**. Kreuze dann den Alarm in der Spalte Discord oder Telegram der Tabelle Events an, unter Advanced. Do not disturb, Ruhezeiten und das "Alerts on" eines Accounts halten diese ebenfalls zurück. |

## Alarme auf deinem Handy

Die vollständige Anleitung mit Einrichtung ist [TT HostKit auf deinem Handy](phone.md#part-1-phone-alerts).

| Was du siehst | Warum | Was zu tun ist |
|---|---|---|
| Der Test kommt nie an | Das Handy hat diesen Kanal nicht abonniert | Settings → Notifications: Scanne den Code in der ntfy-App erneut, schalte **ntfy push to phone** ein, drücke **Send test to phone**. |
| Der Test kommt an, echte Alarme nicht | Der Handy-Schalter dieses Ereignisses ist aus | Settings → Notifications: Schalte die Handy-Spalte für die gewünschten Ereignisse ein. |
| Alarme kommen auf Android spät an | Das Handy legt ntfy schlafen, um Akku zu sparen | Android Settings → Apps → ntfy → Battery → **Unrestricted**. |
| Alarme hörten nach **New topic** auf | Das Handy hört noch auf den alten Kanal | Scanne den neuen Code. |

## Die Handy-App

Die vollständige Anleitung mit Kopplung ist [TT HostKit auf deinem Handy](phone.md#part-2-the-phone-app).

| Was du siehst | Warum | Was zu tun ist |
|---|---|---|
| Die Seite lädt auf dem Handy nie | Verschiedene Netze, die Firewall oder ein VPN | Dasselbe WLAN wie der PC (nicht mobile Daten, nicht ein Gastnetz). Erlaube **Python** in der Windows-Firewall in **Private** networks. Nutzt der PC ein VPN, schalte dessen "allow local network access" ein. |
| **Pair this phone** erscheint | Dieses Handy hat keinen Schlüssel, oder der Schlüssel wurde geändert | Scanne den Code in Settings → Phone app. |
| Gestern ging es, heute nicht | Der PC ist im Ruhezustand, die App ist geschlossen oder die Adresse des PCs hat sich geändert | Wecke den PC, öffne die App, scanne den Code erneut. |
| Settings sagt, es **could not start on this port** | Ein anderes Programm nutzt den Port | Settings → Phone app → **Port**: Versuche 8788. |
| Ein Helfer sieht **View only** und keine Buttons | Er wurde mit reinem Ansichtszugriff hinzugefügt | Settings → Phone app → People who can connect → **Full access** neben seinem Namen. |
| Notizen zu Zuschauern erscheinen nicht auf dem Handy | Sie bleiben auf dem PC, bis du sie teilst | Settings → Phone app → Advanced → **Show notes about viewers in the phone app**. Alle Gekoppelten können sie dann lesen. |
| **Send to phone** sagt "Not ready to send" | Die Handy-App ist ausgeschaltet oder läuft nicht | Settings → Phone app: Schalte sie ein und koppele das Handy einmal. |
| Eine Aufnahme lässt sich auf dem Handy nicht abspielen | Sie ist keine MP4, oder das Handy kann sie nicht dekodieren | Settings → Live → **Recording format** → MP4 für künftige Aufnahmen. Spiele diese am PC ab. |

## Aufnahme

| Was du siehst | Warum | Was zu tun ist |
|---|---|---|
| Die Aufnahme startet nicht | ffmpeg fehlt | Führe `winget install Gyan.FFmpeg` in PowerShell aus oder setze seinen Pfad in Settings → Live. Auf einem Mac: `brew install ffmpeg`. |
| Die Aufnahme startet in der Microsoft Store-Kopie nicht | Die Store-Kopie installiert ffmpeg nie selbst | Führe `winget install Gyan.FFmpeg` einmal in PowerShell aus und starte die App dann erneut. |
| Lives werden nicht von selbst aufgenommen | Auto-record ist aus | Settings → Live → **Auto-record lives**, oder schalte es für einen Account in dessen Einstellungen ein. Recordings → **Status and missed lives** sagt, welche Accounts aufgenommen werden und warum die anderen nicht. |
| Ich weiß nicht, ob ein Live aufgenommen wurde | Die App führt eine Liste | Recordings → **Status and missed lives** listet jedes Live auf, das nicht oder nur teilweise aufgenommen wurde, mit dem Grund, und die Zeiten, in denen die App nicht nachsehen konnte. |
| "May have been missed" wird aufgelistet, aber niemand war live | Die App weiß nur, dass sie zwanzig Minuten oder länger nicht nachsehen konnte | Nichts zu tun. Es sagt dir, wann die App nicht beobachtet hat, nicht dass ein Live stattfand. |
| Eine Aufnahme endet nach einigen Stunden | Die maximale Aufnahmelänge wurde erreicht | Settings → Live → **Maximum recording length**. Sie lässt sich pro Account einstellen. |
| Alte Aufnahmen verschwinden | **Recordings to keep per account** ist gesetzt, oder eine Aufräumregel entfernt sie | Settings → Live: 0 behält alle. About → Manage data zeigt die Aufräumregeln. Markiere eine Aufnahme auf der Seite Recordings mit **Keep for ever**, und nichts entfernt sie. |
| **Clip with captions…** fehlt oder sagt, ffmpeg könne es nicht | Das Live hat keine Aufnahme, oder dieses ffmpeg hat keinen Untertitelfilter | Clips brauchen eine Aufnahme dieses Abschnitts. Installiere das vollständige ffmpeg: `winget install Gyan.FFmpeg`. |
| Aufnahmen sind sehr groß | Sie werden genau so behalten, wie TikTok sie gesendet hat | Settings → Live → **Make recordings smaller**. Die App verkleinert jede nach dem Live. |
| Ein Live wurde nicht aufgenommen, und Logs zeigt einen Fehler einer alten Version | Die installierte Kopie ist veraltet | About → aktualisieren, oder führe das neueste Installationsprogramm aus. |

## Ansehen und Replay

| Was du siehst | Warum | Was zu tun ist |
|---|---|---|
| Der Viewer zeigt **Can't play this stream** | Die Stream-Adresse ist abgelaufen, oder das Live ist zu Ende | Schließe den Viewer und öffne ihn erneut. |
| Das Replay hat Chat, aber kein Video | Dieses Live oder dieser Teil davon wurde nicht aufgenommen | Schalte Auto-record ein, um das Video künftig zu behalten. Chat, Geschenke und Zahlen werden für jedes Live gespeichert, dem die App beitritt (Settings → Live → **Auto-connect to live chat**). |
| Ein Gast wird als **Guest #123456** angezeigt | TikTok gibt Gäste nur als Zahlen an | Der Name füllt sich, sobald sie chatten, liken oder eine Rangposition haben, und ab dann in jedem Live. |
| Der Battle-Balken zeigt **Host 1234**, keinen Namen | Die App ist mitten in einem Battle beigetreten; TikTok nennt Hosts, wenn ein Battle beginnt | Die Namen erscheinen, wenn das nächste Battle beginnt, und werden für dieses Live gemerkt. |
| Kein Battle- oder Spielstand im Replay eines alten Lives | Spielstände wurden vor den Versionen 1.4.0 (Battles) und 1.5.0 (Punkte bei mehreren Gästen) nicht gespeichert | Lives, die seitdem gespeichert wurden, haben sie. |
| Das Fenster flackert, wenn Browse zum ersten Mal öffnet | Eine alte Version | Aktualisiere: Das wurde in 2.0.3 behoben. |

## Personen, Listen und Zahlen

| Was du siehst | Warum | Was zu tun ist |
|---|---|---|
| Die Follower-Liste ist kürzer als die Zahl im Profil | TikTok gibt von einer großen Liste nur einen Teil heraus, etwa 10.000 Personen | Das ist erwartet. Die App behält alle, die sie bekommen hat, und markiert niemanden als weg, außer fast die ganze Liste kam zurück. |
| Eine Liste hört bei 100 Zeilen auf | Lange Listen laden 100 auf einmal | Drücke unter der Liste **Show more**. |
| Geldbeträge wirken falsch | Der Wert eines Diamanten ist eine Schätzung, die du festlegen kannst | Settings → Insights & clips → **Value of one diamond** und **Currency symbol**. Jeder Account kann einen eigenen haben. |
| Eine Analytics-Ansicht sagt, es gebe nichts zu zeigen | Keine Lives im gewählten Zeitraum | Wähle oben in Analytics einen längeren Zeitraum. |
| Analytics-Buttons oder Tabs fehlen | Das Fenster ist schmal | Sie sind unter **More**, **More views** oder **More lenses** am Ende jeder Zeile. |
| Eine TikTok Studio-Datei importiert falsche Zahlen | Die App hat eine Spalte falsch erraten; die Spaltennamen von TikTok sind uneinheitlich | **Remove imported numbers…**, importiere erneut und lege jede Spalte in der Vorschau selbst fest. |
| Ein Panel ist zu einem Streifen gequetscht | Ein alter gespeicherter Trenner | Ziehe die Lücke zwischen den Panels. Ab 2.2.0 wird ein gequetschtes Panel nicht mehr gemerkt. |

## Speicher

| Was du siehst | Warum | Was zu tun ist |
|---|---|---|
| Die Festplatte füllt sich | Aufnahmen summieren sich | About → **Manage data**: Entferne Aufnahmen, die älter als eine Anzahl Tage sind, oder begrenze ihre Gesamtgröße. Siehe auch **Make recordings smaller** und **Recordings to keep per account**. |
| Ich habe einen Account entfernt, aber seine Dateien sind noch da | Das Kästchen **Also remove its library** war beim Entfernen nicht angekreuzt | Die Dateien liegen im Datenordner unter Recordings, Downloads und ChatLogs, in einem Ordner mit dem Namen des Accounts. Lösche diese Ordner, oder füge den Account erneut hinzu und entferne ihn mit angekreuztem Kästchen. |
| Eine Meldung sagt, die **database was restored from a backup** | Die Datei mit den Listen (Accounts, Lives, Activity) wurde beschädigt, zum Beispiel durch einen Stromausfall oder eine volle Festplatte | Nichts zu tun. Die neueste Tageskopie wurde an ihre Stelle gesetzt, und die beschädigte Datei wurde daneben aufbewahrt. Aufnahmen und Chatdateien sind getrennt und nicht betroffen; alles, was nach der Kopie dieses Tages in die Listen kam, fehlt. |
| Ich möchte eine ältere Kopie der Datenbank | Die App behält eine pro Tag für eine Woche | Schließe die App. Im Datenordner enthält `Backups` eine Datei pro Tag, mit dem Datum im Namen (`tthostkit-<date>.sqlite3`; eine Kopie von vor Version 2.2 beginnt mit einem älteren Namen und funktioniert genauso). Kopiere die gewünschte über `tthostkit.sqlite3` im Datenordner und starte dann die App. |
| `Backups` enthält ein Paar Dateien, die auf `-wal` und `-shm` enden und die ich nicht erstellt habe | Eine andere Kopie der App, die gestartet wurde, als sie einen leeren Datenordner sah, hat ihre Nebendateien neben deiner Datenbank hinterlassen | Nichts zu tun. Ab Version 2.2.1 verschiebt die App solche Nebendateien nach `Backups` und öffnet deine Datenbank ohne sie, weil das gemeinsame Öffnen beider sie leeren könnte. Nichts wird gelöscht, und die eigenen Nebendateien deiner Datenbank bleiben unberührt. |
| Die Datenbank heißt `tthostkit.sqlite3` und das Log `tthostkit.log`, nicht wie die älteren Namen | Version 2.2 hat sie umbenannt | Die App benennt die alten Dateien beim ersten Start nach dem Update um. Ist eine Datei dann in Benutzung, versucht sie es beim nächsten Start erneut; in der Zwischenzeit geht nichts verloren. |
| Ich möchte alles auf einem anderen Laufwerk | Der Datenordner lässt sich verschieben | Schließe die App, verschiebe den Ordner und setze dann Settings → Storage → **Data folder** auf den neuen Ort. |
| Ich möchte alles auf einem anderen PC | Dafür gibt es ein Werkzeug | Settings → Storage → **Move to another PC**. Es kopiert einmal und ersetzt die Listen auf dem anderen PC; es führt nicht zusammen. |
| Nach dem Importieren einer Datei von einem anderen PC sind die alten Listen weg | Das Importieren ersetzt Accounts, Lives, Beiträge, Activity und Personen | Die Datenbank von vorher liegt in `Backups` des Datenordners, mit "replaced" im Namen. Schließe die App und kopiere sie über `tthostkit.sqlite3`, um zurückzugehen. Aufnahmen und Chatdateien wurden nicht angetastet. |

## Aktualisieren

| Was du siehst | Warum | Was zu tun ist |
|---|---|---|
| Der Update-Button schlägt fehl | Der Download wurde unterbrochen oder passte nicht zu seiner Prüfsumme, oder ein Paket konnte nicht installiert werden | Nichts geht verloren: Ein fehlgeschlagenes Update stellt die alte Version wieder her. Versuche es erneut oder führe das neueste Installationsprogramm aus. |
| "This release is not signed with the project's key; nothing was installed" | Die App prüft die Signatur jedes Updates, und dieses hat keine oder eine falsche | Es wurde nichts installiert und nichts geht verloren. Versuche es später erneut. Bleibt es dabei, installiere dieses Release nicht von Hand: [melde es](#report-a-problem). |
| Die App ging nach dem Aktualisieren zur alten Version zurück | Die neue Version konnte auf diesem PC nicht starten, daher hat die App das Update rückgängig gemacht | Sie installiert diese Version eine Woche lang nicht von selbst wieder. Sieh in Logs nach dem Grund und [melde es](#report-a-problem); **Install and restart** auf der Seite About versucht es erneut, wenn du es wählst. |
| Die App zeigt noch die alte Version | Sie wurde nicht neu gestartet | Klicke mit der rechten Maustaste auf das Symbol im Infobereich → **Quit**, öffne die App dann erneut. |

## Auf einem Mac

Die Mac-Version ist eine Beta, die noch nicht auf einem echten Mac ausprobiert wurde. Siehe [Can I use it on a Mac?](faq.md#can-i-use-it-on-a-mac)

| Was du siehst | Warum | Was zu tun ist |
|---|---|---|
| "No Mac download for this chip yet" | Dieses Release hat keine Mac-Dateien | Nutze das neueste Release; Mac-Dateien sind ab 2.0.6 enthalten. |
| Die App öffnet sich auf einem Apple-Silicon-Mac nicht | Der Build ist für Intel und braucht Rosetta | Im Terminal: `softwareupdate --install-rosetta` |
| Die Aufnahme startet nicht | ffmpeg ist nicht installiert | Im Terminal: `brew install ffmpeg` (Homebrew gibt es auf brew.sh). |
| Das Aufnehmen der App schlägt fehl, oder das Bild ist schwarz | Der Mac darf den Bildschirm nicht aufnehmen | System Settings → Privacy & Security → Screen Recording → erlaube TT HostKit, starte dann erneut. |
| Eine heruntergeladene .dmg wird blockiert | Sie ist nicht signiert | Installiere stattdessen mit der Zeile im Terminal. |
| Die App hat sich beim Verlassen des Präsentationsmodus von selbst geschlossen | In 2.2.3 behoben | Aktualisiere auf die neueste Version. Das wurde nur in automatisierten Mac-Prüfungen beobachtet. |

## Einstellungen zurücksetzen

Schließe die App, benenne `%APPDATA%\TTHostKit\settings.json` um (auf einem Mac: `~/Library/Application Support/TTHostKit/settings.json`) und starte die App erneut. Deine Accounts, Aufnahmen und dein Verlauf stehen nicht in dieser Datei und werden nicht angetastet.

## Ein Problem melden

[Öffne ein Issue](https://github.com/tthostkit/tthostkit/issues/new/choose) und nenne dabei:

1. die App-Version, aus **About**;
2. Windows oder Mac und deren Version;
3. was du getan hast, was du erwartet hast und was stattdessen passiert ist;
4. die letzten 50 Zeilen von `Logs\tthostkit.log`. Entferne alle Benutzernamen, die nicht öffentlich werden sollen.
