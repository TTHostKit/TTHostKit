# Rozwiązywanie problemów

## Zacznij tutaj: trzy sprawdzenia, które rozwiązują większość problemów

1. **Zajrzyj do Logs.** About → **Open logs** (lub Ctrl+Shift+G) mówi zwykłymi słowami, co zawiodło i dlaczego. Pliki są w `<data folder>\Logs`.
2. **Sprawdź dół paska bocznego.** Mówi, czy aplikacja obserwuje, jest wstrzymana, offline, czy ograniczana przez TikToka.
3. **Sprawdź wersję.** **About** ją pokazuje i ma przycisk aktualizacji. Wiele usterek jest już naprawionych w najnowszej wersji.

Znajdź swój problem poniżej według miejsca, w którym występuje. Każdy wiersz mówi, co widzisz, dlaczego i co zrobić.

- [Instalacja i uruchamianie](#installing-and-starting)
- [Język](#language)
- [Łączenie z TikTokiem](#connecting-to-tiktok)
- [Alerty na komputerze](#alerts-on-the-pc)
- [Alerty na telefonie](#alerts-on-your-phone)
- [Aplikacja na telefon](#the-phone-app)
- [Nagrywanie](#recording)
- [Oglądanie i powtórki](#watching-and-replay)
- [Osoby, listy i liczby](#people-lists-and-numbers)
- [Pamięć](#storage)
- [Aktualizacja](#updating)
- [Na Macu](#on-a-mac)
- [Resetowanie ustawień](#reset-the-settings)
- [Zgłoś problem](#report-a-problem)

## Instalacja i uruchamianie

| Co widzisz | Dlaczego | Co zrobić |
|---|---|---|
| Niebieskie okno: **Windows protected your PC** | Instalator nie jest podpisany płatnym certyfikatem, więc Windows ostrzega o nim jak o każdym nowym programie małego twórcy | Kliknij **More info**, potem **Run anyway**. Plik możesz wcześniej sprawdzić: zobacz "Check your download" na [stronie pobierania](https://tthostkit.github.io/download.html). |
| Linia PowerShell pobrała wszystko, a potem nic się nie skonfigurowało | Starsza kopia linii instalacyjnej nie mogła uruchomić konfiguracji na komputerze z domyślną polityką skryptów Windows | Uruchom tę samą linię ponownie: teraz uruchamia konfigurację w sposób, który ta polityka dopuszcza, i mówi wprost, jeśli któryś krok zawiedzie. |
| Instalacja wydaje się zawieszona na kilka minut | Pierwsza instalacja pobiera części, na których działa aplikacja | Zostaw ją. Potrzebuje internetu i zwykle trwa kilka minut. |
| Aplikacja się nie uruchamia | Jej pliki lub pakiety są uszkodzone | Uruchom instalator ponownie; naprawi aplikację i zachowa Twoje dane oraz ustawienia. Potem zajrzyj do `Logs\tthostkit.log`. |
| Ikona na pulpicie nic nie robi albo są dwie | Twój pulpit jest współdzielony między komputerami przez OneDrive, a ikona powstała na innym komputerze | Użyj ikony o nazwie **TT HostKit (this PC's name)** albo wpisu w menu Start. Od wersji 2.0.6 instalator daje każdemu komputerowi własną ikonę. |
| Aplikacja się otwiera, ale nie pokazuje kont ani danych | Czyta inny folder danych | Settings → Storage → **Data folder**: puste oznacza domyślny. Wskaż z powrotem folder z Twoimi danymi i uruchom ponownie. |
| Strona, której używałem, zniknęła z menu | Została ukryta przez **Show these areas** | Settings → Essentials → **Show these areas**: włącz ją z powrotem. Nic nie zostało usunięte. |
| Logs nie ma w menu | Przeniesiono go do About | About → **Open logs** albo Ctrl+Shift+G. |
| Ctrl+cyfra otwiera inną stronę niż dawniej | Numery podążają za menu, które zyskało Recordings | Ctrl+1 do Ctrl+9 to Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings; Ctrl+0 to About. |
| Okno się zamyka, ale aplikacja nadal działa | To ustawienie **Close button hides to tray** | Kliknij prawym przyciskiem ikonę w zasobniku → **Quit** albo wyłącz to ustawienie w Settings → General. |

## Język

| Co widzisz | Dlaczego | Co zrobić |
|---|---|---|
| Aplikacja jest w języku, którego nie rozumiem | Język wybrano przez pomyłkę albo aplikacja przejęła język komputera | Kliknij prawym przyciskiem ikonę w zasobniku → pozycję z globusem, która kończy się na "· Language" → **English**, pierwszy na liście. Albo otwórz Settings → General: przycisk **English** obok pierwszego ustawienia jest zawsze zapisany po angielsku. Aplikacja zmienia się od razu. |
| Litery wyświetlają się jako puste kwadraty | Komputer nie ma czcionki dla tego pisma. Windows 11 ma ją dla każdego języka aplikacji; starszy Windows może nie mieć | Wróć do angielskiego jak w wierszu wyżej. Dodanie języka w Windows Settings → Time & language może zainstalować jego czcionki; wtedy wybierz go ponownie. [Zgłoś to](#report-a-problem), podając język i wersję Windows. |
| Część tekstu nadal jest po angielsku | Czat, nazwy i nazwy prezentów są pokazywane tak, jak wysyła je TikTok; kilka przycisków systemowych (Yes, No, Cancel) i wpisywane słowa kluczowe zostają po angielsku; pomoc i strona są tylko po angielsku | Tak ma być. Całe zdanie aplikacji pozostawione po angielsku to brakujące tłumaczenie: [zgłoś je](#report-a-problem). Zobacz [Why is some text still in English?](faq.md#why-is-some-text-still-in-english) |
| Tłumaczenie jest błędne albo brzmi dziwnie | Tłumaczenia powstały maszynowo i nie przeczytali ich jeszcze rodzimi użytkownicy języka | [Zgłoś to](#report-a-problem) albo popraw sam: zobacz [A translation is wrong. How do I fix it?](faq.md#a-translation-is-wrong-how-do-i-fix-it) |
| Okno zostało w starym języku po jego zmianie | Okno otwarte samodzielnie (powtórka, co-pilot, podgląd live'a) zachowuje swój tekst | Zamknij to okno i otwórz je ponownie. |
| Stary alert w Activity jest w innym języku | Alerty są zapisywane w języku, w którym powstały | Tak ma być. Nowe alerty używają nowego języka. |
| Aplikacja na telefon jest w innym języku niż komputer | Na tym telefonie wybrano język | Na telefonie: More → Language → **Same as the PC**. |
| Ustawienie ignoruje wpisane przeze mnie słowo | Tam, gdzie ustawienie wymienia słowa kluczowe do wpisania, rozumie tylko pokazane angielskie słowa | Wpisz angielskie słowo pokazane w jednolinijkowej pomocy ustawienia. |

## Łączenie z TikTokiem

| Co widzisz | Dlaczego | Co zrobić |
|---|---|---|
| Pasek boczny mówi **Offline - TikTok unreachable** | VPN jest wyłączony albo TikTok jest zablokowany w Twojej sieci | Połącz VPN albo ustaw proxy w Settings → Network. Sprawdzanie wznawia się samo. |
| Konto pokazuje **Issue** | Zła nazwa użytkownika, konto usunięto lub zbanowano albo tymczasowa blokada | Otwórz konto, by przeczytać ostatni problem, potem naciśnij **Check now**. Jeśli nazwa użytkownika się zmieniła, dodaj konto ponownie pod nową nazwą. |
| Każde konto zawodzi przy sprawdzaniu profilu lub postów | TikTok zmienił swoją stronę | About → **Update download tools**, potem uruchom ponownie. Jeśli to trwa, [zgłoś to](#report-a-problem). |
| Pasek boczny lub konto mówi **TikTok is limiting checks** | TikTok na razie odpowiada bez danych, zwykle po wielu zapytaniach z Twojego łącza | Nic do zrobienia: te sprawdzenia odpoczywają 15 minut, potem dłużej, i wznawiają się same. Odpoczynek jest pamiętany po ponownym uruchomieniu aplikacji, więc restart go nie skraca. Live'y, czat i nagrywanie zwykle nadal działają. Jeśli to się powtarza, zwiększ interwały w Settings → Monitoring. |
| Zbyt wiele zapytań albo strony sprawdzające, czy jesteś botem | Interwały są za krótkie jak na liczbę kont | Zwiększ interwały w Settings → Monitoring. |
| **Add account** mówi "Not a username" | Akceptowane są tylko @username i linki tiktok.com/@name | Wklej nazwę użytkownika (litery, cyfry, _ i ., od 2 do 24 znaków) albo link do profilu. Link do jednego filmu ani link udostępniania nie zadziała. |
| Konto mówi, że **is private now** | Jego właściciel ustawił je jako prywatne | Dopóki jest prywatne, nic nie można odczytać. Aplikacja dalej cicho sprawdza i wznowi pracę, jeśli konto znów stanie się publiczne. |

## Alerty na komputerze

| Co widzisz | Dlaczego | Co zrobić |
|---|---|---|
| W ogóle brak wyskakujących okien | Windows Do Not Disturb lub Focus jest włączone albo wyskakujące okna są wyłączone dla tej aplikacji | Windows Settings → System → Notifications → **TT HostKit**: On. W aplikacji sprawdź Settings → Notifications oraz czy **Quiet** na dole paska bocznego nie jest włączone. |
| Brak wyskakujących okien dla jednego konta | Alerty są wyłączone dla tego konta | Otwórz konto → jego ustawienia → **Alerts on**. |
| Wyskakujące okna przychodzą bez dźwięku | **Toast sound** jest wyłączony albo dźwięk ustawiono na brak | Settings → Notifications → **Toast sound** i **Which sound**. |
| Mój własny plik dźwiękowy się nie odtwarza | Plik został przeniesiony albo nie jest plikiem .wav | Wybierz go ponownie w Settings → Notifications → **My own sound file**. Brakujący plik zastępuje dźwięk Windows. |
| W nocy nic nie przychodzi | Ciche godziny | Settings → Notifications → **Quiet**. |
| Alerty głosowe nic nie mówią | Co-pilot jest zamknięty, alerty głosowe są wyłączone lub wyciszone albo komputer nie ma zainstalowanego głosu | Alerty głosowe działają tylko wtedy, gdy co-pilot jest otwarty dla tego live'a. Kliknij przycisk głośnika w co-pilocie. Bez zainstalowanego głosu wybierz dźwięki albo dodaj głos w ustawieniach mowy Windows. |
| Nic nie przychodzi na Discord ani Telegram | Kanał jest wyłączony, link lub token jest zły albo ten alert nie jest zaznaczony | Settings → Notifications → **Alerts for a team** → **Send a test message**. Potem zaznacz alert w kolumnie Discord lub Telegram tabeli Events, w Advanced. Do not disturb, ciche godziny i "Alerts on" konta też je wstrzymują. |

## Alerty na telefonie

Pełny przewodnik z konfiguracją to [TT HostKit na telefonie](phone.md#part-1-phone-alerts).

| Co widzisz | Dlaczego | Co zrobić |
|---|---|---|
| Test nigdy nie przychodzi | Telefon nie subskrybuje tego kanału | Settings → Notifications: zeskanuj kod ponownie w aplikacji ntfy, włącz **ntfy push to phone**, naciśnij **Send test to phone**. |
| Test przychodzi, prawdziwe alerty nie | Przełącznik telefonu dla tego zdarzenia jest wyłączony | Settings → Notifications: włącz kolumnę telefonu dla zdarzeń, które chcesz. |
| Alerty przychodzą z opóźnieniem na Androidzie | Telefon usypia ntfy, żeby oszczędzać baterię | Android Settings → Apps → ntfy → Battery → **Unrestricted**. |
| Alerty przestały przychodzić po **New topic** | Telefon nadal słucha starego kanału | Zeskanuj nowy kod. |

## Aplikacja na telefon

Pełny przewodnik z parowaniem to [TT HostKit na telefonie](phone.md#part-2-the-phone-app).

| Co widzisz | Dlaczego | Co zrobić |
|---|---|---|
| Strona nigdy się nie ładuje na telefonie | Różne sieci, zapora lub VPN | To samo Wi-Fi co komputer (nie dane mobilne, nie sieć guest). Zezwól **Python** w sieciach **Private** w Windows Firewall. Jeśli komputer używa VPN, włącz jego "allow local network access". |
| Pojawia się **Pair this phone** | Ten telefon nie ma klucza albo klucz zmieniono | Zeskanuj kod w Settings → Phone app. |
| Działało wczoraj, dziś nie | Komputer jest uśpiony, aplikacja zamknięta albo adres komputera się zmienił | Obudź komputer, otwórz aplikację, zeskanuj kod ponownie. |
| Settings mówi, że **could not start on this port** | Inny program używa portu | Settings → Phone app → **Port**: spróbuj 8788. |
| Pomocnik widzi **View only** i brak przycisków | Dodano go z dostępem tylko do podglądu | Settings → Phone app → People who can connect → **Full access** przy jego imieniu. |
| Notatki o widzach nie pokazują się na telefonie | Zostają na komputerze, dopóki ich nie udostępnisz | Settings → Phone app → Advanced → **Show notes about viewers in the phone app**. Wszyscy sparowani będą mogli je wtedy czytać. |
| **Send to phone** mówi "Not ready to send" | Aplikacja na telefon jest wyłączona lub nie działa | Settings → Phone app: włącz ją i sparuj telefon raz. |
| Nagranie nie odtwarza się na telefonie | To nie jest MP4 albo telefon nie potrafi go zdekodować | Settings → Live → **Recording format** → MP4 dla przyszłych nagrań. To odtwórz na komputerze. |

## Nagrywanie

| Co widzisz | Dlaczego | Co zrobić |
|---|---|---|
| Nagrywanie się nie zaczyna | Brakuje ffmpeg | Uruchom `winget install Gyan.FFmpeg` w PowerShell albo ustaw jego ścieżkę w Settings → Live. Na Macu: `brew install ffmpeg`. |
| Nagrywanie się nie zaczyna w kopii z Microsoft Store | Kopia ze Store nigdy sama nie instaluje ffmpeg | Uruchom raz `winget install Gyan.FFmpeg` w PowerShell, potem uruchom aplikację ponownie. |
| Live'y nie są nagrywane automatycznie | Auto-record jest wyłączony | Settings → Live → **Auto-record lives** albo włącz go dla jednego konta w ustawieniach tego konta. Recordings → **Status and missed lives** mówi, które konta są nagrywane i dlaczego pozostałe nie. |
| Nie wiem, czy live został nagrany | Aplikacja prowadzi listę | Recordings → **Status and missed lives** wymienia każdy live, który nie został nagrany lub tylko w części, z powodem, oraz czasy, gdy aplikacja nie mogła sprawdzać. |
| Wymieniono "May have been missed", ale nikt nie był na żywo | Aplikacja wie tylko, że przez dwadzieścia minut lub dłużej nie mogła sprawdzać | Nic do zrobienia. Mówi, kiedy aplikacja nie obserwowała, a nie że live się odbył. |
| Nagrywanie kończy się po kilku godzinach | Osiągnięto maksymalną długość nagrania | Settings → Live → **Maximum recording length**. Można ustawić dla każdego konta. |
| Stare nagrania znikają | Ustawiono **Recordings to keep per account** albo reguła czyszczenia je usuwa | Settings → Live: 0 zachowuje wszystkie. About → Manage data pokazuje reguły czyszczenia. Oznacz nagranie jako **Keep for ever** na stronie Recordings, a nic go nie usunie. |
| **Clip with captions…** nie ma albo mówi, że ffmpeg tego nie potrafi | Live nie ma nagrania albo ten ffmpeg nie ma filtra napisów | Klipy wymagają nagrania tego fragmentu. Zainstaluj pełny ffmpeg: `winget install Gyan.FFmpeg`. |
| Nagrania są bardzo duże | Są zachowywane dokładnie tak, jak wysłał je TikTok | Settings → Live → **Make recordings smaller**. Aplikacja zmniejsza każde po live'ie. |
| Live się nie nagrał, a Logs pokazuje błąd ze starej wersji | Zainstalowana kopia jest nieaktualna | About → aktualizacja albo uruchom najnowszy instalator. |

## Oglądanie i powtórki

| Co widzisz | Dlaczego | Co zrobić |
|---|---|---|
| Podgląd pokazuje **Can't play this stream** | Adres strumienia wygasł albo live się skończył | Zamknij podgląd i otwórz go ponownie. |
| Powtórka ma czat, ale nie ma wideo | Ten live albo jego część nie był nagrywany | Włącz auto-record, aby w przyszłości zachować wideo. Czat, prezenty i liczby są zapisywane dla każdego live'a, do którego aplikacja dołączy (Settings → Live → **Auto-connect to live chat**). |
| Gość jest pokazany jako **Guest #123456** | TikTok podaje gości tylko jako numery | Nazwa uzupełnia się, gdy napiszą na czacie, polubią lub trafią do rankingu, i od tej pory w każdym live'ie. |
| Pasek bitwy pokazuje **Host 1234**, a nie nazwę | Aplikacja dołączyła w trakcie bitwy; TikTok nazywa hostów, gdy bitwa się zaczyna | Nazwy pojawiają się, gdy zacznie się następna bitwa, i są zapamiętane dla tego live'a. |
| Brak wyniku bitwy lub gry w powtórce starego live'a | Wyniki nie były zapisywane przed wersjami 1.4.0 (bitwy) i 1.5.0 (punkty z wieloma gośćmi) | Live'y zapisane od tamtej pory je mają. |
| Okno miga przy pierwszym otwarciu Browse | Stara wersja | Zaktualizuj: naprawiono to w 2.0.3. |

## Osoby, listy i liczby

| Co widzisz | Dlaczego | Co zrobić |
|---|---|---|
| Lista obserwujących jest krótsza niż liczba na profilu | TikTok wydaje tylko część dużej listy, około 10000 osób | Tak ma być. Aplikacja zachowuje wszystkich, których dostała, i nikogo nie oznacza jako odchodzącego, chyba że wróciła prawie cała lista. |
| Lista kończy się na 100 wierszach | Długie listy ładują się po 100 | Naciśnij **Show more** pod listą. |
| Kwoty pieniężne wyglądają źle | Wartość diamentu to szacunek, który możesz ustawić | Settings → Insights & clips → **Value of one diamond** i **Currency symbol**. Każde konto może mieć własne. |
| Widok analityki mówi, że nie ma nic do pokazania | Brak live'ów w wybranym okresie | Wybierz dłuższy okres u góry Analytics. |
| Brakuje przycisków lub kart Analytics | Okno jest wąskie | Są pod **More**, **More views** lub **More lenses** na końcu każdego rzędu. |
| Plik z TikTok Studio importuje złe liczby | Aplikacja źle zgadła kolumnę; nazwy kolumn w TikToku bywają różne | **Remove imported numbers…**, zaimportuj ponownie i ustaw każdą kolumnę sam w podglądzie. |
| Panel jest ściśnięty do cienkiego paska | Stary zapisany separator | Przeciągnij przerwę między panelami. Od 2.2.0 ściśnięty panel nie jest już zapamiętywany. |

## Pamięć

| Co widzisz | Dlaczego | Co zrobić |
|---|---|---|
| Dysk się zapełnia | Nagrania się sumują | About → **Manage data**: usuń nagrania starsze niż pewna liczba dni albo ogranicz ich łączny rozmiar. Zobacz też **Make recordings smaller** i **Recordings to keep per account**. |
| Usunąłem konto, ale jego pliki zostały | Przy usuwaniu pole **Also remove its library** było niezaznaczone | Pliki są w folderze danych w Recordings, Downloads i ChatLogs, w folderze z nazwą konta. Usuń te foldery albo dodaj konto ponownie i usuń je z zaznaczonym polem. |
| Komunikat mówi, że **database was restored from a backup** | Plik z listami (konta, live'y, aktywność) został uszkodzony, na przykład przez przerwę w zasilaniu lub pełny dysk | Nic do zrobienia. Najnowsza dzienna kopia została wstawiona na jego miejsce, a uszkodzony plik zachowano obok. Nagrania i pliki czatu są osobne i nie są dotknięte; wszystko, co znalazło się na listach po kopii z tamtego dnia, brakuje. |
| Chcę starszą kopię bazy danych | Aplikacja trzyma jedną na dzień przez tydzień | Zamknij aplikację. W folderze danych `Backups` zawiera po jednym pliku na każdy dzień, z datą w nazwie (`tthostkit-<date>.sqlite3`; kopia zrobiona przed wersją 2.2 zaczyna się od starszej nazwy i działa tak samo). Skopiuj wybraną na `tthostkit.sqlite3` w folderze danych, potem uruchom aplikację. |
| `Backups` zawiera parę plików kończących się na `-wal` i `-shm`, których nie robiłem | Inna kopia aplikacji, uruchomiona, gdy widziała pusty folder danych, zostawiła swoje pliki pomocnicze obok Twojej bazy | Nic do zrobienia. Od wersji 2.2.1 aplikacja przenosi takie pliki pomocnicze do `Backups` i otwiera Twoją bazę bez nich, bo otwarcie obu razem mogło ją opróżnić. Nic nie jest usuwane, a własne pliki pomocnicze Twojej bazy zostają nietknięte. |
| Baza nazywa się `tthostkit.sqlite3`, a log `tthostkit.log`, a nie starymi nazwami | Wersja 2.2 je zmieniła | Aplikacja zmienia nazwy starych plików przy pierwszym uruchomieniu po aktualizacji. Jeśli plik jest wtedy używany, próbuje ponownie przy następnym uruchomieniu; nic nie ginie w międzyczasie. |
| Chcę wszystko na innym dysku | Folder danych można przenieść | Zamknij aplikację, przenieś folder, potem ustaw Settings → Storage → **Data folder** na jego nowe miejsce. |
| Chcę wszystko na innym komputerze | Jest do tego narzędzie | Settings → Storage → **Move to another PC**. Kopiuje raz i zastępuje listy na drugim komputerze; nie łączy. |
| Po imporcie pliku z innego komputera stare listy zniknęły | Import zastępuje konta, live'y, posty, aktywność i osoby | Baza sprzed tego jest w `Backups` folderu danych, z "replaced" w nazwie. Zamknij aplikację i skopiuj ją na `tthostkit.sqlite3`, aby wrócić. Nagrania i pliki czatu nie zostały ruszone. |

## Aktualizacja

| Co widzisz | Dlaczego | Co zrobić |
|---|---|---|
| Przycisk aktualizacji zawodzi | Pobieranie zostało przerwane albo nie zgadzało się z sumą kontrolną, albo nie dało się zainstalować pakietu | Nic nie ginie: nieudana aktualizacja przywraca starą wersję. Spróbuj ponownie albo uruchom najnowszy instalator. |
| "This release is not signed with the project's key; nothing was installed" | Aplikacja sprawdza podpis każdej aktualizacji, a ta go nie ma albo ma zły | Nic nie zainstalowano i nic nie ginie. Spróbuj później. Jeśli to trwa, nie instaluj tego wydania ręcznie: [zgłoś to](#report-a-problem). |
| Aplikacja wróciła do starej wersji po aktualizacji | Nowa wersja nie mogła się uruchomić na tym komputerze, więc aplikacja cofnęła aktualizację | Przez tydzień sama nie zainstaluje tej wersji ponownie. Sprawdź w Logs powód i [zgłoś to](#report-a-problem); **Install and restart** na stronie About próbuje ponownie, gdy tak zdecydujesz. |
| Aplikacja nadal pokazuje starą wersję | Nie została uruchomiona ponownie | Kliknij prawym przyciskiem ikonę w zasobniku → **Quit**, potem otwórz aplikację ponownie. |

## Na Macu

Wersja na Maca to beta, która nie była jeszcze wypróbowana na prawdziwym Macu. Zobacz [Can I use it on a Mac?](faq.md#can-i-use-it-on-a-mac)

| Co widzisz | Dlaczego | Co zrobić |
|---|---|---|
| "No Mac download for this chip yet" | To wydanie nie ma plików na Maca | Użyj najnowszego wydania; pliki na Maca są dołączane od 2.0.6. |
| Aplikacja nie otwiera się na Macu z procesorem Apple | Build jest na Intel i wymaga Rosetta | W Terminal: `softwareupdate --install-rosetta` |
| Nagrywanie się nie zaczyna | ffmpeg nie jest zainstalowany | W Terminal: `brew install ffmpeg` (Homebrew jest na brew.sh). |
| Nagrywanie aplikacji zawodzi albo obraz jest czarny | Mac nie ma zgody na nagrywanie ekranu | System Settings → Privacy & Security → Screen Recording → zezwól TT HostKit, potem zacznij ponownie. |
| Pobrany plik .dmg jest blokowany | Nie jest podpisany | Zainstaluj za pomocą linii z Terminal. |
| Aplikacja zamknęła się sama przy wyjściu z trybu prezentacji | Naprawiono w 2.2.3 | Zaktualizuj do najnowszej wersji. Widziano to tylko w zautomatyzowanych testach na Macu. |

## Resetowanie ustawień

Zamknij aplikację, zmień nazwę `%APPDATA%\TTHostKit\settings.json` (na Macu: `~/Library/Application Support/TTHostKit/settings.json`) i uruchom aplikację ponownie. Twoich kont, nagrań i historii nie ma w tym pliku i nie są ruszane.

## Zgłoś problem

[Otwórz zgłoszenie](https://github.com/tthostkit/tthostkit/issues/new/choose) i podaj:

1. wersję aplikacji, z **About**;
2. Windows lub Mac oraz jego wersję;
3. co zrobiłeś, czego oczekiwałeś i co się stało zamiast tego;
4. ostatnie 50 linii `Logs\tthostkit.log`. Usuń nazwy użytkowników, których nie chcesz upubliczniać.
