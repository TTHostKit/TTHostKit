# FAQ: jak zrobić…?

Krótkie odpowiedzi, pogrupowane według tego, co chcesz zrobić. Każda mówi, gdzie kliknąć.

Trzy rzeczy działają prawie wszędzie i warto poznać je najpierw:

1. **Strzałka i trzy kropki** na końcu wiersza: strzałka go otwiera, kropki otwierają jego menu. Kliknięcie prawym przyciskiem otwiera to samo menu.
2. **Ctrl+K** przenosi do dowolnego konta, widza, obserwującego, strony lub akcji po wpisaniu kilku liter.
3. **Najedź** na dowolny przycisk lub ustawienie, by zobaczyć jednowierszową podpowiedź.

## Spis treści

1. [Pierwsza konfiguracja](#1-getting-set-up)
2. [Konta](#2-accounts)
3. [Alerty](#3-alerts)
4. [Oglądanie live’a](#4-watching-a-live)
5. [Nagrywanie](#5-recording)
6. [Bitwy i gry](#6-battles-and-games)
7. [Odtwarzanie minionego live’a](#7-replaying-a-past-live)
8. [Ludzie: darczyńcy, widzowie i obserwujący](#8-people-gifters-viewers-and-followers)
9. [Liczby dla prowadzących](#9-numbers-for-hosts)
10. [Wyszukiwanie](#10-searching)
11. [Posty i relacje](#11-posts-and-stories)
12. [Klipy, rolki i eksporty](#12-clips-reels-and-exports)
13. [Poruszanie się po aplikacji](#13-getting-around)
14. [Miejsce, czyszczenie i prywatność](#14-storage-clean-up-and-privacy)
15. [Aktualizacje](#15-updates)
16. [Gdy coś jest nie tak](#16-when-something-is-wrong)
17. [O aplikacji](#17-about-the-app)
18. [Przechwytywanie i udostępnianie](#18-capturing-and-sharing)
19. [Analityka i raporty](#19-analytics-and-reports)
20. [Pomoce na żywo i narzędzia prowadzącego](#20-live-helpers-and-host-tools)
21. [Praca w zespole](#21-working-with-a-team)

---

## 1. Pierwsza konfiguracja

### Jak ją zainstalować?
Najprościej: pobierz [TTHostKit-Setup.exe](https://github.com/tthostkit/tthostkit/releases/latest/download/TTHostKit-Setup.exe), otwórz go i naciśnij **Install**. Windows pokaże niebieskie ostrzeżenie, bo plik nie jest podpisany płatnym certyfikatem: kliknij **More info**, potem **Run anyway**.

Albo wklej to do PowerShell i naciśnij Enter:

```powershell
irm https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.ps1 | iex
```

Instaluje aplikację, umieszcza ikonę na pulpicie i w menu Start oraz ją uruchamia. Zobacz [Pierwsze kroki](getting-started.md).

### Czy mogę jej używać na Macu?
Tak, jako **wersja beta, której nie wypróbowano jeszcze na prawdziwym Macu**. Jest budowana i testowana tylko na maszynach Mac z GitHuba, więc zgłaszaj, co znajdziesz. Otwórz **Terminal**, wklej tę linię i naciśnij Return:

```sh
curl -fsSL https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.sh | sh
```

Umieszcza TT HostKit w folderze Applications Twojego użytkownika, gdzie znajdą go Launchpad i Spotlight. Nie prosi o hasło i niczego innego nie instaluje. Uruchom tę samą linię ponownie, by zaktualizować. Aby usunąć aplikację, dopisz na końcu linii ` -s -- --uninstall`; Twoje nagrania, dane i ustawienia zostają.

Co jest inne na Macu:

- Aplikacja siedzi na **pasku menu** u góry ekranu, a nie w zasobniku.
- Alerty mają tytuł, tekst i dźwięk, ale bez przycisków i obrazka, a Mac wymienia je pod nazwą „Script Editor”. Pierwszy alert może poprosić o zgodę na powiadomienia.
- Nagrywanie wymaga **ffmpeg**, który nie jest instalowany za Ciebie. Z Homebrew: `brew install ffmpeg`.
- Nagrania samej aplikacji zawierają tylko dźwięk odtwarzaczy live’a, powtórek i postów.
- Przy pierwszym nagrywaniu aplikacji Mac prosi o zgodę, by TT HostKit nagrywał ekran: zezwól w System Settings → Privacy & Security → Screen Recording, a potem zacznij nagrywanie od nowa.
- Wersja jest dla Maców z Intelem. Mac z procesorem Apple uruchamia ją przez Rosetta, którą Apple proponuje zainstalować.
- **Start with Windows** nazywa się **Start at login**.

### Mam na pulpicie dwie ikony „TT HostKit” albo ikona nic nie robi. Dlaczego?
Twój pulpit jest współdzielony między komputerami przez OneDrive. Ikona utworzona na jednym komputerze wskazuje pliki tego komputera, więc na drugim nic nie robi. Od wersji 2.0.6 instalator zostawia ikonę drugiego komputera w spokoju i tworzy każdemu własną, o nazwie **TT HostKit (nazwa komputera)**. Użyj tej z nazwą tego komputera albo wpisu w menu Start, który nigdy nie jest współdzielony.

### Czy potrzebuję konta TikTok?
Nie. Wszystko działa na publicznych stronach bez logowania. Logowanie jest opcjonalne; zobacz [Jak zalogować się do TikToka?](#how-do-i-sign-in-to-tiktok)

### Jak sprawić, by startowała razem z Windows?
Settings → General → **Start with Windows**. **Start minimised to tray** decyduje, czy okno się otwiera, czy aplikacja startuje po cichu w zasobniku. Działa to także w kopii ze Microsoft Store.

### Jak sprawić, by działała dalej po zamknięciu okna?
Settings → General → **Close button hides to tray**. Gdy to jest wyłączone, zamknięcie okna zamyka aplikację. Aby zamknąć ją z zasobnika, kliknij ikonę w zasobniku prawym przyciskiem i wybierz **Quit**.

### Jak przełączać między ciemnym a jasnym motywem?
Kliknij **Light** lub **Dark** na dole paska bocznego albo wybierz Settings → General → **Theme**.

### Czy mogę używać aplikacji w swoim języku?
Tak, jeśli jest jednym z 26: angielski, gudżarati, nepalski, arabski, bengalski, chiński (uproszczony), chiński (tradycyjny), niderlandzki, filipiński, francuski, niemiecki, hindi, indonezyjski, włoski, japoński, koreański, malajski, polski, portugalski, rosyjski, hiszpański, tajski, turecki, ukraiński, urdu i wietnamski. Wybierz go w jednym z trzech miejsc:

1. na pierwszym ekranie konfiguracji, przy pierwszym uruchomieniu aplikacji;
2. Settings → General → **Language**;
3. kliknij prawym przyciskiem ikonę w zasobniku → **Language**.

Aplikacja zmienia się od razu, bez restartu, a aplikacja na telefon idzie za nią. Arabski i urdu są układane od prawej do lewej. Daty, liczby i liczby mnogie podążają za językiem. Okno, które jest już otwarte samo, takie jak powtórka czy co-pilot, pokaże nowy język po ponownym otwarciu. Zobacz [Język](user-guide.md#language) w podręczniku użytkownika.

### Jak wrócić do angielskiego?
Naciśnij przycisk z napisem **English** obok listy języków (Settings → General albo pierwszy ekran konfiguracji). Jest zawsze napisany po angielsku, z globusem. Albo kliknij prawym przyciskiem ikonę w zasobniku → **Language** → **English**, pierwszy wpis.

### Tłumaczenie jest błędne. Jak je poprawić?
Tłumaczenia powstały maszynowo i nie przeczytał ich jeszcze rodzimy użytkownik każdego języka, więc poprawki są mile widziane. Dwa sposoby:

1. [Otwórz zgłoszenie](https://github.com/tthostkit/tthostkit/issues) z językiem, tekstem takim, jak pokazuje go aplikacja, miejscem, gdzie się znajduje, i tym, co powinien mówić.
2. Zmień go sam: każdy język to jeden plik, `tthostkit/locale/<code>.json`, w którym obok każdego angielskiego tekstu stoi jego tłumaczenie. Popraw tekst i otwórz pull request. [Aplikacja w innych językach](translating.md#8-translating-a-language) zawiera kroki i zasady, na przykład by każdy `{placeholder}` zostawić bez zmian.

### Dlaczego część tekstu nadal jest po angielsku?
Kilka rzeczy zostawiono po angielsku lub w takiej postaci, w jakiej przyszły, celowo:

1. **Czat, nazwy, nazwy prezentów i tytuły live’ów** są pokazywane tak, jak wysyła je TikTok. Aplikacja nie tłumaczy tego, co napisali ludzie, a Twoje własne notatki zostają takie, jak je wpisałeś.
2. **Kilka przycisków samego systemu**, takich jak Yes, No i Cancel, zostaje po angielsku.
3. **Słowa kluczowe, które wpisujesz.** Gdy ustawienie każe wpisać słowo kluczowe z pokazanej listy, słowem kluczowym jest pokazane słowo angielskie: aplikacja rozumie tylko je.
4. **Nazwy** TT HostKit, TikTok, Discord, Telegram, ntfy i ffmpeg oraz nazwy plików i folderów.
5. **Strona internetowa, ta pomoc i instalator** są tylko po angielsku.
6. **Stare wpisy.** Alert, który już jest w Activity, zostaje w języku, w którym go napisano.

Jeśli całe zdanie samej aplikacji jest po angielsku, a reszta jest przetłumaczona, to brakuje tego tłumaczenia albo zostało odrzucone jako wadliwe: [zgłoś to](https://github.com/tthostkit/tthostkit/issues).

### Jak ukryć lub przypiąć pasek boczny?
Kliknij pinezkę na górze paska bocznego. Odpięty zmniejsza się do ikon i rozsuwa się po najechaniu.

### Jest za dużo ustawień. Które mają znaczenie?
Otwórz Settings → **Essentials**: dwa tuziny, których potrzebuje większość osób, na jednej stronie. Wszystko inne jest we własnej sekcji pod **Advanced**. Pole wyszukiwania przeszukuje każde ustawienie i mówi, ile znalazło.

### Jak ukryć części aplikacji, których nigdy nie używam?
Settings → Essentials → **Show these areas**. Wyłącz Browse, Analytics, Search, Activity, Recordings lub live co-pilot, a zniknie z menu. Nic nie jest usuwane; możesz je włączyć z powrotem w dowolnej chwili.

### Jak zobaczyć ponownie konfigurację pierwszego uruchomienia?
Settings → Essentials → **Run setup again**, na dole strony. Zmienia te same ustawienia co strona Settings.

### TikTok działa u mnie tylko przez VPN. Czy trzeba coś ustawić?
Połącz VPN, a aplikacja go użyje. Jeśli zamiast tego używasz proxy, wpisz je w Settings → Network → **Proxy**. Gdy TikTok jest nieosiągalny, pasek boczny pokazuje **Offline**, a sprawdzenia czekają zamiast kończyć się błędem.

### Jak zalogować się do TikToka?
1. Przejdź do Settings → **TikTok account** i naciśnij **Sign in to TikTok**.
2. Zaloguj się na własnej stronie TikToka, która otwiera się w aplikacji. Aplikacja nigdy nie widzi ani nie zapisuje Twojego hasła.
3. Opcjonalnie: włącz **Use my sign-in for checks**, by pobieranie i sprawdzenia używały Twojej sesji.

Wylogujesz się z tego samego miejsca.

---

## 2. Konta

### Jak widzieć wszędzie tylko jedno konto?
Wybierz je w przełączniku konta na górze dowolnej strony, obok Back. Każda strona pokazuje wtedy tylko to konto, aż naciśniesz **✕** obok przełącznika albo wybierzesz **All accounts**. Alerty nadal przychodzą dla każdego konta. Zobacz [Jedno konto albo wszystkie](user-guide.md#one-account-or-all-of-them).

### Jak dodać konto do obserwowania?
1. Otwórz **Accounts** i naciśnij **Add account**.
2. Wklej @username lub link do profilu. Możesz wkleić kilka naraz.

Przyjmowane są tylko nazwy użytkowników i linki do profili TikToka. Gdy wklejasz, pole mówi, które konta doda i które fragmenty nie są nazwą użytkownika. Pierwsze sprawdzenie jest ciche: istniejące posty są odnotowywane, nie ogłaszane.

### Jak trzymać konto na górze każdej listy?
Otwórz je i naciśnij **Pin** albo kliknij je prawym przyciskiem → **Pin to the top of every list**. Przypięte konta są pierwsze w każdej liście kont. **Unpin** w tych samych miejscach.

### Jak dodać kogoś, kogo widzę na liście?
Kliknij go prawym przyciskiem w dowolnym miejscu (darczyńca, obserwujący, gość, nazwa na czacie) i wybierz **Start watching this account**.

### Jak przestać obserwować konto?
1. Aby je wstrzymać, otwórz konto i wyłącz **Monitoring** albo kliknij je prawym przyciskiem i wybierz **Pause monitoring**.
*Zmiana w 2.3.1 (5 grudnia 2026): kosz jest teraz pod **More** → **Stop watching and remove…** przy koncie.*

2. Aby je usunąć, otwórz konto i naciśnij ikonę kosza. Okno liczy jego zapisane pliki; zaznacz **Also remove its library**, a trafią do Kosza. Folder z nagraniami oznaczonymi Keep for ever zostaje na miejscu.

### Jak sprawdzić konto od razu?
Otwórz je i naciśnij **Check now** albo kliknij je prawym przyciskiem i wybierz **Check now**. **F5** sprawdza każde konto.

### Jak dać jednemu kontu własne ustawienia?
*Zmiana w 2.3.1 (5 grudnia 2026): **Overrides** jest teraz pod **More** przy koncie, tutaj i w odpowiedziach poniżej.*

Otwórz konto i naciśnij **Overrides**. Możesz ustawić jego własne godziny sprawdzeń, nagrywanie, pobieranie i alerty. Ustawienia oznaczone **per account** na stronie Settings to te, które możesz nadpisać.

### Jak zobaczyć historię obserwujących konta?
Otwórz konto. Karta **Overview** ma wykres obserwujących; wybierz 24 godziny, 7 dni, 30 dni lub całość.

### Dlaczego konto pokazuje „Issue”?
Otwórz je i przeczytaj wiersz pod przyciskami. Zwykłe przyczyny to błędna nazwa użytkownika, konto, które stało się prywatne lub zostało usunięte, albo TikTok ograniczający na jakiś czas sprawdzenia. Zobacz [Gdy coś jest nie tak](#16-when-something-is-wrong).

---

## 3. Alerty

### Jak wyłączyć alerty dla jednego konta?
Accounts → wybierz konto → **Overrides** → **Notifications** → przełącz **Alerts on** na Custom i wyłącz. To konto nadal pojawia się w Activity; po prostu przestają przychodzić wyskakujące okienka i alerty na telefon.

### Jak dać jednemu kontu własny dźwięk alertu?
Accounts → wybierz konto → **Overrides** → **Notifications**. Przełącz **Which sound** na Custom i wybierz dźwięk Windows, **My own sound file** (plik .wav wybierany niżej) albo **No sound**. **Hear its alert** na górze go odtwarza. Dźwięk dla wszystkich innych jest w Settings → Notifications.

### Jak dostawać alerty na telefon?
1. Zainstaluj darmową aplikację **ntfy** z Play Store lub App Store.
2. W Settings → **Notifications** zeskanuj kod QR telefonem i stuknij Subscribe.
3. Włącz **ntfy push to phone** i naciśnij **Send test to phone**.

Jeśli test nie dotrze, zobacz [Alerty na telefonie: gdy coś jest nie tak](phone.md#phone-alerts-when-something-is-wrong).

### Czy mogę używać TT HostKit na telefonie?
Tak, w domowym Wi-Fi. Settings → **Phone app** → włącz **Phone app**, potem skieruj aparat telefonu na kod i otwórz link. Przeglądarka w telefonie pokazuje, kto jest na żywo, każdy zapisany live z nagraniem i czatem, darczyńców i analitykę, a także może rozpocząć nagrywanie. Nic nie jest instalowane i nic nie idzie do internetu. Przewodnik krok po kroku to [TT HostKit na telefonie](phone.md#part-2-the-phone-app).

### Czy aplikacja na telefon to osobna aplikacja? Czy mogę ją otworzyć na tablecie lub innym komputerze?
To dodatek do aplikacji na komputerze, a nie osobna aplikacja: komputer obserwuje i nagrywa, a dodatek to pokazuje. To strona internetowa, którą serwuje Twój komputer, więc otworzy ją każda nowoczesna przeglądarka w Twojej sieci domowej. Tablet skanuje kod jak telefon. Na innym komputerze naciśnij **Copy link** w Settings → Phone app, wyślij link sobie i otwórz go tam. Zobacz [Otwórz ją na tablecie lub innym komputerze](phone.md#open-it-on-a-tablet-or-another-computer).

### Jak sparować telefon?
1. Settings → **Phone app** → włącz **Phone app**. Jeśli Zapora Windows zapyta, zezwól w sieciach **Private**.
2. Podłącz telefon do tego samego Wi-Fi co komputer.
3. Skieruj aparat telefonu na kod na tej stronie i stuknij link.

Aby umieścić ją na ekranie głównym: w Chrome stuknij **⋮** → **Add to Home screen**; w Safari stuknij **Share** → **Add to Home Screen**.

### Mój telefon nie może otworzyć aplikacji na telefon. Dlaczego?
Prawie zawsze to jedna z trzech rzeczy: telefon jest w danych mobilnych albo w gościnnym Wi-Fi zamiast w Wi-Fi komputera; Zapora Windows go blokuje (zezwól **Python** w sieciach **Private**); albo VPN na komputerze ukrywa go przed Twoją siecią domową (włącz w VPN „allow local network access”). Każdy przypadek z rozwiązaniem jest w [Aplikacja na telefon: gdy coś jest nie tak](phone.md#the-phone-app-when-something-is-wrong).

### Czy ktoś inny może otworzyć moją aplikację na telefon?
Tylko z kluczem parowania i tylko z Twojej własnej sieci. Twój własny klucz jest w kodzie, który skanujesz: nie udostępniaj jego zdjęcia. Jeśli mógł wyciec, naciśnij **New key** w Settings → Phone app: to zmienia tylko Twój własny kod, więc telefony sparowane z nim skanują nowy, a osoby, które dodałeś, zachowują własne linki. Aby wpuścić pomocnika, nie oddawaj swojego kodu: [daj mu własny link](#how-do-i-let-a-helper-use-the-phone-app). Aplikacja na telefon nigdy niczego nie usunie, a przy wyłączonym **Let the phone make changes** może tylko patrzeć.

### Jak odtworzyć live na telefonie?
W aplikacji na telefon otwórz **Replays**, stuknij live oznaczony **Recorded** i naciśnij odtwarzanie. Czat, prezenty i bitwy przewijają się równo z wideo; stuknij dowolny wiersz, wyróżnienie lub gościa, by tam przeskoczyć. Nagrania zapisane jako MP4 odtwarzają się na telefonie.

### Jak wybrać, o czym dostaję alerty?
Settings → Notifications ma wiersz dla każdego rodzaju zdarzenia, z jednym przełącznikiem dla okienek Windows i jednym dla telefonu. Zdarzenia to: wejście na żywo, koniec live’a, nowy post, nowa relacja, gość dołączył, obserwowane konto jest gościem gdzie indziej, obserwowana osoba zauważona na widowni, słowo kluczowe powiedziane na czacie, zmiana pseudonimu, biogramu lub awatara, kamień milowy obserwujących, nagranie zakończone, live, który nie został nagrany, post, który wystrzelił, zaplanowany live zaraz się zacznie, post pobrany, powtarzające się błędy, aktualizacja aplikacji, tygodniowe podsumowanie. Niektóre wiersze są pod **Advanced** na tej stronie.

### Jak wyciszyć alerty na jakiś czas?
Kliknij **Quiet** na dole paska bocznego albo kliknij ikonę w zasobniku prawym przyciskiem i wybierz **Do not disturb**. Sprawdzenia trwają dalej; zatrzymują się tylko alerty.

### Jak dostać alert, gdy na czacie live’a padnie jakieś słowo?
Settings → Live → **Chat keywords to alert on**. Wpisz słowa oddzielone przecinkami, na przykład swoje imię albo „collab”. Przecinek z japońskiej, chińskiej, arabskiej lub urdu klawiatury działa tak samo jak zwykły.

### Jak dostać alert, gdy konkretna osoba pojawi się w czyimś live’ie?
Settings → **Guests & audience** → **Extra people to spot**. Wpisz ich @nazwy użytkowników. Osoby, które już obserwujesz, są wykrywane automatycznie. Aplikacja widzi osoby, które piszą na czacie, dają prezenty, lajkują, obserwują, udostępniają lub są w rankingu; nie widzi po nazwie cichych widzów, chyba że TikTok zgłosi ich wejście.

### Jak dostać alert, gdy ktoś dołączy do live’a jako gość?
Goście obserwowanych prowadzących są wykrywani automatycznie. Aby być informowanym o każdym gościu, włącz Settings → Guests & audience → **Alert on every guest**.

### Jak zmienić, jak szybko aplikacja coś zauważa?
*Poprawka z 5 grudnia 2026: od wersji 2.2.1 live’y są domyślnie sprawdzane co minutę, a nie co 2 minuty, jak mówi następny wiersz.*

Settings → **Monitoring**. Domyślnie live’y są sprawdzane co 2 minuty, profile co 15, posty co 20 i relacje co 30. Krótsze czasy przy wielu kontach grożą ograniczeniem przez TikToka.

W porze dnia, o której konto zwykle wchodzi na żywo (od pół godziny przed do godziny po, według jego live’ów z ostatnich czterech tygodni), sprawdzenia live’a idą dwa razy częściej, nigdy częściej niż co 30 sekund. Wyłączysz to w Settings → Monitoring → **Check more often near usual live times**. Pojedyncze nieudane sprawdzenie live’a jest ponawiane po 15 sekundach; po powtarzających się niepowodzeniach najdłuższe czekanie to 10 minut. Gdy TikTok jest całkiem nieosiągalny, aplikacja testuje połączenie co 20 sekund.

**Po aktualizacji do 2.2.1 moje odstępy się zmieniły.** Tam, gdzie Twoje ustawienia miały jeszcze stare wartości domyślne (120 sekund dla live’ów, 3600 sekund dla najdłuższego czekania, 60 sekund dla testu połączenia), jednorazowo przeszły na nowe. Wartość wybraną przez Ciebie zostawiono w spokoju i możesz przywrócić stare w Settings → Monitoring.

### Nie dostaję okienek w Windows. Dlaczego?
Sprawdź Windows Settings → System → Notifications → TT HostKit i wyłącz Do Not Disturb lub Focus. Potem naciśnij **Test Windows toast** w Settings → Notifications.

---

## 4. Oglądanie live’a

### Jak obejrzeć live?
1. Otwórz **Live**. Osoby, które są na żywo, są na górze listy.
2. Kliknij jedną. Wideo gra po lewej, a karty są po prawej.

Przycisk **Watch** pojawia się też na Dashboard, w alercie i w każdym menu prawego przycisku, gdy ktoś jest na żywo.

### Jakie są karty obok wideo?
| Karta | Co pokazuje |
|---|---|
| Chat | Komentarze, prezenty, obserwacje i dołączenia na bieżąco |
| Gifts | Każdy prezent, od najnowszego |
| Top gifters | Wszyscy, którzy dawali prezenty od połączenia aplikacji, z diamentami, prezentami i udziałem |
| Ranking | Własny ranking TikToka dla pokoju |
| People | Wszyscy widziani w pokoju i co każdy zrobił |
| Guests | Kto jest na ekranie z prowadzącym |
| Stats | Oglądających teraz, szczyt, widzowie łącznie, czas, komentarze, prezenty, diamenty, darczyńcy, obserwacje, lajki |

### Jak zobaczyć najlepszych darczyńców i pełne liczby całego nagranego live’a?
Otwórz powtórkę i wybierz kartę **Whole live**. Zawiera końcowe liczby, pełny ranking darczyńców, rozkład prezentów w czasie, największe prezenty, rodzaje prezentów, bitwy, gry i najaktywniejszych piszących. Na karcie **Top gifters** przełącz z **Up to this moment** na **Whole live**, by zobaczyć końcowy ranking.

### Dlaczego Top gifters różni się od Ranking?
Mierzą różne rzeczy. **Top gifters** to własne zliczenie diamentów z prezentów, które aplikacja zobaczyła po połączeniu. **Ranking** to ranking TikToka w punktach TikToka, który może obejmować dawanie sprzed dołączenia aplikacji. TikTok wysyła tylko swoich aktualnych kilku najlepszych; aplikacja zachowuje wszystkich, których oceniono w rankingu.

### Czy mogę zobaczyć wszystkich, którzy oglądają?
Żadne narzędzie nie wypisze każdego cichego widza. Karta **People** wypisuje wszystkich, których zgłasza TikTok: osoby, które piszą, dają prezenty, lajkują, obserwują, udostępniają, dołączają lub są w rankingu. Przefiltruj ją według Gifters, Chatters, Followed or shared, Likers lub Only watched.

### Jak sprawdzić kogoś z czatu?
Kliknij lub kliknij prawym przyciskiem jego nazwę na czacie. Menu oferuje jego profil, jego Gifter profile, jego komentarze i prezenty oraz Start watching.

### Jak oznaczyć moment, do którego chcę wrócić?
Naciśnij **Mark** w podglądzie albo **Ctrl+M**. Oznaczenia pokazują się jako wyróżnienia tego live’a.

### Jak otworzyć ich stronę na TikToku?
Naciśnij **Profile** albo przycisk kompasu w podglądzie. Otwiera się we własnej przeglądarce aplikacji (strona **Browse**).

### Jak sprawić, by podgląd otwierał się sam, gdy ktoś wejdzie na żywo?
Settings → Live → **Auto-open live viewer**. Użyj Overrides, by zrobić to tylko dla jednego konta.

---

## 5. Nagrywanie

### Jak sprawić, by nagrania zajmowały mniej miejsca?
Settings → Live → **Make recordings smaller**. Po zakończeniu live’a aplikacja koduje nagranie ponownie na wybranym poziomie: Light, Balanced, Strong, Smallest lub Custom z własnymi liczbami. Przez jakiś czas używa procesora i nigdy nie rusza nagrania, dopóki mniejsze nie jest gotowe. Aby zrobić to tylko dla jednego konta, ustaw to w Overrides → Live & recording tego konta.

### Jak zachować tylko kilka ostatnich nagrań konta?
Settings → Live → **Recordings to keep per account**. 0 zachowuje wszystkie. Przy 5 szóste od najnowszego i starsze trafiają do Kosza po każdym nowym nagraniu. Każde konto może mieć własną liczbę w swoich Overrides.

### Jak nagrać live?
Naciśnij **Record** w podglądzie. Przycisk wyraźnie pokazuje, że nagrywanie jest włączone. Naciśnij go ponownie, by zatrzymać.

### Jak nagrywać każdy live automatycznie?
Settings → Live → **Auto-record lives**. Aby nagrywać tylko niektóre konta, zostaw to wyłączone i włącz w **Overrides** każdego konta.

### Gdzie trafiają nagrania?
`Recordings\<username>` w Twoim folderze danych. W aplikacji: strona **Recordings** wypisuje każde nagranie każdego konta, a karta **Recordings** konta wypisuje jego własne. About → Locations pokazuje folder.

### Czego potrzebuję do nagrywania?
ffmpeg. Jeśli nagrywanie się nie zaczyna, uruchom `winget install Gyan.FFmpeg` albo ustaw ścieżkę w Settings → Live → **ffmpeg**.

Kopia ze Microsoft Store nigdy sama nie instaluje ffmpeg (aplikacje ze Store nie mogą pobierać programów), więc w tej kopii zainstaluj go raz powyższą linią.

### Jak sprawić, by nagrania nie zapełniały dysku?
1. Settings → Live → **Maximum recording length** i **Stop recording below free space**.
2. [Data management](#how-do-i-free-up-space) może usuwać nagrania starsze niż określona liczba dni albo trzymać nagrania poniżej pewnego rozmiaru.

### Czy mogę zrestartować aplikację podczas nagrywania?
Tak. Zamknięcie z zasobnika albo restart po aktualizacji najpierw kończy plik nagrania. Nowy plik zaczyna się, gdy aplikacja się połączy, a Replay łączy oba na jednej osi czasu.

### Gdzie zobaczyć każde nagranie?
Otwórz **Recordings** w menu (Ctrl+5): każde nagranie z każdego konta, od najnowszego. Szukaj według nazwy lub daty albo wybierz jedno konto. **Play** otwiera je z czatem i prezentami.

### Skąd wiem, że nagrywanie działa?
Recordings → **Status and missed lives**. Karta mówi **Recording**, **Armed** lub **Not armed** w jednym zdaniu, wypisuje, które konta są nagrywane same i dlaczego pozostałe nie, oraz pokazuje wolne miejsce na dysku nagrań.

### Jak mieć pewność, że nagranie nigdy nie zostanie usunięte?
Na stronie **Recordings** zaznacz je i naciśnij **Keep for ever** (jest też w menu trzech kropek i na karcie Recordings konta). Żadne czyszczenie go nie usunie, ani czatu i prezentów jego live’a, niezależnie od reguł, a „Recordings to keep per account” je pomija. Ręczne usunięcie najpierw pyta Cię o nie z nazwy.

### Skąd wiem, że live nie został nagrany?
Dostajesz alert, który mówi dlaczego, na przykład dysk był pełny albo nie znaleziono ffmpeg, a live jest wypisany w **Recordings → Status and missed lives** i na Dashboard. Live nagrany tylko częściowo też jest wypisany, z tym, czego brakuje.

### Aplikacja była wczoraj w nocy zamknięta. Czy ominął mnie live?
Aplikacja nie może tego wiedzieć, więc to mówi: konta, które nagrywasz, dostają notatkę „may have been missed” z godzinami, gdy była zamknięta, w Recordings → Status and missed lives. Jest ona dodawana tylko gdy aplikacji nie było przez dwadzieścia minut lub dłużej i nie ma na to alertu.

### Jak przenieść jedno nagranie na telefon?
Na stronie Recordings naciśnij trzy kropki przy nagraniu → **Send to phone…** i zeskanuj kod telefonem sparowanym z aplikacją na telefon, w tym samym Wi-Fi. Odtwarza się tam, a przeglądarka telefonu może je zapisać. W tym kodzie nie ma klucza, więc telefon, który nie jest sparowany, zostanie najpierw poproszony o parowanie. Aplikacja na telefon musi być włączona.

---

## 6. Bitwy i gry

### Jak zobaczyć wynik bitwy?
Otwórz live. Gdy prowadzący jest w bitwie, nad wideo pojawia się pasek wyniku z oboma wynikami, pozostałym czasem i najlepszymi wspierającymi każdej strony. Gdy bitwa się kończy, pokazuje wynik.

### A bitwy drużynowe?
Pasek traktuje każdą drużynę jako jedną stronę, nazwaną od jej prowadzących, z sumami drużyn i punktami każdego prowadzącego pod spodem. Przy trzech lub więcej prowadzących albo drużynach staje się listą rankingową. TikTok podaje nazwy prowadzących na początku bitwy, więc jeśli dołączysz w jej trakcie, prowadzący bez nazwy pokazuje się jako „Host” z końcówką swojego id do początku następnej bitwy.

### Co to jest tablica w live’ie z wieloma gośćmi?
Gdy na ekranie jest kilka osób, TikTok przyznaje każdej z nich punkty. Aplikacja pokazuje je jako tablicę rankingową nad wideo: wszyscy na ekranie, od najlepszego, z oznaczonym prowadzącym.

### Czy wyniki są zapisywane?
Tak, razem z czatem, od wersji 1.4.0 (bitwy) i 1.5.0 (punkty wielu gości). Replay pokazuje je w odtwarzanym momencie, a karta **Stats** minionego live’a wypisuje jego bitwy i gry. Live’y zapisane przez starsze wersje nie mają zapisanych wyników.

---

## 7. Odtwarzanie minionego live’a

### Jak odtworzyć miniony live?
1. Otwórz **Live** i wybierz konto (konta offline są wypisane pod tymi na żywo).
2. Wybierz **Past lives** i otwórz live: naciśnij strzałkę na końcu jego wiersza albo kliknij go dwukrotnie.
3. Karta **Replay** odtwarza nagranie z czatem i prezentami poruszającymi się równo z nim.

Możesz też otworzyć nagranie na stronie **Recordings** albo kliknąć prawym przyciskiem dowolny miniony live i wybrać **Replay with chat and gifts**.

### Co mogę zrobić w Replay?
1. Kliknij dowolny wiersz, by przeskoczyć tam wideo.
2. Użyj osi czasu: fiolet to nagrane, żółte znaczniki to największe prezenty, niebieskie to dołączający goście, czerwone oznaczają początek lub koniec bitwy. Wskaż okolice znacznika, by przeczytać, co to jest; kliknij, by przeskoczyć tuż przed nim. Legenda pod paskiem nazywa kolory.
3. Użyj tych samych kart co w live’ie. Każda pokazuje live takim, jakim był w odtwarzanym momencie, więc Top gifters i Ranking zapełniają się w miarę odtwarzania nagrania.
4. Filtruj czat według rodzaju albo go przeszukuj.
5. Zmień prędkość do 4×. **Space** odtwarza i wstrzymuje; **Left** i **Right** przesuwają o 10 sekund.

### Co jeśli live nie został nagrany?
Replay nadal działa. Przechodzi przez czat i prezenty na ich własnym zegarze, bez wideo.

### Gdzie jest lista najlepszych darczyńców całego live’a?
Otwórz miniony live i kliknij kartę **Gifts** obok Replay. **Top gifters** to pierwsza tabela. W samym Replay karta **Top gifters** pokazuje ranking do odtwarzanego momentu.

### Jak przeskoczyć prosto do prezentu, gościa lub wyróżnienia?
Kliknij go dwukrotnie na kartach **Gifts**, **People** lub **Stats** minionego live’a. Replay otwiera się w tym momencie.

### Jak zobaczyć liczby minionego live’a?
Karta **Stats** minionego live’a: czas na żywo, szczyt widzów, komentarze, diamenty, szacowane zarobki, nowi obserwujący, wykres minuta po minucie, bitwy, gry i wyróżnienia.

---

## 8. Ludzie: darczyńcy, widzowie i obserwujący

### Jak dowiedzieć się wszystkiego o jednym darczyńcy?
Kliknij go prawym przyciskiem na dowolnej liście i wybierz **Gifter profile**. Pokazuje:

1. jego segment (whale, regular, new, lapsed, one-time, occasional) i czy jego dawanie rośnie, czy słabnie;
2. diamenty, szacowaną wartość, miejsce i udział, live’y, w których dawał, średnią na live i największy prezent;
3. kiedy w live’ie zwykle daje i ile podczas bitew lub z gościem na ekranie;
4. tabelę live po live’ie i jego ulubione prezenty.

Wybierz na górze **All time**, 90, 30 lub 7 dni albo **One live**; każda liczba idzie za wyborem.

### Jak zobaczyć, kim są moi najwięksi wspierający?
Analytics → Gifters → **Gifters** wypisuje każdego darczyńcę z segmentem i trendem; filtruj według segmentu lub szukaj po nazwie. Gifters → **Supporters** wypisuje każdego, kto dawał prezenty lub pisał na czacie.

### Jak zobaczyć, kto daje więcej, a kto się wymyka?
Analytics → Gifters → Gifters ma listy **Rising**, **Slipping away** i **New gifters** oraz **Who comes back**: z darczyńców pierwszego razu w każdym live’ie, ilu dało ponownie.

### Jak znaleźć wspierających, którzy przestali przychodzić?
Analytics → Gifters → Supporters → **Gone quiet** wypisuje najlepszych wspierających, którzy ominęli Twoje ostatnie live’y. Ile, ustawisz w Settings → Insights & clips → **Gone quiet after**.

### Jak zachować prywatną notatkę o widzu?
Analytics → Gifters → Supporters → otwórz widza i pisz w polu notatki. Notatki zostają na Twoim komputerze, chyba że włączysz **Show notes about viewers in the phone app** (Settings → Phone app); wtedy każdy sparowany z aplikacją na telefon może je czytać. Pole mówi, który to przypadek: „Private note (only on this PC)” albo notatka, którą mogą czytać sparowani.

### Jak zobaczyć obserwujących i obserwowanych konta?
Otwórz konto i wybierz **Followers** lub **Following**. Lista pokazuje po 100 naraz z **Show more**, a **Search** sięga całej listy. **No longer listed** pokazuje osoby, które odeszły.

### Jak wyeksportować obserwujących do arkusza?
Otwórz konto → Followers (lub Following) → **Export CSV**.

### Dlaczego lista obserwujących zawiera mniej osób, niż mówi profil?
TikTok wydaje tylko część dużej listy, za każdym razem inną. Aplikacja zachowuje wszystkich, których dostała. Z tego powodu nikt nie jest oznaczany jako „no longer listed”, chyba że wróciła prawie cała lista.

### Jak otworzyć czyjś profil na TikToku?
Kliknij go prawym przyciskiem i wybierz **View profile** (w aplikacji) lub **Open profile in web browser**. Dwukrotne kliknięcie obserwującego lub widza z rankingu robi to samo.

### Jak zobaczyć wszystko, co jedna osoba napisała lub wysłała?
Kliknij ją prawym przyciskiem i wybierz **Find their comments and gifts**. Search otwiera się na tej osobie we wszystkich zapisanych live’ach.

---

## 9. Liczby dla prowadzących

Wszystko tutaj jest liczone z live’ów, z którymi aplikacja była połączona. Obserwuj własne konto, by dostać własne liczby.

### Jak zobaczyć, jak ogólnie idą moje live’y?
Analytics → Host → **Scorecard**. Daje wnioski prostymi zdaniami, osiem kluczowych liczb ze zmianą ostatnich względem wcześniejszych, wykres live po live’ie z przełączaniem między dziewięcioma miarami, każdy live w jednej tabeli, lojalność widowni i Twój wynik w bitwach.

### Jak zobaczyć raport jednego live’a?
Analytics → Host → **Broadcasts** → kliknij live; jego raport pokazuje się pod spodem. Albo otwórz go z Live → Past lives.

### Jak zobaczyć, jakie prezenty dostaję?
Analytics → Gifters → **Gifts**: sumy i wartość, najlepsi darczyńcy, rodzaje prezentów, największe prezenty, rozmiary prezentów, kiedy prezenty przychodzą, serie i segmenty darczyńców.

### Jak zobaczyć, który live lub post przyniósł obserwujących?
Analytics → Audience → **Followers**. Każdy przyrost lub spadek jest przypisywany ostatniemu live’owi lub postowi przed nim. Lista obserwujących jest czytana ponownie mniej więcej raz dziennie, więc zmiana jest znana tylko z dokładnością do tego czasu.

### Jak zobaczyć, jak radzi sobie post?
Analytics → **Posts**. Scoreboard porównuje każdy post z Twoją normą, a **Post by post** pokazuje krzywą jednego posta. Wyświetlenia i lajki są próbkowane w czasie, więc krzywe budują się od dnia, w którym zaczynasz.

### Jak zobaczyć, którzy goście pomagają?
Analytics → Audience → **Guests** porównuje czas każdego gościa na ekranie z resztą tego samego live’a i pokazuje widownię wspólną dla obserwowanych prowadzących.

### Jak znaleźć najlepszą porę na live’a?
Analytics → Host → **Best times**: mapa cieplna tydzień po godzinie. Godzina musi mieć co najmniej 10 minut czasu live, by się liczyć.

### Jak używać co-pilota podczas własnego live’a?
Naciśnij **Co-pilot** w Analytics albo przycisk oka w podglądzie. Małe okno zostaje na wierzchu i pokazuje pytania bez odpowiedzi, wracających wspierających, piszących po raz pierwszy i Twój cel. Kliknij pytanie, gdy już na nie odpowiesz. Cel ustawisz w Settings → **Live co-pilot**.

### Jak dostać tygodniowe podsumowanie?
Naciśnij **Weekly digest** w Analytics, by zrobić je teraz. Jest też tworzone w dniu i o godzinie z Settings → **Weekly digest**, a nagłówek może trafić na Twój telefon.

---

## 10. Wyszukiwanie

### Jak znaleźć komentarz, prezent lub osobę w dowolnym zapisanym live’ie?
Otwórz **Search**. Wpisz słowa, potem zawęź:

1. według rodzaju: czat, prezenty, obserwacje, goście lub bitwy;
2. według konta i okresu;
3. według osoby (**From**);
4. według wielkości prezentu (**Gifts from N diamonds**).

Kliknij wynik dwukrotnie, by odtworzyć dokładnie ten moment. **Export CSV** zapisuje wyniki.

### Jak znaleźć największe prezenty ze wszystkich moich live’ów?
Search → **Gifts** → ustaw **Gifts from 500 diamonds** (lub dowolną wielkość).

### Jak przeszukać to, co aplikacja zauważyła, a nie to, co powiedziano?
Otwórz **Activity** i użyj jej filtrów i pola wyszukiwania. Kliknij wpis prawym przyciskiem, by dostać **Replay this moment of the live**.

### Jak szybko przejść do konta lub strony?
Naciśnij **Ctrl+K** i pisz. Znajduje konta, widzów, obserwujących, strony i akcje.

---

## 11. Posty i relacje

### Jak automatycznie zapisywać nowe posty?
Jest to włączone domyślnie: Settings → Posts → **Auto-download new posts** i **Auto-download stories**. Relacje znikają po 24 godzinach, więc każda znaleziona relacja jest zapisywana.

### Jak zapisać posty, które istniały, zanim dodałem konto?
Settings → Posts → **Download existing posts at first check**, przed dodaniem konta. Dla konta już dodanego kliknij dowolny post prawym przyciskiem i wybierz **Download all not yet saved**.

### Jak zapisać lub otworzyć jeden post?
Kliknij go prawym przyciskiem, by dostać **Open**, **Save a copy to…**, **Show in folder**, **Download now**, **Open in browser tab** i **Copy link**.

### Jak obejrzeć post w aplikacji?
Otwórz **Browse**, wybierz konto i kliknij wideo. Odtwarza się w panelu po prawej.

### Gdzie są zapisane posty?
`Downloads\<username>` w Twoim folderze danych albo karta **Posts & stories** konta.

### Jak poradził sobie post na tle mojej normy?
Analytics → Posts → **Scoreboard** wypisuje każdy post z jego wyświetleniami, lajkami i wskaźnikiem lajków oraz wyświetleniami po 1 godzinie, 24 godzinach i 7 dniach, każde oznaczone jako powyżej, poniżej lub normalnie. Twoja norma to wartość środkowa 20 najnowszych innych postów konta w tym samym wieku. Zobacz [Posty: scoreboard, wzrost i najlepsza pora](user-guide.md#posts-scoreboard-growth-and-best-time).

### Dlaczego post pokazuje – zamiast wyświetleń po 1 godzinie lub 24 godzinach?
Aplikacja zapisuje wyświetlenia każdego niedawnego posta mniej więcej co godzinę i wylicza liczbę między dwoma odczytami wokół tego momentu. Jeśli wtedy nie działała albo post był już stary, gdy dodałeś konto, nie ma wystarczająco bliskiego odczytu, więc pokazuje – i nie zgaduje.

### Dlaczego nic nie jest oznaczone jako powyżej lub poniżej?
Post jest porównywany z co najmniej 5 innymi postami, które mają odczyt w tym samym wieku. Dopóki konto nie ma tylu, scoreboard pokazuje liczby bez oceny. Zmień 5 w Settings → Goals & reports → Analytics.

### Czy post nadal rośnie, czy już skończył?
Analytics → Posts → **Growth**. Post jest skończony, gdy jego ostatnie 24 godziny odczytów dodały mniej niż 2% do jego wyświetleń. Widok pokazuje też, jak długo skończone posty osiągały 95% swoich wyświetleń, i krzywą dla każdego z najnowszych postów.

### Co to jest alert „post is taking off”?
Post w wieku od 1 godziny do 3 dni ma co najmniej 3 razy więcej wyświetleń niż Twoje posty zwykle mają w tym samym wieku. Dostajesz informację raz na post, na komputerze i na telefonie. Wyłącz to, albo wyłącz dla jednego konta, w Settings → Notifications → **A post is taking off**. Zmień 3 w Settings → Goals & reports → Analytics → **Posts: taking off means**.

### Kiedy jest najlepsza pora na post?
Analytics → Posts → **Best time to post** porównuje dzień tygodnia i godzinę publikacji z wyświetleniami po 24 godzinach. Najlepszy dzień lub godzina jest wskazywana tylko wtedy, gdy co najmniej dwa mają po 3 posty; wcześniej mówi „not enough posts yet”. Pokazuje, co dotąd poszło dobrze, a nie co to spowodowało.

---

## 12. Klipy, rolki i eksporty

### Jak wyciąć klip z live’a?
Analytics → Host → Broadcasts → wybierz live → naciśnij **Clip** obok wyróżnienia. Live musiał być nagrany. Wstęp i zakończenie ustawisz w Settings → Insights & clips.

### Czy klipy z napisami używają tego, co powiedziałem?
Nie. W powtórce **Clip with captions…** wypala zapisany czat z tego fragmentu, do dziesięciu minut. Aplikacja nie ma zamiany mowy na tekst. Potrzebuje nagrania i ffmpeg.

### Jak zrobić rolkę z najlepszych momentów?
Analytics → Host → Broadcasts → wybierz live → **Highlight reel**. Tnie najlepsze momenty w jedno pionowe wideo. Długość i napisy ustawisz w Settings → Insights & clips.

### Co mogę wyeksportować z live’a?
Analytics → Host → Broadcasts → **Export**: raport z transmisji (HTML), listę rozdziałów, znaczniki wyróżnień (CSV), znaczniki DaVinci Resolve (EDL), czat jako napisy (SRT) oraz czat i prezenty (CSV).

### Jak wyeksportować listę?
Kliknij prawym przyciskiem dowolną listę lub tabelę w aplikacji i wybierz **Export this list (CSV)**. Zapisywana jest cała lista, także wiersze za „Show more”. **Copy this list** kładzie ją do schowka, gotową do wklejenia do arkusza. Top gifters, Ranking, People i tabele Whole live mają też przycisk **Export**.

### Jak wyeksportować czat i prezenty z powtórki?
W Replay kliknij prawym przyciskiem listę Chat lub listę Gifts → **Export this list (CSV)**. Każdy wiersz ma czas od początku live’a, datę i godzinę, kto, co i diamenty. Lista Chat eksportuje to, co pokazują jej filtr i wyszukiwanie.

### Gdzie trafiają eksporty?
Folder `Exports` w Twoim folderze danych. Aplikacja otwiera folder po zakończeniu eksportu.

---

## 13. Poruszanie się po aplikacji

### Co robi kliknięcie prawym przyciskiem?
| Prawy przycisk na | Dostajesz |
|---|---|
| Konto | Watch, record, past lives, details, posts, followers, insights, gift analysis, profile, copy username, check now, pause |
| Osoba | View profile, open in web browser, copy username, Gifter profile, supporter history, ich komentarze i prezenty, start watching |
| Miniony live | Replay, liczby, prezenty, osoby, własne okno, eksporty, pokaż nagranie |
| Nagranie | Play with chat and gifts, Twój odtwarzacz wideo, show in folder, send to phone, keep for ever, delete |
| Wpis Activity | Replay that moment, prezenty i osoby live’a, otwórz post lub plik, a także osobę i konto |
| Post lub nagranie | Open, save, download, show in folder |

### Czym są strzałka i trzy kropki na końcu wiersza?
Strzałka otwiera wiersz: odtwarza nagranie, otwiera live albo przeskakuje do tego momentu. Dwukrotne kliknięcie i Enter robią to samo. Trzy kropki otwierają menu wiersza, to samo, które otwiera prawy przycisk. Jedno kliknięcie tylko zaznacza wiersz. Na listach czatu i prezentów w Replay jedno kliknięcie przeskakuje do tego momentu.

### Jakie są skróty klawiszowe?
| Klawisze | Robi |
|---|---|
| Ctrl+K | Przejdź do czegokolwiek |
| Ctrl+1 to Ctrl+9 | Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings (menu od góry) |
| Ctrl+0 | About |
| Ctrl+Shift+G | Logs (także przycisk na stronie About) |
| F5 | Sprawdź teraz każde konto |
| Ctrl+M | Oznacz ten moment w live’ie |
| Space, Left, Right | W Replay: odtwarzaj lub wstrzymaj, wstecz lub naprzód o 10 sekund |
| Ctrl+W | Ukryj okno |
| Esc | Zamknij okno Replay lub profilu |

### Co jest w menu zasobnika?
Kliknij ikonę w zasobniku prawym przyciskiem, by dostać: otwórz aplikację, kto jest na żywo, ostatnie posty, sprawdź wszystko teraz, wstrzymaj monitorowanie, nie przeszkadzać, otwórz pobrane, ustawienia, język i zakończ.

### Lista kończy się na 100 osobach. Jak zobaczyć resztę?
Naciśnij **Show more** pod listą, by dostać następne 100.

### Jak posortować listę?
Kliknij nagłówek kolumny. Kliknij ponownie, by odwrócić, i trzeci raz dla pierwotnej kolejności. Sortowana jest cała lista, także wiersze za „Show more”.

### Jak poszerzyć kolumnę lub panel?
Przeciągnij krawędź nagłówka kolumny; kliknij ją dwukrotnie, by dopasować. Przeciągnij przerwę między dwoma panelami (lista i to, co otwiera), by zmienić ich rozmiar; aplikacja pamięta, gdzie ją zostawiłeś.

### Jak zobaczyć, co stoi za liczbą?
Kliknij wiersz prawym przyciskiem → **Details**. Dla osoby: każdy jej prezent, komentarz i obserwacja w live’ie lub live’ach na ekranie. Dla rodzaju prezentu: kto go wysłał. Dla przedziału wielkości prezentów, wyróżnienia lub bitwy: wszystko, co jest w środku. Kliknij wiersz w Details dwukrotnie, by odtworzyć ten moment.

---

## 14. Miejsce, czyszczenie i prywatność

### Gdzie są moje pliki?
About → Locations wypisuje każdy folder. Domyślny folder danych to `%LOCALAPPDATA%\TTHostKit\Data`; zmienisz go w Settings → Storage. Ustawienia są w `%APPDATA%\TTHostKit\settings.json`.

### Jak zwolnić miejsce?
1. Otwórz About → **Manage data** (albo Ctrl+K i wpisz „manage”).
2. Zaznacz rodzaj danych i powiedz, jak stare mogą być. Możesz też ograniczyć miejsce zajmowane przez nagrania.
3. Przeczytaj **Would be removed**, potem naciśnij **Clean up now**.

Pliki trafiają do Kosza. Pliki tymczasowe, logi i wpisy bazy danych są usuwane na zawsze. Pliki, które są właśnie zapisywane, nigdy nie są ruszane.

### Jak czyścić automatycznie?
W **Manage data** ustaw reguły, naciśnij **Save these rules** i włącz **Automatic clean-up**. Jest wyłączone, dopóki go nie włączysz, i usuwa tylko to, co mówią Twoje zapisane reguły.

### Jak wyczyścić tylko jedno konto?
W Manage data wybierz konto pod **Apply to**.

### Jak usunąć zapisane czaty?
Otwórz konto → **Chat logs**, zaznacz jeden lub więcej i naciśnij Delete albo użyj menu, by usunąć stare lub wszystkie. Trafiają do Kosza. Usunięcie czatu live’a usuwa go z Replay, Search i Analytics.

### Widz poprosił mnie o usunięcie jego danych. Jak to zrobić?
1. Kliknij go prawym przyciskiem na dowolnej liście (czat, darczyńcy, wspierający, obserwujący, goście, wyniki wyszukiwania) albo naciśnij trzy kropki w jego wierszu i wybierz **Erase this person's data…**.
2. Przeczytaj, co aplikacja o nim przechowuje: jego wiersze czatu i prezenty, jego miejsce na listach gości i w rankingach, jego wpis na liście obserwujących, Twoją notatkę o nim z jej wcześniejszymi wersjami, jego zapisane zdjęcie.
3. Naciśnij **Erase**.

Jest usuwane na zawsze, a nie przenoszone do Kosza. Wiersze wszystkich innych zostają dokładnie takie, jakie były. Jeśli okno mówi, że live nadal trwa, usuń ponownie po jego zakończeniu: czat trwającego live’a nie jest ruszany.

**Do not store this person again** jest dla Ciebie zaznaczone. Dzięki temu aplikacja pomija tę osobę w każdym późniejszym live’ie, na liście i w alercie. Aby ją rozpoznawać, przechowuje zaszyfrowany znacznik jej ID z TikToka, a nie jej nazwę. Nadal pokazuje się w podglądzie live’a, gdy live trwa; nic z tego nie jest zapisywane.

### Co zostaje, gdy usunę osobę?
1. Nagrania, klipy, zrzuty ekranu i karty. Z wideo ani obrazu nie da się wyjąć jednej osoby; usuń plik, jeśli ją pokazuje.
2. Pliki, które wyeksportowałeś. Okno mówi, ile plików w `Exports` ją wymienia.
3. To, co inni ludzie napisali o niej na czacie.
4. Sumy live’a, takie jak jego diamenty i komentarze. To zwykłe liczby.
5. Wszystko, co już wysłano: raport, alert na Discordzie lub Telegramie, plik zrobiony dla innego komputera.

Kopie bazy danych w `Backups` też są czyszczone: te dzienne i te zachowane, gdy importowałeś plik z innego komputera (z „before-import” lub „replaced” w nazwach).

Osoba jest znajdowana po swoim ID z TikToka, więc ktoś inny o tej samej nazwie wyświetlanej nigdy nie jest ruszany. Konto, które obserwujesz, nie jest usuwane w ten sposób: zamiast tego [usuń konto](#how-do-i-stop-watching-an-account).

### Jak znów zapisywać usuniętą osobę?
Kliknij ją prawym przyciskiem (w podglądzie live’a, w którym jest) i wybierz **Store this person's data again…**. To, co usunięto, nie wraca.

### Co jest zapisywane dla każdego live’a?
Każdy komentarz, prezent, obserwacja i udostępnienie; lajki na osobę; zmiany gości; wyniki bitew i gier; ranking TikToka; liczba widzów w czasie; i wszyscy widziani w pokoju. Osoby dołączające pojedynczo nie są zapisywane, chyba że włączysz Settings → Live → **Log viewer joins**.

### Czy cokolwiek opuszcza mój komputer?
Tylko to:

1. zapytania do TikToka;
2. nazwa użytkownika live’a, do którego dołączasz, do usługi podpisującej (Euler Stream), której biblioteka czatu live używa do otwarcia czatu;
3. zapytania do GitHuba o sprawdzenie aktualizacji i do indeksu pakietów Python, gdy aplikacja lub jej narzędzia do pobierania się aktualizują;
4. alerty, które sam wybierasz do wysłania do ntfy;
5. alerty, które sam wybierasz do wysłania na własny kanał Discord lub czat Telegram. Oba są wyłączone, dopóki ich nie skonfigurujesz.

Nie ma telemetrii. Aplikacja na telefon jest serwowana przez Twój komputer do Twojej sieci i nic nie wysyła do internetu. Raport, lista podziękowań lub plik dla innego komputera wychodzi tylko, gdy sam go wyślesz. [Strona o prywatności](https://tthostkit.github.io/privacy.html) ma pełne oświadczenie.

### Jak przenieść wszystko na nowy komputer?
Settings → Storage → Move to another PC. Zrób plik na starym komputerze, skopiuj go, zaimportuj na nowym i uruchom ponownie. Kopiuje raz; to nie jest synchronizacja.

### Czy import scala się z tym, co jest na komputerze?
Nie. Zastępuje tam konta, live’y, posty, aktywność i osoby, po zachowaniu kopii starej bazy w Backups. Nagrania, pliki czatu i posty, które już tam są, nigdy nie są usuwane ani nadpisywane.

### Co jest w pliku, który przenoszę, i czy jest prywatny?
Baza danych, Twoje ustawienia, zdjęcia obserwowanych kont i to, co zaznaczyłeś: czat, posty, nagrania. To zwykły plik zip bez hasła i zawiera cudze nazwy, komentarze i prezenty oraz Twoje notatki o widzach. Zachowaj go w prywatności i usuń po przeniesieniu. Twój klucz parowania telefonu, ustawienia aplikacji na telefon i lista osób, które mogą się łączyć, nigdy w nim nie są; klucze alertów tylko jeśli je zaznaczysz. Import pliku zostawia parowania telefonów tego komputera takimi, jakie były.

---

## 15. Aktualizacje

### Jak zaktualizować aplikację?
About → **Check for updates**, potem **Install update**. Twoje dane i ustawienia zostają. Aplikacja może też sprawdzać sama: Settings → Updates.

### Skąd wiem, że aktualizacja jest prawdziwa?
Aplikacja sprawdza to za Ciebie. Lista sum kontrolnych każdego wydania jest podpisana kluczem projektu; aplikacja odrzuca aktualizację, której lista nie jest nim podpisana, a potem sprawdza pobrany plik z listą. Jeśli którekolwiek sprawdzenie zawiedzie, nic nie jest instalowane. Zaczyna się to od wersji 2.2.0: starsze wersje sprawdzają tylko sumę kontrolną. Plik instalatora, który pobierasz sam, nie jest sprawdzany przez nic; możesz porównać go z `SHA256SUMS.txt` ręcznie. Zobacz [Aktualizowanie](updating.md).

### Jak zaktualizować narzędzia do pobierania?
About → **Update download tools**. To naprawia większość problemów, które pojawiają się po zmianie strony przez TikToka.

### Zainstalowałem ją z Microsoft Store. Jak jest aktualizowana?
Przez Store, jak każda aplikacja ze Store. W kopii ze Store własne sprawdzanie aktualizacji aplikacji i jej aktualizacje narzędzi do pobierania (yt-dlp, gallery-dl) są wyłączone, a About mówi **Updates come from the Microsoft Store**: zasady Store nie pozwalają aplikacji pobierać nowego kodu, a plików aplikacji ze Store nie można zmieniać. Nowe narzędzia do pobierania przychodzą z każdą aktualizacją ze Store.

### Czy mogę przełączać się między kopią ze Store a kopią z tej strony?
Tak. Obie trzymają ustawienia, nagrania i statystyki w tych samych folderach, więc każda znajdzie to, co zapisała druga. Usunięcie kopii ze Store ich nie usuwa. Kopia ze Store jest podpisana przez Microsoft, więc Windows nie pokazuje niebieskiego ostrzeżenia przy instalacji.

### Jak zobaczyć, co się zmieniło?
Przeczytaj [dziennik zmian](../CHANGELOG.md) albo [stronę wydań](https://github.com/tthostkit/tthostkit/releases).

---

## 16. Gdy coś jest nie tak

### Jak sprawdzić, czy wszystko działa?
About → **Test with TikTok**. Sprawdza każde konto, łączy się z live’em, jeśli któryś trwa, i nagrywa przez krótką chwilę. Wymaga, by TikTok był osiągalny.

### Pasek boczny mówi Offline. Co robić?
TikTok jest nieosiągalny. Połącz VPN albo sprawdź proxy. Aplikacja ponawia próby sama i wraca do pracy, gdy TikTok odpowie.

### Pisze, że TikTok ogranicza sprawdzenia. Co to znaczy?
TikTok na razie odpowiada bez danych, zwykle dlatego, że z Twojego połączenia przyszło zbyt wiele zapytań. Aplikacja odpoczywa od tych sprawdzeń, za każdym razem dłużej, i próbuje ponownie sama. Live’y, czat i nagrywanie zwykle nadal działają. Pomaga wydłużenie czasów sprawdzeń w Settings → Monitoring.

### Gość pokazuje się jako liczba. Dlaczego?
TikTok wysyła gości jako identyfikatory użytkowników. Nazwa uzupełnia się, gdy piszą, lajkują lub trafią do rankingu, i jest zapamiętywana na kolejne live’y.

### Gdzie zobaczyć, co robi aplikacja?
About → **Open logs** albo **Ctrl+Shift+G** z dowolnego miejsca. Pliki są w `Logs` w Twoim folderze danych; **Open log folder** na About go otwiera.

### Jak zresetować ustawienia?
Zamknij aplikację, zmień nazwę `%APPDATA%\TTHostKit\settings.json` i uruchom aplikację ponownie. Twoje dane nie są ruszane.

### Gdzie zgłosić problem?
[Otwórz zgłoszenie](https://github.com/tthostkit/tthostkit/issues/new/choose) z wersją z About, tym, co zrobiłeś, co się stało, i ostatnimi wierszami logu. Usuń wszystkie nazwy użytkowników, których nie chcesz upubliczniać. Więcej rozwiązań jest w [Rozwiązywanie problemów](troubleshooting.md).

---

## 17. O aplikacji

### Czy może obserwować konta prywatne?
Nie. Konto prywatne jest zgłaszane jako prywatne i nic o nim nie da się odczytać.

### Czy kwota pieniężna jest dokładna?
Nie. Mnoży diamenty przez ustawioną przez Ciebie wartość, jako szacunek. Wypłata TikToka dla twórcy jest inna.

### Czy liczby obejmują cały live?
Obejmują to, co aplikacja zobaczyła, gdy była połączona. Wszystko sprzed dołączenia lub z czasu, gdy była rozłączona, brakuje.

### Czy jest powiązana z TikTokiem?
Nie. To niezależne narzędzie. Używaj go odpowiedzialnie i szanuj prawa i prywatność twórców.

---

## 18. Przechwytywanie i udostępnianie

### Jak zrobić zrzut ekranu aplikacji?
Naciśnij **Ctrl+Shift+S** w dowolnym oknie aplikacji albo kliknij **Capture** na dole paska bocznego → **Screenshot**. Okno na wierzchu jest zapisywane jako PNG w `Screenshots/<account>` i kopiowane do schowka.

### Jak nagrać aplikację z dźwiękiem?
Naciśnij **Ctrl+Shift+R** albo Capture → **Record**. Mała czerwona plakietka z licznikiem czasu i przyciskiem stop pojawia się nad paskiem tytułu; nie ma jej w nagraniu. Naciśnij skrót ponownie albo przycisk stop, by zakończyć. MP4 jest zapisywany obok zrzutów ekranu. Dźwięk to to, co gra komputer; wyłączysz go w Capture → **Record sound**.

### Jak nagrać w kształcie TikToka?
Capture → **Recording shape** → 9:16. Aby obraz wypełniał kadr, najpierw włącz **Presentation mode**.

### Co to jest tryb prezentacji?
Capture → **Presentation mode** albo **Ctrl+Shift+P**. Pasek boczny znika, tekst robi się większy, a okno staje się 9:16, więc nagranie od razu ma kształt TikToka i jest czytelne na telefonie. **Esc** z niego wychodzi.

### Jak przechwycić tylko jeden panel?
Kliknij prawym przyciskiem dowolną tablicę (Top gifters, wykres, scorecard) → **Save as image** albo **Record this**. Nic innego z ekranu nie trafia do wyniku.

### Jak zrobić kartę z podziękowaniami dla najlepszych darczyńców?
Analytics → Host → Broadcasts → wybierz live → **Export** → **Share card** → **Top gifters card**. Obraz jest zapisywany, pokazywany w podglądzie i kopiowany do schowka razem z przygotowanym opisem. Darczyńcy pojawiają się ze swoimi zdjęciami profilowymi.

### Jakie są inne karty?
**Battle result**, **Live recap** i **Milestone** (kamień milowy obserwujących albo nowy rekord szczytu widzów). **Animated card** robi krótkie filmy: wyścig rankingu, odliczanie diamentów i powtórkę wyniku bitwy.

### Jak dostać wszystko do posta za jednym razem?
Export → **End-of-live pack**. Jeden folder z kartą podsumowania, kartą najlepszych darczyńców, opisami i, gdy live był nagrywany, rolką z najlepszymi momentami.

### Jak zmienić rozmiar kart?
Settings → Capture → **Card size**: 9:16 dla TikToka, Reels i Shorts, 1:1 dla posta w kanale, 16:9 dla YouTube.

### Jak umieścić na wszystkim moje kolory i podpis?
Settings → Capture → **Brand kit**: dwa kolory, podpis Twojego montażysty i hashtagi do opisów. Każde konto może mieć własny (Accounts → konto → jego własne ustawienia). Zrzuty ekranu, obrazy paneli i nagrania tego prowadzącego dostają cienki pasek ze zdjęciem prowadzącego, jego nazwą i Twoim podpisem.

### Co to jest przewodnik strefy bezpiecznej TikToka?
Zaznacza, gdzie na pionowym wideo siedzą własne przyciski i opis TikToka. Włącz go z menu Capture albo na podglądzie karty. To tylko wskazówka i nigdy nie trafia do zapisanego pliku. Strefy są przybliżone: TikTok nie publikuje dokładnych liczb.

### Jak zapisać moment, który dopiero się wydarzył w live’ie?
Naciśnij **Ctrl+Shift+L** (Capture → **Save the last 30 seconds**). Wycina ostatnie 30 sekund z już trwającego nagrania do `Clips/<account>`. Live musi być nagrywany; aplikacja mówi o tym, gdy nie jest. Długość jest w Settings → Capture.

### Skąd są zdjęcia darczyńców?
Aplikacja zapisuje zdjęcie każdego darczyńcy, gdy przychodzi jego prezent. Dla live’ów zapisanych przed wersją 1.9.0 próbuje użyć linku TikToka z tamtego czasu; te linki wygasają po kilku dniach, więc starsi darczyńcy mogą pokazywać inicjał.

---

## 19. Analityka i raporty

### Jak jest ułożona strona Analytics?
Sześć soczewek u góry: **Overview**, **Host**, **Posts**, **Gifters**, **Audience** i **Reports**, każda z własnymi widokami pod spodem. Każdy widok ma ten sam kształt: pytanie, odpowiedź w zdaniu lub dwóch, kluczowe liczby, jeden wykres, potem tabele.

### Od czego zacząć w Analytics?
Wybierz soczewkę. Otwiera się na **Summary**: kluczowe odpowiedzi tej soczewki, jeden wykres i każdy widok wypisany z tym, co mówi. Naciśnij **See more** lub **Open**, by przeczytać widok w całości.

### Niektórych przycisków Analytics brakuje w małym oknie. Gdzie się podziały?
Do **More** na końcu paska (porównaj, wartość diamentu, Goal), karty do **More views** na końcu wiersza kart, a soczewki do **More lenses**. Nic nie jest usunięte: poszerz okno, a wrócą do wiersza.

### Jak spojrzeć na jeden okres albo porównać dwa?
Wybierz okres obok soczewek (cały czas, ostatnie 7, 30 lub 90 dni, ten miesiąc, zeszły miesiąc, ten rok albo **Custom dates…** dla dowolnych dwóch dat). **Compared with the period before** dodaje zmianę każdej liczby względem okresu tuż przed nim. Każdy widok na stronie idzie za oboma.

### Jak zobaczyć dawanie prezentów w okresie, dla jednego konta lub wszystkich?
Analytics → Gifters → **Over time**. Wybierz okres na pasku. Dostajesz diamenty, wartość, prezenty i darczyńców według dnia, tygodnia lub miesiąca (**Steps** zmienia podział), najlepszego darczyńcę każdego kroku i kto dawał w całym okresie. **All accounts together** sumuje każde konto, a dwie tabele na dole zestawiają obok siebie każde dodane konto. Liczy prezenty, które aplikacja zobaczyła podczas połączenia z każdym live’em.

### Jak ustawić, ile jest wart diament?
Kliknij przycisk wartości diamentu na pasku Analytics (w wąskim oknie jest pod **More**). Ustaw wartość i symbol waluty, dla każdego konta lub tylko dla tego na ekranie. Te same dwie są w Settings → Insights & clips. Każda kwota pieniężna w aplikacji ich używa. To szacunek: prawdziwa wypłata TikToka bywa inna.

### Jak ustawić miesięczny cel?
Analytics → **Goal**. Ustaw diamenty i nowych obserwujących na miesiąc. Overview → **Goals** pokazuje potem, gdzie jesteś, gdzie skończy się miesiąc w tym tempie i ile jeszcze live’ów trzeba.

### Kogo spróbować odzyskać?
Analytics → Gifters → **Win back**: stali darczyńcy, którzy ominęli ostatnie trzy live’y lub więcej, uszeregowani według tego, ile dawali. **Lifecycle** pokazuje, jak długo darczyńcy zostają i kiedy zwykle przestają.

### Kiedy przychodzą prezenty i ile są warte bitwy?
Gifters → **Gift timing** pokazuje najlepszą część live’a i ile przyszło podczas bitew lub z gościem na ekranie. Host → **Battles** porównuje diamenty na minutę w bitwach i poza nimi, według przeciwnika, i wypisuje darczyńców, którzy dają tylko w bitwach.

### Czy moja widownia rośnie, czy ucieka?
Audience → **Loyalty**: z osób widzianych po raz pierwszy w tygodniu, ile wróciło w kolejnych tygodniach. **Funnel** pokazuje, ilu widzów pisze, obserwuje i daje prezenty. **New followers** pokazuje, ilu z tych, którzy zaczęli obserwować, wróciło.

### Co powtarzać i jak długo być na żywo?
Host → **What to repeat** szereguje Twoje live’y według dnia, pory dnia, długości i tego, czy była bitwa lub gość. **Length** pokazuje, gdzie diamenty na minutę spadają.

### O czym ludzie rozmawiają na czacie?
Host → **Chat topics**: najczęściej używane słowa (przez co najmniej dwie osoby) i zadane pytania, z tym, co rośnie względem okresu przed nim.

### Jak porównać kilku prowadzących?
Reports → **Hosts side by side**: jeden wiersz na obserwowanego prowadzącego w tych samych miarach, każdy z własną wartością diamentu.

### Jak dostać raport do wysłania?
Za okres: Reports → **Make the report** otwiera jednostronicowy raport dla konta i okresu z paska; **Save as PDF** zapisuje go jako PDF. Miesięczny raport jest też robiony sam na początku każdego miesiąca (Settings → Goals & reports). Dla jednego live’a zobacz [Jak wysłać prowadzącemu raport z jednego live’a?](#how-do-i-send-the-host-a-report-of-one-live)

### Czym są alerty o niezwykłych live’ach?
Po live’ie aplikacja mówi Ci, jeśli był rekordowy, daleko poniżej Twojej normy albo sprowadził z powrotem najlepszego darczyńcę po przerwie. Wybierz, które dostajesz, w Settings → Notifications.

### Jak daleko wstecz to sięga i czego brakuje?
Obejmują każdy zapisany live w okresie. Liczby obejmują tylko to, co aplikacja zobaczyła podczas połączenia. Loyalty i New followers potrzebują live’ów z co najmniej dwóch różnych tygodni, zanim cokolwiek powiedzą.

### Jak podziękować osobom, które dawały w moim ostatnim live’ie?
Analytics → Gifters → **Thank-you list**. Wypisuje najlepszych darczyńców, darczyńców pierwszego razu, osoby, które wróciły, i nowych obserwujących najnowszego live’a, z trzema przyciskami **Copy**: krótki tekst do opisu, dłuższy do przypiętego komentarza i same @nazwy. **Supporters to thank** na Dashboard też ma szybkie kopiowanie. Aplikacja niczego nie publikuje; wklejasz to Ty.

### Ile zarobiłem w każdym miesiącu?
Analytics → Reports → **Income by month**: live’y, godziny, diamenty i ich szacowana wartość za każdy miesiąc, z udziałem platformy i prowizją agencji, jeśli włączono take-home. Zapisz jako arkusz albo stronę do wydruku. To szacunek z prezentów, które aplikacja zobaczyła, a nie wypłata TikToka; ostatnia kolumna liczy live’y, które aplikacja widziała tylko częściowo.

### Czy mogę przenieść swoje liczby z TikTok Studio?
Tak, z pliku. Pobierz CSV lub XLSX ze stron analitycznych TikTok Studio, potem Analytics → Audience → From TikTok Studio → **Import from TikTok Studio…**. Sprawdź podgląd: aplikację napisano bez próbki plików TikToka, więc pokazuje każdą kolumnę i pyta, czym jest, zanim cokolwiek zapisze. Zaimportowane liczby są oznaczone jako zaimportowane, a **Remove imported numbers…** je usuwa. Zobacz [przewodnik](user-guide.md#numbers-from-tiktok-studio).

---

## 20. Pomoce na żywo i narzędzia prowadzącego

### Dlaczego obserwujący konta się nie synchronizują i jak zobaczyć, co robi aplikacja?
Otwórz konto → Followers. Wiersz pod liczbą mówi, co się dzieje: czyta teraz (ze spinnerem, bieżącą liczbą i paskiem postępu), kiedy ma być następny odczyt albo dlaczego czeka (TikTok jest nieosiągalny, TikTok ogranicza odczyt list, monitorowanie jest wstrzymane, lista jest wyłączona lub prywatna). Listy są domyślnie czytane ponownie raz dziennie; **Sync** czyta teraz. Pasek boczny i nagłówek konta pokazują to samo, gdy trwa jakiekolwiek sprawdzenie.

### Jak dostać ostrzeżenie, gdy pokój pustoszeje?
Panel **Alerts** co-pilota ostrzega, gdy widzowie lub tempo czatu spadną o ustalony udział w ustalonym czasie. Settings → Live helpers → Drop alerts ustawia udział, czas, ciszę po ostrzeżeniu i to, czy obserwować widzów, czat czy oba.

### Skąd wiem, że przybył ważny wspierający?
Co-pilot mówi o tym raz, gdy ktoś z wybranych segmentów dołącza lub pierwszy raz się odezwie, z opcjonalnym dźwiękiem. Settings → Live helpers → Supporter arrives. TikTok nie wysyła każdego dołączenia w dużym pokoju, więc przybycie może pokazać się dopiero przy pierwszym komentarzu lub prezencie.

### Co to za wiersz pod paskiem bitwy?
Różnica, jak szybko punktuje każda strona i ile potrzebujesz na minutę, by się zrównać. Końcowe sekundy są wyróżnione. Settings → Live helpers → Battles ustawia długość tego okna.

### Co dostaję po każdym live’ie?
Podsumowanie: najlepsze momenty, największe spadki widzów, ktoś nowy wśród Twoich najlepszych darczyńców i do pięciu sugestii. Jest zapisywane w Exports i pojawia się w Activity. Settings → Live helpers → After a live.

### Jak umieścić w OBS pasek celu, ranking lub ostatnie prezenty?
Settings → Live helpers → **Overlays for OBS**, potem zrestartuj aplikację. Otwórz `http://127.0.0.1:8765/`, by dostać adresy (pasek celu, ranking, ostatnie prezenty, ankieta i zwycięzca), i dodaj jeden jako źródło Browser. Działają tylko na tym komputerze i używają Twoich kolorów marki.

### Jak zobaczyć, co mi zostaje po platformie i mojej agencji?
Settings → Goals & reports → Take-home: ustaw udział platformy i prowizję agencji. Analytics → Overview pokazuje potem take-home obok szacowanej wartości.

### Czy cel live’a może rosnąć sam?
Tak. Settings → Goals & reports → „Raise the live goal when it is reached”, z krokiem i opcjonalnym limitem.

### Jak napisać do wspierającego, który ucichł?
Kliknij go prawym przyciskiem → **Copy a message for them**. Twój własny szablon jest wypełniany i kopiowany; wklej go tam, gdzie chcesz wysłać. Aplikacja niczego nie wysyła.

### Czy posty podnoszą następny live i jaka przerwa działa najlepiej?
Analytics → Posts → **Posts and lives** porównuje live po każdym poście z Twoją normą i pokazuje, jaka przerwa między publikacją a wejściem na żywo poszła najlepiej, z liczbą postów, na której się opiera.

### Jak porównać się z jednym innym prowadzącym?
Analytics → Reports → **Rival**. Wybierz rywala w Settings → Goals & reports albo zostaw puste dla obserwowanego prowadzącego, z którym dzielisz najwięcej widzów. Wypisuje też jego darczyńców, których nigdy nie widziano w Twoich live’ach.

### Co to jest prognoza?
Analytics → Overview → **Forecast** szacuje diamenty na godziny, w których planujesz wejść na żywo, na podstawie Twoich ostatnich live’ów, z prawdopodobnym zakresem. To szacunek, a nie obietnica.

### Jak ukryć spam i oznaczyć słowa w co-pilocie?
Settings → Live helpers → Spam and warn words. Wiadomość powtarzana zbyt często jest trzymana poza listami. „My warn words” to Twoja własna lista; nic nie mówi o zasadach TikToka.

### Co to jest widok moderatora?
Co-pilot bez kwot pieniężnych, dla kogoś, kto pomaga w pokoju. Możesz też wybrać, które panele pokazuje.

### Czy aplikacja może czytać prezenty na głos, gdy jestem na żywo?
Tak, gdy co-pilot jest otwarty dla tego live’a. Kliknij przycisk głośnika w co-pilocie. Wybierz, co jest mówione, i najmniejszy prezent wart wiersza. Słychać to tylko na Twoim komputerze; nic nie jest wysyłane do live’a. Zamknij co-pilota, a przestanie. Komputer bez zainstalowanego głosu odtwarza zamiast tego krótkie dźwięki.

### Jak przeprowadzić uczciwe rozdanie?
Co-pilot → Giveaway. Ustaw regułę, przeczytaj ją na głos i naciśnij Draw. Zwycięzcę wybiera bezpieczne źródło losowości komputera. „Copy proof” daje czas, regułę, ilu wzięło udział i zwycięzcę. Ponowne losowanie jest zapisywane jako ponowne losowanie.

### Czy aplikacja może opublikować ankietę lub zwycięzcę na czacie?
Nie. Aplikacja tylko czyta live’a. Karta Poll pokazuje wiersz do powiedzenia na głos, potem liczy jeden głos na osobę z czatu, tak długo, jak co-pilot jest otwarty z uruchomioną ankietą.

### Jak dostać przypomnienie przed zaplanowanym live’em?
Menu co-pilota → **Before you go live…** albo przycisk **Before you go live** na stronie Live konta → Weekly plan. Dodaj swoje terminy. Alert przychodzi 15 minut wcześniej; zmienisz to obok „Remind me”. Przychodzi tylko, gdy aplikacja działa.

### Czy inne narzędzia mogą reagować na duże prezenty?
Settings → Live helpers → Gift-tier triggers. Wiersz jest zapisywany do `Triggers/events.jsonl` w folderze danych, gdy prezent osiągnie próg, i wysyłany do `/api/events`, gdy nakładki są włączone. Tylko ten komputer.

---

## 21. Praca w zespole

### Jak wpuścić pomocnika do aplikacji na telefon?
Settings → Phone app → **People who can connect**. Wpisz jego imię, wybierz **Full access** lub **View only** i naciśnij **Add a person**. Link i kod są pokazywane raz: skanuje kod albo Ty wysyłasz mu link. Musi być w tej samej sieci co komputer. Nie dawaj nikomu swojego własnego kodu. Zobacz [Udostępnij ją pomocnikom](phone.md#share-it-with-helpers-a-link-for-each-person).

### Co widzi pomocnik z samym podglądem?
Wszystko, co widzi osoba z pełnym dostępem: live’y, czat, prezenty, wspierających, nagrania, analitykę i notatki przekazania. View only ogranicza to, co osoba może zmieniać, a nie to, co widzi. Nie może wstrzymywać, nagrywać, dodawać konta ani, chyba że na to pozwolisz, pisać notatek.

### Kto może czytać moje notatki o widzach?
Tylko Ty, na komputerze, dopóki nie włączysz Settings → Phone app → **Show notes about viewers in the phone app**. Domyślnie jest wyłączone. Po włączeniu każdy sparowany z aplikacją na telefon może je czytać, a osoby z pełnym dostępem mogą je pisać. Notatki przekazania przy koncie są inne: każdy sparowany zawsze może je czytać.

### Jak zatrzymać jednego pomocnika?
Settings → Phone app → People who can connect → kosz obok jego nazwy. Jego link przestaje działać, a otwarty przez niego telefon jest odcinany w ciągu kilku sekund. Nikogo innego to nie dotyczy. **New link** daje mu nowy link i kończy stary.

### Jak wysłać prowadzącemu raport z jednego live’a?
Otwórz miniony live i naciśnij **Report** (albo Analytics → Host → Broadcasts → Export → **Report to send to the host…**). Save HTML daje jeden plik, który otwiera się w każdej przeglądarce i drukuje do PDF; Copy text daje to samo dla aplikacji do czatu. Wymienia widzów i ich prezenty, więc wysyłaj go tylko osobom, które powinny to zobaczyć.

### Czy alerty mogą iść na Discord lub Telegram mojego zespołu?
Tak, z własnym webhookiem Discord lub botem Telegram: Settings → Notifications → Alerts for a team. Wklej link webhooka Discord albo token bota Telegram i ID czatu, włącz i wyślij test. Wybierz, które alerty tam idą, w tabeli Events.

### Co wysyła alert na Discord lub Telegram i kto go widzi?
Tylko tekst zaznaczonych alertów: konto, co się stało i czasem nazwę lub słowa widza. Idzie do Discord lub Telegram i każdy na tym kanale lub czacie może to przeczytać. Nic nie jest wysyłane, gdy kanał jest wyłączony.

### Czy link webhooka Discord lub token bota Telegram jest bezpieczny w aplikacji?
Jest trzymany w pliku ustawień na tym komputerze, wpisywany jako ukryty i nigdy nie zapisywany w logu. Aplikacja wysyła go tylko na własne adresy Discord i Telegram. Traktuj go jak hasło; jeśli wycieknie, usuń webhook lub unieważnij token.

### Co powinien ustalić zespół?
Kto może widzieć nazwy i prezenty widzów, dokąd są wysyłane raporty i alerty oraz kto usuwa pliki po użyciu. Krótka lista jest w [Prywatność, gdy używa tego zespół](phone.md#part-3-privacy-when-a-team-uses-it).
