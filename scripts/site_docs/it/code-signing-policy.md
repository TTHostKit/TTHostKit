# Politica di firma del codice

**Stato: l'installer non è ancora firmato per Windows.** TT HostKit si sta preparando a fare domanda alla
SignPath Foundation per la firma del codice gratuita per i progetti open source. Finché non sarà accettata,
`TTHostKit-Setup.exe` non è firmato, Windows mostra l'avviso "Windows ha protetto il PC" e
ogni versione pubblica i checksum SHA-256, così che si possa verificare un download.

**La copia del Microsoft Store è firmata.** Dalla versione 2.2.4 ogni versione crea anche un pacchetto per il Microsoft Store (MSIX) dallo stesso codice sorgente. Lo Store firma quel pacchetto, quindi una copia installata dallo Store si apre senza l'avviso. L'installer su GitHub non cambia ed è ancora non firmato.

Inoltre, dalla versione 2.2.0 l'app verifica i propri aggiornamenti: l'elenco dei checksum della versione è
firmato con una chiave che appartiene a questo progetto, e l'app rifiuta un aggiornamento il cui elenco non sia
firmato con quella chiave. Non è un certificato di firma del codice di Windows e non fa sparire l'avviso.
Vedi [La chiave di aggiornamento del progetto](#the-projects-own-update-key).

Quando il progetto sarà accettato, le versioni riporteranno questa dichiarazione:

> Free code signing provided by SignPath.io, certificate by SignPath Foundation

Il certificato appartiene alla SignPath Foundation, quindi Windows mostrerà **SignPath Foundation**
come autore dell'installer.

## Cosa viene firmato

Solo `TTHostKit-Setup.exe`, l'installer, creato dal codice sorgente in
[tthostkit/tthostkit](https://github.com/tthostkit/tthostkit). Contiene i file di questo progetto
e niente di altri; l'elenco completo è nelle
[note sui componenti di terze parti](https://github.com/tthostkit/tthostkit/blob/main/THIRD-PARTY-NOTICES.md).

## La chiave di aggiornamento del progetto

`SHA256SUMS.txt`, l'elenco dei checksum dei file Windows di una versione, viene firmato durante la build
con una chiave Ed25519. La firma è pubblicata accanto, come `SHA256SUMS.txt.sig`. La parte
privata è un segreto del repository GitHub, usato solo dalla build; la parte pubblica è nell'app
(`tthostkit/update_key.py`). Prima di installare un aggiornamento l'app controlla la firma sull'elenco,
poi il download rispetto all'elenco, e non installa nulla se uno dei due controlli fallisce.

Dalla versione 2.2.0 l'elenco dei checksum dei file per Mac (`SHA256SUMS-mac-*.txt`) è firmato
nello stesso modo, con la firma accanto. Nessuno controlla quella firma al posto tuo: c'è per
chi vuole verificare a mano un download per Mac.

Cosa non copre: l'installer scaricato a mano da una persona, le righe di installazione per Windows e Mac
(controllano solo il checksum) e un git clone. Non può nemmeno proteggere da chi
si sia impadronito del repository stesso.

## Come viene creata una versione

1. Un tag di versione (per esempio `v2.0.4`) viene inviato al repository.
2. GitHub Actions esegue [`build-installer.yml`](https://github.com/tthostkit/tthostkit/blob/main/.github/workflows/build-installer.yml)
   su un runner Windows ospitato da GitHub. Nulla viene creato su un computer personale.
3. La build comprime in zip i file tracciati da git e compila l'installer. Poi installa il risultato
   in una cartella temporanea, vi esegue i test dell'app e lo disinstalla.
4. Dopo l'accettazione, la stessa esecuzione invierà l'installer a SignPath. Una richiesta di firma viene
   approvata a mano per ogni versione, e SignPath verifica che il file provenga da questa build di
   questo repository.
5. La stessa esecuzione allega l'installer, lo zip, i loro checksum SHA-256, la firma di
   quell'elenco e gli script di installazione a una bozza di versione GitHub per il tag. L'unico passaggio fatto da una persona è leggere quella bozza e pubblicarla;
   nessun file viene scaricato e ricaricato a mano.

## Ruoli del team

| Ruolo | Chi |
|---|---|
| Committer e revisori | [Proprietari dell'organizzazione TTHostKit](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |
| Approvatori | [Proprietari dell'organizzazione TTHostKit](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |

Il progetto ha un solo responsabile, KIT ([@kit.surii](https://www.tiktok.com/@kit.surii)), che scrive
il codice, rivede ogni contributo di chiunque altro prima che venga unito e approva ogni
richiesta di firma. Tutti quelli con accesso usano l'accesso a più fattori su GitHub e su SignPath.

## Informativa sulla privacy

TT HostKit non ha account né un server proprio e non invia a nessuno telemetria, analisi o
report di arresto anomalo. Ciò che salva resta sul PC dell'utente.

Per fare il suo lavoro si collega a quanto segue, e a nient'altro:

- **TikTok**, per controllare gli account aggiunti dall'utente, riprodurre e registrare le live e leggere la chat live.
- **Un servizio di firma (Euler Stream)** usato dalla libreria open source TikTokLive per aprire la
  connessione alla chat live. Riceve il nome utente della live a cui ci si sta collegando.
- **GitHub**, una volta al giorno per impostazione predefinita, per vedere se esiste una versione più recente; si può disattivare
  in Settings → Updates. Anche il Python package index (PyPI): quando l'app si aggiorna da sola, e
  una volta al giorno per impostazione predefinita per tenere aggiornati gli strumenti di download, cosa che si può disattivare nello stesso punto.
- **ntfy.sh**, solo se l'utente attiva le notifiche sul telefono. È disattivato per impostazione predefinita.
- **Discord o Telegram**, solo se l'utente imposta avvisi per un team con il proprio webhook o
  bot. È disattivato per impostazione predefinita e viene inviato solo il testo degli avvisi scelti.

L'app per il telefono, anch'essa disattivata per impostazione predefinita, è servita dal PC dell'utente ai dispositivi della
sua rete e non invia nulla a internet.

La dichiarazione completa è nella [pagina sulla privacy](https://tthostkit.github.io/privacy.html) e
l'installer vi rimanda prima di installare qualsiasi cosa.

## Installazione e rimozione

L'installer dice cosa aggiungerà (collegamenti e avvio con Windows, ciascuno con la propria casella)
prima di fare qualsiasi cosa, non richiede diritti di amministratore e registra un programma di disinstallazione
in Windows Settings → Apps. La disinstallazione conserva le registrazioni, i dati e le impostazioni dell'utente.

## Segnalare un problema

Se ritieni che un file firmato per questo progetto violi le regole di SignPath, scrivi a
support@signpath.io. Per qualsiasi altra cosa, [apri una segnalazione](https://github.com/tthostkit/tthostkit/issues).
