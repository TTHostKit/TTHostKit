# Podręcznik użytkownika

Każda strona TT HostKit, od góry do dołu menu. Odpowiedzi krok po kroku („jak to zrobić…?”) są w [FAQ](faq.md).

## Spis treści

1. [Poruszanie się po aplikacji](#getting-around)
2. [Dashboard](#dashboard)
3. [Live](#live)
4. [Browse](#browse)
5. [Accounts](#accounts)
6. [Recordings](#recordings)
7. [Activity](#activity)
8. [Analytics](#analytics)
9. [Współpilot live’a i narzędzia na live](#the-live-co-pilot-and-tools-for-a-live)
10. [Search](#search)
11. [Przechwytywanie i udostępnianie](#capture-and-share)
12. [Settings](#settings)
13. [Aplikacja na telefon](#the-phone-app)
14. [Praca z zespołem](#working-with-a-team)
15. [About i Logs](#about-and-logs)
16. [Zarządzanie danymi](#data-management)
17. [Ikona w zasobniku](#tray-icon)
18. [Skróty klawiszowe](#keyboard-shortcuts)
19. [Logowanie do TikToka (opcjonalne)](#signing-in-to-tiktok-optional)
20. [Co liczby obejmują, a czego nie](#what-the-numbers-do-and-do-not-cover)
21. [Dane innych osób](#other-peoples-data)

## Poruszanie się po aplikacji

### Menu

Menu po lewej ma dwie grupy. **Monitor**: Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search. **App**: Settings i About. Nad nim **Jump to…** znajduje wszystko po wpisaniu.

Na dole paska bocznego karta mówi, co robi aplikacja (Watching, Someone is live, Recording, Paused, Offline lub Do not disturb) oraz ile kont jest na żywo i nagrywanych. Pod nią są cztery przyciski:

| Przycisk | Co robi |
|---|---|
| **Pause** / **Resume** | Zatrzymuje i wznawia wszystkie sprawdzania |
| **Capture** | Otwiera menu Capture: zrzut ekranu, nagrywanie, tryb prezentacji |
| **Quiet** | Nie przeszkadzać: sprawdzanie trwa, alerty milkną |
| **Light** / **Dark** | Przełącza motyw |

Pinezka na górze paska bocznego trzyma go otwartego albo pozwala mu zmniejszyć się do ikon; zmniejszony wysuwa się, gdy na niego wskażesz.

Części, których nigdy nie używasz, możesz usunąć z menu: zobacz [Show these areas](#show-these-areas).

**Menu po lewej lub po prawej.** Przycisk obok pinezki na górze menu przenosi je na drugą stronę. Ten sam wybór to Settings → General → **Sidebar side**: Left, Right lub Follow the language (prawa strona dla arabskiego i urdu, lewa dla każdego innego języka). Przenosi się od razu, bez restartu.

### Back and Forward

*Zmiana w 2.3.1 (5 grudnia 2026): rzędu wcześniejszych stron już nie ma; kliknij prawym przyciskiem **Back**, aby zobaczyć ostatnie strony. Gdy wybrane jest jedno konto, początek paska to mówi ("Showing @… only") z **Show all accounts**. Ustawienie paska Back i Forward ukrywa teraz tylko Back i Forward: przełącznik konta zawsze zostaje.*

Pasek na górze każdej strony pokazuje, skąd przyszedłeś: kilka ostatnich stron, a potem pogrubioną stronę, którą widzisz. Kliknij wcześniejszą stronę, by wrócić prosto do niej. **Back** i strzałka do przodu są w prawym górnym rogu. Każda strona wraca taka, jak ją zostawiłeś: to samo konto, ta sama karta i to samo miejsce na stronie. **Alt+Left** i **Alt+Right** oraz boczne przyciski wstecz i dalej myszy robią to samo (w Browse te przyciski cofają i przesuwają do przodu stronę internetową). Settings → General → **Back and Forward bar** ukrywa pasek; klawisze i przyciski myszy nadal działają.

### Jedno konto czy wszystkie

*Zmiana z 5 grudnia 2026, po 2.3.0: Activity, Recordings, Search i Analytics nie mają już własnego pola konta; przełącznik na górze jest jedyny. Gdy pokazuje All accounts, Analytics podaje obok tytułu, które konto pokazuje.*

**Przełącznik konta** na górze każdej strony, obok Back, mówi, czyje liczby pokazuje aplikacja: **All accounts** albo jedno konto. Wybierz jedno, a każda strona za nim pójdzie: karty i liczniki Dashboard, Activity, Recordings, Search, lista na stronie Live i Analytics. Przełącznik jest podświetlony, gdy wybrane jest jedno konto, a **✕** obok niego wraca do wszystkich kont. Wybranie konta w polu konta w Activity, Recordings, Search lub Analytics ustawia też przełącznik. Strona Accounts zachowuje całą swoją listę i pokazuje wybrane konto. Alerty nadal przychodzą dla każdego konta. Wybór jest zapamiętywany po zamknięciu aplikacji.

### Cztery nawyki, które działają wszędzie

1. **Strzałka i trzy kropki.** W tabeli każdy wiersz ma na końcu strzałkę, która go otwiera, i trzy kropki, które otwierają jego menu. Dwukrotne kliknięcie i Enter też go otwierają. Jedno kliknięcie tylko zaznacza wiersz.
2. **Prawy przycisk myszy.** Każde konto, osoba, zakończony live i wpis aktywności ma menu ze wszystkimi drogami do niego. To to samo menu, które otwierają trzy kropki.
3. **Ctrl+K.** „Jump to…” znajduje każde konto, widza, obserwującego, stronę lub działanie w trakcie pisania.
4. **Wskazanie.** Każdy przycisk i ustawienie ma jednowierszową podpowiedź.

![Przejdź do czegokolwiek](images/dark_jump.png)

### Listy i tabele

Długie listy pokazują po 100 wierszy naraz, a pod nimi jest **Show more**. Strony dopasowują się do małego okna: rzędy przycisków zawijają się, a panele obok siebie układają się jeden pod drugim.

**Ludzie mają swoje zdjęcie** obok nazwy w każdej tabeli, a gdy zdjęcia nie zapisano, swoją inicjał. Słowa, które przypisują wiersz do rodzaju, takie jak „regular”, „rising”, „finished” czy „above”, są rysowane jako małe kolorowe etykiety. Kreska (–) oznacza, że aplikacja nie ma liczby, a nie zero.

**Eksportuj dowolną listę.** Kliknij prawym przyciskiem dowolną listę lub tabelę i wybierz **Export this list (CSV)** lub **Copy this list**. Zapisywana jest cała lista, nie tylko widoczne wiersze, do folderu `Exports`. Wiele list ma też przycisk **Export**.

**Kolor mówi, jak stoi liczba.** Wartość z oceną jest rysowana w swoim kolorze, a słowo zawsze zostaje obok: zielony dla powyżej Twojej normy, wzrostu („+12%”) lub posta, który wystrzelił, czerwony dla poniżej normy lub spadku („−8%”). Karty z liczbami w Dashboard i w Analytics też mają kolorową krawędź i liczbę: w Dashboard czerwony, gdy konto jest na żywo lub nie da się go sprawdzić, bursztynowy, gdy coś innego wymaga uwagi, zielony, gdy wszystko jest dobrze i powstały nagrania; w Analytics zielony lub czerwony według zmiany względem poprzedniego okresu.

**Tylko całe wiersze.** Wiersz, który nie mieści się w całości przy górnej lub dolnej krawędzi tabeli lub listy, nie jest rysowany, dopóki się nie zmieści, a kółko myszy zatrzymuje się na krawędzi wiersza. Tabela szersza niż jej panel przewija się na boki, a wskazanie komórki z uciętym tekstem pokazuje cały tekst.

**Sortowanie i rozmiar.** Kliknij nagłówek kolumny, by posortować całą listę (ponownie, by odwrócić, trzeci raz, by cofnąć). Przeciągnij krawędź nagłówka, by zmienić rozmiar kolumny, a przerwę między dwoma panelami, by zmienić ich rozmiar. Aplikacja pamięta, gdzie zostawiłeś podział.

**Szczegóły.** Kliknij wiersz prawym przyciskiem → **Details**, by zobaczyć, co stoi za jego liczbami: prezenty i komentarze osoby, kto wysłał prezent, co wydarzyło się w momencie z wyróżnieniem, jak przebiegła bitwa.

![Details: prezenty jednej osoby w live’ie](images/dark_details.png)

### Przypięte konta

Otwórz konto i naciśnij **Pin** albo kliknij je prawym przyciskiem gdziekolwiek → **Pin to the top of every list**. Przypięte konto jest pierwsze na każdej liście kont w aplikacji, z małą pinezką obok nazwy. Przypnij tyle, ile chcesz; **Unpin** z tych samych miejsc.

## Dashboard
![Dashboard](images/dark_dashboard.png)

Twój ekran główny. Wita Cię, a w prawym górnym rogu ma **Customise**, **Add account** i **Check all**.

*Zmiana w 2.3.1 (5 grudnia 2026): **Needs attention** pokazuje **All good**, gdy nic nie wymaga uwagi, a kliknięcie **Live right now**, **Recorded** lub **New posts** otwiera Live, Recordings lub Activity. **Check all** jest teraz zwykłym przyciskiem.*

**Cztery liczniki** są pierwsze: na żywo teraz, nagrane w 7 dni, nowe posty w 7 dni i ile rzeczy wymaga Twojej uwagi. Wskaż **Needs attention**, by przeczytać, co to jest.

Pod nimi strona składa się z sekcji. Sekcja jest tylko wtedy, gdy ma co pokazać.

| Sekcja | Co pokazuje |
|---|---|
| **Live now** | Wszyscy, którzy są na żywo, każdy z przyciskiem **Watch**. Kliknij wiersz prawym przyciskiem, by zobaczyć menu konta. |
| **Recorded and missed** | Najnowsze nagrania z długością i rozmiarem; kliknij jedno, by odtworzyć je z czatem. Pod nimi każdy live z ostatnich 7 dni, który nie został nagrany, z powodem. |
| **Last live against usual** | Dla każdego konta diamenty, szczyt widzów i długość jego najnowszego zakończonego live’a, oznaczone jako powyżej, poniżej lub jak zwykle. Kliknij wiersz, by otworzyć ten live. |
| **This week** | Diamenty i, jeśli to włączysz, kwota do wypłaty dla kont, które w ostatnich 7 dniach dostały prezenty. |
| **Supporters to thank** | Najlepsi darczyńcy najnowszych live’ów. **Copy thank-you list** kopiuje imiona jako zwykły tekst. |
| **Space left** | Wolne miejsce na dysku z Twoimi danymi, z ostrzeżeniem, zanim nagrywanie by się zatrzymało, i przyciskiem **Manage data**. |
| **Follower trend** | Wykres dla jednego konta z 24 godzin, 7 dni, 30 dni lub całego czasu. |
| **Recent activity** | Najnowsze zdarzenia. Kliknij jedno prawym przyciskiem, by odtworzyć ten moment lub otworzyć konto; **View all** otwiera Activity. |

„Zwykle” to wartość środkowa z dziesięciu poprzednich live’ów tego konta. Live liczy się jako powyżej lub poniżej od 40% nad nią lub pod nią, a przy mniej niż trzech wcześniejszych live’ach sekcja mówi, że na razie za mało danych.

**Customise** ukrywa sekcje i zmienia ich kolejność: odznacz jedną, by ją ukryć, przeciągnij albo użyj **Move up** i **Move down**. **Reset** w tym oknie przywraca wszystko. Home w aplikacji na telefon pokazuje te same sekcje w tej samej kolejności.

## Live
![Live](images/dark_live.png)

Dwa zadania na jednej stronie: oglądać, kto jest teraz na żywo, i odtwarzać zakończone live’y.

### Lista po lewej
Każde konto, które obserwujesz. **Live now** jest pierwsze, z tym, jak długo są na żywo, ilu ludzi ogląda i znakiem REC podczas nagrywania. **Offline** następuje potem, z tym, kiedy każde było ostatnio na żywo i ile jego live’ów jest zapisanych. Przypięte konta prowadzą w każdej grupie. Szukaj w prawym górnym rogu; kliknij konto prawym przyciskiem, by zobaczyć jego menu.

### Oglądanie live’a
Wybierz konto na żywo. Wideo gra po lewej, a karty są po prawej. W wąskim oknie karty przesuwają się pod wideo. Gdy karty mają mało miejsca, ich nazwy się skracają, a potem widać tylko symbole; wskaż symbol, by zobaczyć jego nazwę.

| Karta | Co pokazuje |
|---|---|
| Chat | Komentarze, prezenty, obserwacje i dołączenia, gdy się dzieją. Kliknij nazwę, by zobaczyć menu tej osoby. |
| Gifts | Każdy prezent, od najnowszego. |
| Top gifters | Wszyscy, którzy dali prezent od połączenia aplikacji: diamenty, prezenty i udział. |
| Ranking | Własny ranking TikToka dla pokoju. TikTok wysyła swoją aktualną czołówkę; aplikacja zachowuje wszystkich, których sklasyfikowała. |
| People | Wszyscy widziani w pokoju i co każdy zrobił. Filtruj według roli lub szukaj po nazwie. |
| Guests | Kto jest na ekranie z hostem. Imiona pojawiają się, gdy TikTok lub czat je ujawni. |
| Stats | Teraz ogląda, szczyt, wszyscy widzowie, czas na żywo, komentarze, prezenty, diamenty, darczyńcy, obserwacje i polubienia. |

![Pasek bitwy: bitwa drużynowa, jeden na jednego, cztery strony i zakończona bitwa](images/battle_bars.png)

Nad wideo:

1. **Battle bar.** W bitwie: oba wyniki, podział, pozostały czas i najlepsi wspierający każdej strony, a potem wynik. W bitwie drużynowej każda drużyna jest jedną stroną, nazwaną przez swoich hostów, z punktami każdego hosta pod spodem. Trzy lub więcej stron pokazuje się jako lista z rankingiem.
2. **Game board.** W live’ie z wieloma gośćmi: punkty wszystkich na ekranie, najlepsi pierwsi, z zaznaczonym hostem.

Elementy sterujące w nagłówku podglądu: wyciszenie i głośność, **Record**, **Mark** (Ctrl+M), by oznaczyć moment, współpilot, otwarcie w Browse i zamknięcie.

**Before you go live** na stronie Live konta otwiera Twoją listę kontrolną i plan tygodnia. Zobacz [Before you go live](#before-you-go-live).

### Zakończone live’y
![Zakończone live’y konta](images/dark_live_past.png)

Wybierz dowolne konto i wybierz **Past lives** (to jedyny widok dla konta offline). Każdy zapisany live to wiersz z datą, długością, szczytem widzów, diamentami, darczyńcami, komentarzami i informacją, czy istnieje nagranie. Kliknij nagłówek, by posortować, i użyj pola, by znaleźć live. Naciśnij strzałkę na końcu wiersza (albo kliknij dwukrotnie, albo Enter), by otworzyć live, a trzy kropki, by zobaczyć jego menu.

![Karta Stats zakończonego live’a](images/dark_pastlive_stats.png)

Zakończony live ma cztery karty:

1. **Replay.** Nagranie z całą resztą poruszającą się w zgodzie z nim. Zobacz niżej.
2. **Stats.** Sześć kluczowych liczb, wykres minuta po minucie, bitwy i gry tego live’a oraz momenty z wyróżnieniem.
3. **Gifts.** Najlepsi darczyńcy, największe prezenty i rodzaje prezentów z całego live’a.
4. **People.** Wszyscy widziani, najaktywniejsi w czacie, goście i nowi obserwujący.

Otwórz prezent, gościa, bitwę lub moment z wyróżnieniem na tych kartach (strzałka albo dwukrotne kliknięcie), by przenieść Replay do tego momentu. **Report** tworzy stronę o tym live’ie do wysłania hostowi: zobacz [Raport z live’a do wysłania](#a-report-of-a-live-to-send).

### Replay
![Replay z czatem poruszającym się w zgodzie z wideo](images/dark_replay.png)

Replay ma układ jak podgląd live’a, z tymi samymi siedmioma kartami w tej samej kolejności. Każda karta pokazuje live taki, jaki był w odtwarzanym momencie, więc Top gifters, Ranking, Guests i Stats zmieniają się w trakcie odtwarzania nagrania, a pasek bitwy i plansza gry pojawiają się nad wideo, gdy były włączone.

1. **Timeline.** Fiolet pokazuje nagrane odcinki. Żółte znaczniki to największe prezenty, niebieskie to dołączający goście, czerwone oznaczają początek lub koniec bitwy. Legenda pod paskiem nazywa każdy kolor i podaje liczbę. Wskaż blisko znacznika, a podpis nad paskiem poda czas i co to jest; kliknij, by tam przeskoczyć. Kliknięcie znacznika startuje trzy sekundy przed nim, więc widzisz, jak się to dzieje. Kliknij gdziekolwiek indziej, by przeskoczyć do tego punktu, albo przeciągnij.
2. **Karta Chat.** Filtruj według wszystkiego, czatu, prezentów lub obserwacji, gości i bitew. Szukaj po słowie lub osobie. Kliknij wiersz, by tam przeskoczyć. **Follow the video** trzyma listę na bieżącym momencie.
3. **Controls.** Odtwarzanie, 10 sekund wstecz i do przodu, prędkość od 0.5× do 4×, głośność i otwarcie pliku.
4. **Kilka nagrań** jednego live’a jest łączonych na jednej osi czasu. Tam, gdzie nie ma nagrania, czat i prezenty idą dalej bez wideo.
5. **Wcale nie ma nagrania?** Replay przechodzi przez czat i prezenty na ich własnym zegarze.

![Oś czasu Replay: podpis nad znacznikiem i legenda kolorów pod paskiem](images/dark_replay_timeline.png)

![Top gifters w odtwarzanym momencie](images/dark_replay_gifters.png)

**Whole live.** Ostatnia karta to ta, która nie porusza się z wideo. Obejmuje live od początku do końca:

1. Dziesięć liczb: czas na żywo, szczyt i wszyscy widzowie, diamenty i ich szacowana wartość, prezenty, darczyńcy, komentarze, nowe obserwacje i polubienia.
2. **What stands out**: najlepszy darczyńca i jego udział, jak mało osób dało połowę diamentów, największy prezent, najbardziej ruchliwa minuta i ile dano podczas bitew.
3. **Top gifters, whole live**: wszyscy, którzy dali prezent, w rankingu, z udziałem, prezentami, największym prezentem i pierwszym prezentem.
4. **How gifting was spread**: udział 1, 5 i 10 najlepszych darczyńców, prezenty według wielkości oraz udział dany w pierwszych i ostatnich dziesięciu minutach.
5. **Biggest gifts**, **Gift types**, wykres minuta po minucie, **Battles**, **Games on screen**, **Most active in chat** i **Highlights**.

Otwórz wiersz, by odtworzyć ten moment. Na karcie Top gifters przełączaj się między **Up to this moment** i **Whole live**.

![Cały live, od początku do końca](images/dark_replay_whole.png)

Replay pozostaje szybki przy bardzo ruchliwych live’ach: ten z ponad 100 000 zapisanych momentów otwiera się w mniej niż sekundę.

### Klip z napisami
W replay **Clip with captions…** wycina odcinek nagrania, do dziesięciu minut, jako pionowe wideo (1080×1920) z wypalonym czatem tego odcinka, a prezenty jako wyróżnione wiersze. Wybierz położenie (góra, środek lub dół, z dala od własnych przycisków TikToka), rozmiar, ciemne tło za każdym wierszem i ile wierszy widać naraz.

Czego to nie robi: napisy to czat, a nie to, co powiedziano. Aplikacja nie zamienia mowy na tekst. Przycisk jest tylko wtedy, gdy live był nagrany, i wymaga ffmpeg. Samo nagranie się nie zmienia, a klip nigdy nie zastępuje starszego. Klipy są zapisywane w `Clips/<account>` w folderze danych.

![Zrób klip z napisami: odcinek, położenie i rozmiar](images/dark_clip_captions.png)

### Raport z live’a do wysłania

Otwórz zakończony live i naciśnij **Report**; w Analytics to Host → Broadcasts → **Export** → **Report to send to the host…**. Dostajesz jedną stronę o tym live’ie: kiedy był i jak długo, szczyt i średnia widzów, diamenty i ich szacowana wartość (oraz kwota do wypłaty, gdy jest włączona), nowi obserwujący i komentarze; komu podziękować (najlepsi darczyńcy, osoby, które dały po raz pierwszy, wspierający, którzy wrócili); największe prezenty, goście i wyniki bitew; co powtórzyć; oraz jak live wypadł na tle zwykłego poziomu konta.

**Save HTML** zapisuje go jako jeden plik, który otworzy każda przeglądarka, także na telefonie. Aby zrobić PDF, otwórz go w przeglądarce i wydrukuj. **Copy text** wkłada ten sam raport do schowka jako zwykły tekst dla komunikatora. Gdy **Digest after every live** jest włączone (Settings → Live helpers, domyślnie włączone), raport jest też zapisywany sam w folderze Exports po każdym live’ie, który aplikacja śledziła, a alert „After the live” ma przycisk **Report**, który go otwiera.

Raport wymienia widzów i to, co dali. Wysyłaj go tylko osobom, które powinny to zobaczyć. Aplikacja nikomu go nie wysyła: robisz to Ty. Powstaje z tego, co aplikacja widziała podczas połączenia; gdy jest za mało do porównania, pisze „not enough yet”.

![Raport z jednego live’a, gotowy do wysłania hostowi](images/dark_live_report.png)

## Browse
Pełna przeglądarka TikToka wewnątrz aplikacji, zbudowana na Chromium. Obserwowane konta są po lewej; kliknij jedno, by otworzyć jego profil, a potem przełączaj się między profilem, filmami i live’em. Kliknij film, by odtworzyć go w panelu po prawej, gdzie możesz go też zapisać. Pasek adresu przyjmuje każdy link do TikToka.

## Accounts
![Accounts](images/dark_accounts.png)

Lista po lewej pokazuje każde konto z trendem obserwujących i etykietą Live, Issue, Pending lub Disabled. Przypięte konta są pierwsze. Kliknij konto prawym przyciskiem, by zobaczyć jego menu.

**Add account** przyjmuje @nazwy użytkowników i linki do profili TikToka, jeden lub wiele, i nic poza tym. Gdy wklejasz, pole mówi, które konta doda i które fragmenty nie są nazwą użytkownika. Można obserwować tylko publiczne konta i nie używa się żadnego logowania.

Dla wybranego konta:

1. **Header:** nazwa, @nazwa użytkownika, bio, obserwujący, obserwowani, polubienia i posty oraz **Pin**.
*Zmiana w 2.3.1 (5 grudnia 2026): przyciski to **Watch live** (podczas live’a), **Check now**, **More** i przełącznik **Monitoring**. **More** zawiera **Browse their TikTok**, **Overrides…** i **Stop watching and remove…**; kosza obok przełącznika już nie ma.*

2. **Buttons:** **Check now**, **Watch live** (gdy jest na żywo), **Browse**, **Overrides**, przełącznik **Monitoring** i kosz.
3. **Overview:** notatka przekazania, historia obserwujących i najnowsze posty.
4. **Posts & stories:** wszystko, co zapisano. Kliknij prawym przyciskiem: Open, Save a copy, Show in folder, Download now, Download all not yet saved, Open in browser tab i Copy link.
5. **Recordings:** nagrane live’y tego konta. Otwórz jeden, by odtworzyć go z czatem i prezentami. Nagrania wszystkich kont razem są na stronie [Recordings](#recordings).
6. **Chat logs:** zapisany czat każdego połączonego live’a. Zaznacz i naciśnij Delete, by usunąć; trafiają do Kosza. Czat live’a, którego nagranie jest oznaczone Keep for ever, zostaje nietknięty, chyba że powiesz inaczej.
7. **Followers** i **Following:** zapisane listy, po 100 naraz, z wyszukiwaniem, **Current** i **No longer listed**, **Sync** i **Export CSV**. Lista dopasowuje się do okna.

**Overrides** daje jednemu kontu własne godziny sprawdzania, nagrywanie, pobieranie i alerty.

**Notatka przekazania** to krótka notatka „dla tego, kto jest następny”: co jest zaplanowane, na co uważać. Mogą ją czytać wszyscy sparowani z aplikacją na telefon. Zobacz [Praca z zespołem](#working-with-a-team).

*Zmiana w 2.3.1 (5 grudnia 2026): konto usuwa się przez **More** → **Stop watching and remove…**; reszta jak poniżej.*

**Usunięcie konta** (kosz) najpierw pyta. Okno otwiera się od razu i liczy pliki konta w tle; potem oferuje **Also remove its library** z liczbą plików i ich rozmiarem. Zaznacz to, a jego posty, relacje, nagrania, logi czatu, klipy i eksporty trafią do Kosza. Folder z nagraniami oznaczonymi Keep for ever zostaje tam, gdzie jest, tak samo foldery współdzielone z innym kontem.

## Recordings

![Recordings: każde nagranie z każdego konta na jednej liście](images/dark_recordings.png)

Każde nagranie z każdego konta na jednej liście, od najnowszego. Szukaj po nazwie konta lub dacie (działa też dzień tygodnia) albo wybierz jedno konto na górze. Kolumny to konto, data, długość, rozmiar, status i plik.

| Zrób to | Jak |
|---|---|
| Odtwórz z czatem i prezentami | **Play**, strzałka, dwukrotne kliknięcie lub Enter |
| Otwórz we własnym odtwarzaczu wideo | Trzy kropki → **Open in your video player** |
| Znajdź plik | **Show in folder** |
| Zabezpiecz przed każdym czyszczeniem | **Keep for ever** |
| Odtwórz lub zapisz na telefonie | Trzy kropki → **Send to phone…** |
| Usuń | **Delete** albo klawisz Del. Trafia do Kosza po pytaniu |

**Keep for ever.** Żadne czyszczenie, ręczne ani automatyczne, nie usuwa zachowanego nagrania, czatu i prezentów jego live’a ani obrazu z niego zrobionego. „Recordings to keep per account” też je pomija. Ręczne usunięcie zachowanego nagrania najpierw pyta o nie z nazwy.

**Send to phone…** pokazuje kod. Zeskanuj go telefonem sparowanym z aplikacją na telefon i podłączonym do tej samej sieci Wi-Fi: nagranie odtworzy się tam, a przeglądarka telefonu może je zapisać. Kod nie zawiera klucza, więc telefon, który nie jest sparowany, zostanie najpierw poproszony o parowanie. Wymaga to włączonej aplikacji na telefon (Settings → Phone app).

### Status i pominięte live’y

Druga karta strony i pasek obok kart odpowiadają na pytanie „czy nagrywanie działa?”.

**Recording status** mówi **Recording**, **Armed** (live’y będą nagrywane same) lub **Not armed**, jednym zdaniem, z wolnym miejscem na dysku nagrań. **Accounts** wymienia każde konto jako nagrywane samo lub nie, z powodem. Problem, na przykład brak ffmpeg lub pełny dysk, jest pokazany z przyciskiem, który go naprawia.

**Missed lives** wymienia trzy rodzaje:

| Rodzaj | Znaczenie | Alert? |
|---|---|---|
| **Not recorded** | Live się odbył, a nagranie nie powstało, na przykład bo dysk był pełny, nie znaleziono ffmpeg albo aplikacja nie mogła dołączyć | Tak |
| **Recorded in part** | Nagranie zaczęło się późno, urwało się albo osiągnęło maksymalną długość. Wpis mówi, ile brakuje | Tak |
| **May have been missed** | Aplikacja nie mogła sprawdzać przez dwadzieścia minut lub dłużej: była zamknięta, komputer spał, sprawdzanie było wstrzymane albo TikTok był nieosiągalny lub ograniczał sprawdzanie | Nie, tylko na liście |

Czego nie potrafi: aplikacja nie może wiedzieć, czy ktoś był na żywo, gdy nie działała. „May have been missed” mówi, kiedy nie patrzyła, a nie że live się odbył. Konto z wyłączonym nagrywaniem jest wymienione jako „Recording was off for this account”, bez alertu.

![Status nagrywania i lista pominiętych live’ów](images/dark_recordings_status.png)

## Activity
Oś czasu wszystkiego, co aplikacja zauważyła. Filtruj według rodzaju (Live, Posts, Profile, Guests & audience, System), konta, okresu lub tekstu. Otwórz wpis strzałką albo dwukrotnym kliknięciem. Trzy kropki lub prawy przycisk myszy dają **Replay this moment of the live**, prezenty i osoby tego live’a, post lub plik oraz podmenu osoby i konta, których to dotyczy.

## Analytics

Dla hostów i montażystów. Wszystko tutaj jest wyliczane z live’ów, do których aplikacja była podłączona, więc obserwuj własne konto, by dostać własne liczby. Wybierz konto w prawym górnym rogu.

Strona ma jeden pasek, któremu podlega każdy widok: **okres**, czy **porównać z poprzednim okresem**, ile **wart jest diament** i miesięczny **Goal** konta. Pod nim jest sześć soczewek.

| Soczewka | Widoki |
|---|---|
| **Overview** | Overview, Goals, Forecast |
| **Host** | Broadcasts, Scorecard, What to repeat, Length, Best times, Battles, Chat topics |
| **Posts** | Scoreboard, Growth, Best time to post, Post by post, Posts and lives |
| **Gifters** | Over time, Gifters, Gifts, Gift timing, Lifecycle, Win back, Supporters, Thank-you list |
| **Audience** | Funnel, Loyalty, Followers, New followers, Guests, Shared audience, From TikTok Studio |
| **Reports** | Reports (raport jednostronicowy, PDF, rok w podsumowaniu), Hosts side by side, Rival, Income by month |
| **Explore** | Pokrój zapisane live’y, jak chcesz (zobacz [Explore](#explore-slice-and-dice)) |

Każdy widok odpowiada na jedno pytanie i ma ten sam kształt: odpowiedź w zdaniu lub dwóch, najważniejsze liczby, jeden wykres, potem tabele. Tabele sortują, eksportują i otwierają Details jak każda inna.

![Przegląd Analytics](images/dark_analytics_overview.png)

**Summary.** Każda soczewka otwiera się na swoim **Summary**, pierwszej karcie jej rzędu: dwie lub trzy najważniejsze odpowiedzi tej soczewki z główną liczbą, jeden wykres i lista każdego widoku soczewki z tym, co mówi. **See more** pod odpowiedzią lub **Open** obok widoku pokazuje ten widok w całości. Podsumowanie jest liczone w tle, więc strona otwiera się od razu i mówi o tym, gdy liczy.

![Podsumowanie soczewki: najważniejsze odpowiedzi, jeden wykres i każdy widok soczewki](images/dark_analytics_summary.png)

**W wąskim oknie** pasek i karty zostają po jednym w wierszu. Element, który się nie mieści, przechodzi do **More** na końcu paska; karty, które się nie mieszczą, czekają pod **More views**, a soczewki pod **More lenses**. Nic nie jest usuwane.

**Okresem** może być cały czas, ostatnie 7, 30 lub 90 dni, ten miesiąc, zeszły miesiąc, ten rok albo **Custom dates…** dla dowolnych dwóch dat.

**Host → Broadcasts** to lista live’ów: jeden wiersz na zapisany live z datą, długością, szczytem widzów, diamentami, darczyńcami, komentarzami i informacją, czy jest nagranie. Kliknij wiersz, by zobaczyć pod spodem jego raport; naciśnij strzałkę na końcu wiersza (albo kliknij dwukrotnie, albo Enter), by otworzyć live z jego replay, a trzy kropki, by zobaczyć jego menu. Ta sama lista jest używana wszędzie tam, gdzie aplikacja wymienia zakończone live’y.

**Gifters → Over time** to dawanie prezentów w całym okresie, pocięte na dni, tygodnie lub miesiące (wybrane za Ciebie albo wybierz przez **Steps**): diamenty, wartość, prezenty, darczyńcy i najlepszy darczyńca każdego kroku, a potem kto dawał w całym okresie. Przełącz **This account** na **All accounts together**, by zsumować wszystkie konta. Niżej każde dodane konto jest pokazane obok siebie, krok po kroku i w sumie, każde po własnej wartości diamentu.

![Prezenty w czasie](images/dark_analytics_giving.png)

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

Niektóre widoki i pytanie, na które każdy odpowiada:

| Widok | Na co odpowiada |
|---|---|
| Host → Broadcasts | Jak poszedł jeden live? Raport, momenty z wyróżnieniem, klipy, Replay, highlight reel i eksporty. |
| Host → Scorecard | Jak idą moje live’y ogólnie? Wnioski, osiem kluczowych liczb ze zmianą, wykres live po live’ie, każdy live w tabeli, lojalność widzów i bilans bitew. |
| Host → Best times | Kiedy moje live’y wypadają najlepiej? Mapa cieplna tydzień po godzinie. |
| Gifters → Gifters | Kto daje i jak się to zmienia? Każdy darczyńca z segmentem i trendem, rosnący, odpływający, nowi darczyńcy i kto wraca. |
| Gifters → Gifts | Co dostaję? Sumy i wartość, rodzaje prezentów, wielkości, czas, serie i segmenty. |
| Gifters → Supporters | Kto się pojawia? Każdy, kto dał prezent lub pisał na czacie, z notatkami i **Gone quiet**. |
| Audience → Followers | Który live lub post przyniósł obserwujących, a po którym były straty? |
| Audience → Guests | Co działo się, gdy każdy gość był na ekranie? Którzy hosty mają wspólną widownię? |
| Reports → Rival | Jak wypadam na tle jednego innego hosta, którego obserwuję? |

![Scorecard](images/dark_scorecard.png)

![Tablica darczyńców](images/dark_gifters.png)

### Posts: scoreboard, growth i best time

Soczewka **Posts** powstaje z tego, co sprawdzanie postów już zapisuje: publiczne liczby wyświetleń i polubień każdego niedawnego posta, odnotowywane mniej więcej co godzinę przez jego pierwsze 14 dni (Settings → Posts → Performance). Nic dodatkowego nie jest pobierane, a relacje nie są liczone.

| Widok | Co pokazuje |
|---|---|
| **Scoreboard** | Każdy post z wyświetleniami, polubieniami i wskaźnikiem polubień oraz wyświetleniami po 1 godzinie, 24 godzinach i 7 dniach. Każde z trzech jest oznaczone **above**, **below** lub **usual**. |
| **Growth** | Czy każdy post **still growing**, czy **finished**, kiedy skończony post się wypłaszczył, jak niedawny post wypada teraz na tle Twojej normy i krzywa wyświetleń od publikacji dla najnowszych postów. |
| **Best time to post** | Dzień tygodnia i godzina publikacji na tle wyświetleń po 24 godzinach. |

**Komentarze, udostępnienia i zaangażowanie.** Te same odczyty zapisują teraz także komentarze i udostępnienia każdego posta, z listy, którą sprawdzanie postów i tak pobiera. Scoreboard pokazuje je w trzech kolumnach na końcu tabeli, **Comments**, **Shares** i **Engagement** (polubienia, komentarze i udostępnienia zsumowane, podzielone przez wyświetlenia, od 100 wyświetleń), z kartą dla każdej nad nią. Post odczytany tylko przed tą wersją pokazuje – zamiast 0.

![Scoreboard postów: każdy post na tle normy konta](images/dark_analytics_scoreboard.png)

Jak je czytać:

1. **Twoja norma** to wartość środkowa, w tym samym wieku, z 20 ostatnich innych postów konta. Post jest nazwany powyżej lub poniżej tylko wtedy, gdy co najmniej 5 innych postów ma odczyt w tym wieku; do tego czasu pokazuje samą liczbę. Powyżej to co najmniej 1.25 raza normy, poniżej co najwyżej 0.8 raza.
2. **Kreska (–) oznacza nieznane.** Odczyty dzieli mniej więcej godzina, więc „wyświetlenia po 24 godzinach” są wyliczane między odczytami po obu stronach. Gdy żaden odczyt nie jest dość blisko, jak przy poście, który był już stary, gdy dodałeś konto, albo opublikowanym, gdy aplikacja była zamknięta, aplikacja pokazuje – i nie zgaduje.
3. **Finished** znaczy, że ostatnie 24 godziny odczytów dodały mniej niż 2% do wyświetleń posta. Przy mniej niż 24 godzinach odczytów post jest **too new to say**.
4. **Najlepszy dzień i najlepsza godzina** są nazwane tylko wtedy, gdy co najmniej dwa dni (lub godziny) mają po 3 posty; w przeciwnym razie widok mówi „not enough posts yet”. Dzień i godzina to czas Twojego komputera. Pokazuje, kiedy Twoje posty wypadły dobrze, a nie dlaczego.
5. **Wskaźnik polubień** to polubienia podzielone przez wyświetlenia, pokazywane od 100 wyświetleń.

Te trzy liczby (5 postów dla normy, 3 posty dla dnia lub godziny i mnożnik niżej) są w Settings → Goals & reports → Analytics.

**Post wystrzeliwuje.** Gdy post w wieku od 1 godziny do 3 dni ma co najmniej 100 wyświetleń i co najmniej 3 razy więcej wyświetleń niż Twoje posty zwykle mają w tym samym wieku, aplikacja informuje Cię raz o tym poście, na komputerze i na telefonie, i dodaje go do Activity. Przełączniki okienka i telefonu są w Settings → Notifications → **A post is taking off**. Mnożnik można ustawić dla każdego konta. Alert wymaga świeżego odczytu, więc przychodzi tylko wtedy, gdy aplikacja działa.

Te same trzy widoki są w aplikacji na telefon w **Insights**: Posts, Post growth i Best time to post.

### Explore: pokrój i zbadaj

![Explore: diamenty według dnia tygodnia i pory dnia, jako mapa cieplna](images/dark_insights_explore.png)

**Explore** odpowiada na pytania, których nie zadaje żaden stały widok. Wybierz, co liczyć (prezenty, komentarze, obserwacje, udostępnienia lub live’y), jak to zsumować (liczba, diamenty, wartość, różne osoby, na live lub udział w sumie), czym jest każdy wiersz i, jeśli chcesz, czym jest każda kolumna. Konto i okres to te z paska, jak w każdym innym widoku.

| Wiersze i kolumny mogą być | |
|---|---|
| Czas | Dzień tygodnia, pora dnia (pasma czterogodzinne), godzina, dzień, tydzień, miesiąc, live, minuty od początku live’a (kroki po dziesięć) |
| Ludzie i prezenty | Osoba, segment darczyńcy (whale, regular, new…), prezent, wielkość prezentu |
| Co się działo | W trakcie bitwy (tak lub nie), gość na ekranie (tak lub nie) |

1. **Dwa wymiary pokazują się jako mapa cieplna**: im ciemniejsza komórka, tym większa liczba, z sumami na końcu każdego wiersza i kolumny. Jeden wymiar pokazuje się jako słupki. **Show as** w każdej chwili przełącza na zwykłą tabelę.
2. **Kliknij komórkę, słupek, wiersz lub kolumnę**, a **Behind the numbers** wymieni prezenty, komentarze lub obserwacje, które się na nią składają. Kliknij jedną dwukrotnie, by odtworzyć ten moment w Replay; kliknij osobę prawym przyciskiem, by zobaczyć jej menu.
3. **Filtry**: w czasie bitew lub poza nimi, z gościem lub bez, prezenty od tylu diamentów, jedna osoba, jeden prezent. **Clear filters** pokazuje znów wszystko.
4. **Porównanie z poprzednim okresem**: gdy pasek porównuje, podsumowanie mówi, jak zmieniła się suma, a wycinek według jednego wymiaru, który nie jest datą, dostaje kolumny **Period before** i **Change**.
5. **Widoki**: sześć startowych (kiedy wpadają diamenty, prezenty w trakcie live’a, kto daje w bitwach, rodzaje prezentów według miesiąca, czat według pory dnia, segmenty i goście) oraz widoki, które zapisujesz przez **Save view**. Kliknij swój prawym przyciskiem, by zmienić nazwę, zastąpić lub usunąć. Wycinek na ekranie jest zapamiętywany po zamknięciu aplikacji.
6. **Export** zapisuje tabelę wycinka jako plik CSV.

„Stands out” wskazuje największą komórkę, gdy jest co najmniej półtora raza większa niż komórka środkowa; mówi, gdzie patrzeć, a nie dlaczego. Fakt bez wartości dla wymiaru (komentarz nie ma prezentu) jest wymieniony pod –. Liczone są tylko zapisane live’y.

### Thank-you list

**Gifters → Thank-you list** powstaje po każdym live’ie, dla najnowszego live’a w okresie z paska. Wymienia najlepszych darczyńców i co wysłali, osoby, które dały po raz pierwszy, wspierających, którzy wrócili po pominięciu trzech live’ów lub więcej, osoby, które dawały w trzech lub więcej live’ach z rzędu, nowych obserwujących i gości. Trzy przyciski **Copy** wkładają do schowka gotowy tekst: krótki do opisu, dłuższy do przypiętego komentarza i same @nazwy.

Imiona są takie, jak napisał je każdy widz. „First time” i „back” są oceniane względem live’ów, które aplikacja zapisała, a nie względem live’ów, których nie nagrała. Aplikacja niczego nie publikuje: wklejasz tekst tam, gdzie chcesz.

### Income by month

**Reports → Income by month** sumuje każdy miesiąc roku: live’y, godziny na żywo, diamenty, ich szacowaną wartość według Twojej wartości diamentu oraz, gdy **Show take-home money** jest włączone (Settings → Goals & reports → Take-home), udział platformy, opłatę agencji i to, co zostaje. Pokazuje rok, w którym kończy się okres z paska. **Save as a spreadsheet (CSV)** i **Save a page to print** zapisują tabelę w folderze Exports, z wartością diamentu, udziałami, walutą, datą i kontami podanymi na górze.

To są szacunki z prezentów, które aplikacja widziała w zapisanych live’ach. To nie są kwoty wypłat TikToka. Live, którego aplikacja nie nagrała, nie występuje, a live, który widziała tylko częściowo, jest częściowy: ostatnia kolumna liczy live’y w miesiącu, w których aplikacja utraciła połączenie, przez pięć minut lub dłużej nic nie słyszała albo zatrzymała się przed końcem. Aplikacja nie potrafi stwierdzić, że dołączyła do live’a po jego rozpoczęciu.

![Income by month: szacunek z prezentów, które aplikacja widziała](images/dark_analytics_income.png)

### Liczby z TikTok Studio

**Audience → From TikTok Studio** pokazuje liczby, które właściciel konta pobrał z TikToka, obok tego, co aplikacja zmierzyła sama. Aplikacja nie loguje się do tego do TikToka; wybierasz pobrany plik.

1. W TikTok Studio (w sieci, zalogowany jako właściciel konta) otwórz strony analityki. Każda ma sposób pobrania swoich danych dla zakresu dat, jako plik CSV lub XLSX. TikTok co jakiś czas przenosi te przyciski, więc szukaj **Download data** lub **Export** przy zakresie dat.
2. W TT HostKit otwórz Analytics → Audience → From TikTok Studio i naciśnij **Import from TikTok Studio…**, a potem wybierz plik.
3. Sprawdź podgląd. Wymienia każdą kolumnę w pliku, z przykładami, i mówi, które aplikacja znała z nazwy. Ustaw, czym jest nieznana kolumna, zachowaj ją pod jej własną nazwą albo pomiń. Jeśli daty można odczytać na dwa sposoby (03/04 jako 3 kwietnia lub 4 marca), wybierz który.
4. Naciśnij **Import**. Przed tym nic nie jest zapisywane. Ponowny import tego samego pliku niczego nie zmienia; nowszy plik zastępuje liczby dla dni, które obejmuje.

Przeczytaj podgląd uważnie. Aplikację napisano bez próbki własnych plików TikToka, więc znane jej nazwy kolumn to najlepsze domysły, a TikTok może nazywać je inaczej w Twoim języku lub je zmienić. Dlatego nic nie jest zapisywane, dopóki nie zobaczysz każdej kolumny.

Najlepiej działają pliki z jednym wierszem na dzień. Aplikacja czyta plik na Twoim komputerze i nigdzie go nie wysyła, nigdy nie liczy zawartych w nim formuł i odrzuca pliki, które są zbyt duże lub nie są zwykłym arkuszem. Zaimportowane liczby są zawsze oznaczone jako liczby zaimportowane z TikToka: aplikacja ich nie zmierzyła i nie może ich sprawdzić. **Remove imported numbers…** usuwa je z powrotem dla tego konta i niczego innego nie rusza.

Thank-you list, Income by month i liczby ze Studio są też w aplikacji na telefon w **Insights** (import pliku robi się na komputerze).

### Profil darczyńcy
![Profil darczyńcy](images/dark_gifter_profile.png)

Kliknij dowolnego darczyńcę prawym przyciskiem i wybierz **Gifter profile**. Jedno okno pokazuje, jak widz dawał jednemu hostowi: segment, trend, diamenty, wartość, miejsce i udział, live’y, w których dawał, największy prezent, kiedy w live’ie zwykle daje, dawanie podczas bitew lub z gościem na ekranie, ulubione prezenty i tabelę live po live’ie. Przełączaj między **All time**, 90, 30 lub 7 dni i **One live**; w jednym live’ie dostajesz każdy prezent ze skokiem do tego momentu.

### W transmisji
Wybierz live w Host → Broadcasts:

1. **Replay** odtwarza nagranie z czatem i prezentami.
2. **Highlight reel** tnie najlepsze momenty na jedno pionowe wideo. Live musi być nagrany.
3. **Clip**, obok każdego momentu z wyróżnieniem, wycina ten moment za pomocą ffmpeg.
4. **Export** daje raport do wysłania hostowi, raport transmisji (HTML), listę rozdziałów, CSV znaczników, DaVinci Resolve EDL, napisy z czatu (SRT) i CSV czatu oraz karty do udostępnienia.

### Przyciski na górze Analytics
1. **Weekly digest** tworzy teraz jednostronicowe podsumowanie tego tygodnia. Powstaje też w dniu i o godzinie z Settings → Weekly digest.
2. **Co-pilot** otwiera współpilota, opisanego dalej.

## Współpilot live’a i narzędzia na live

Współpilot to małe okno zawsze na wierzchu dla Twojego własnego live’a: pytania bez odpowiedzi, wracający wspierający, nowi na czacie, alerty i Twój cel. Otwórz go przez **Co-pilot** w Analytics lub przycisk oka w podglądzie live’a. Może otworzyć się sam, gdy Twoje własne konto wejdzie na żywo (Settings → Live co-pilot).

Jedno obowiązuje dla wszystkiego tutaj: **aplikacja tylko czyta live’a. Nie potrafi pisać na czacie.** Zasady i wyniki mówisz sam, na głos.

Przycisk menu na górze wybiera, które panele się pokazują; pusty panel mówi, co się w nim pojawi. Okno ma trzy karty: **Chat**, **Giveaway** i **Poll**.

![Współpilot z kartami Giveaway i Poll oraz przyciskiem głośnika](images/copilot_tools.png)

### Before you go live

Otwórz go przez **Before you go live** na stronie Live konta albo z menu współpilota.

1. **Checklist.** Twoja własna lista do odhaczenia przed startem. Ptaszki znikają, gdy live się skończy.
2. **Weekly plan.** Twoje terminy live’ów na tydzień. Dostajesz alert przed każdym terminem, 15 minut wcześniej, jeśli nie zmienisz **Remind me**, jako okienko na komputerze i, jeśli alerty na telefon są włączone, na telefonie. Plan mówi, czy ostatni termin się odbył.
3. **Suggested time.** Gdy zapisane są trzy live’y, godzina jest sugerowana na podstawie Twoich Best times.

Czego to nie robi: nie rozpoczyna live’a ani niczego nie publikuje, a przypomnienie przychodzi tylko wtedy, gdy aplikacja działa. „No live was seen” znaczy, że aplikacja żadnego nie zauważyła; live, którego nie widziała, nie jest liczony.

### Alerty głosowe i dźwiękowe

Kliknij przycisk **głośnika** we współpilocie. Gdy współpilot jest otwarty dla live’a, komputer może powiedzieć prezent o wybranej wielkości lub większy („Maya sent a Lion”), przybycie najlepszego wspierającego i, jeśli je włączysz, nowych obserwujących oraz pytania. Każde zdarzenie może być zamiast tego krótkim dźwiękiem. Ustawienia są też w Settings → Live helpers → Voice alerts.

1. Wiersze nigdy się nie nakładają. W burzy prezentów najstarsze czekające wiersze są odrzucane, a wiersz, który czekał zbyt długo, jest pomijany.
2. Przycisk głośnika wycisza od razu.
3. Imiona są czytane tak, jak napisał je widz, bez emoji. Osoby, które wymazałeś, nigdy nie są wymieniane.

Czego to nie robi: działa tylko wtedy, gdy współpilot jest otwarty dla tego live’a, i jest słyszane tylko na Twoim komputerze; nic nie jest wysyłane do live’a. Jeśli Twoja transmisja przechwytuje dźwięk komputera, Twoi widzowie też to usłyszą. Komputer bez zainstalowanego głosu odtwarza zamiast tego krótkie dźwięki.

### Giveaway

Na karcie **Giveaway** ustaw, kto bierze udział: osoby, które wpisały słowo kluczowe, wysłały prezent (dowolnej wielkości lub od pewnej liczby diamentów) albo zaczęły obserwować podczas live’a. Wybierz jeden udział na osobę lub jeden na działanie, ilu zwycięzców i czy wcześniejsi zwycięzcy są pomijani. Karta pokazuje, ile osób bierze udział. **Draw** losuje za pomocą bezpiecznego źródła losowości komputera.

Każde losowanie i każde ponowne losowanie jest zapisywane w **draw log** na tym komputerze z jego regułą i liczbą uczestników; ponowne losowanie jest oznaczone jako takie. **Copy proof** daje czas, regułę, ilu wzięło udział i zwycięzcę, do wklejenia tam, gdzie widzą to Twoi widzowie.

Czego to nie robi: nie ogłasza zwycięzcy ani się z nim nie kontaktuje i liczy tylko to, co aplikacja widziała na czacie podczas połączenia.

### Poll

Na karcie **Poll** napisz od dwóch do ośmiu opcji, ustaw, jak długo trwa, naciśnij **Start poll** i przeczytaj na głos pokazany wiersz. Widzowie głosują, wpisując numer lub słowo opcji. Liczony jest jeden głos na osobę, pierwszy lub ostatni, jak wybierzesz. Wiersz, który wymienia dwie opcje, jest ignorowany.

Czego to nie robi: aplikacja nie może opublikować ankiety na czacie i liczy tylko komentarze, które przychodzą, gdy współpilot jest otwarty z działającą ankietą.

### Ankieta i zwycięzca w Twojej transmisji

Przy włączonych nakładkach (Settings → Live helpers → **Overlays for OBS**) `/poll` i `/winner` to strony źródła przeglądarki dla trwającej ankiety i imienia zwycięzcy, obok paska celu, rankingu i ostatnich prezentów. Pokazują się dopiero po naciśnięciu **Show on overlay**. Nakładki są serwowane tylko na tym komputerze.

## Search
![Search](images/dark_search.png)

Znajdź dowolny komentarz, prezent, obserwację, gościa lub bitwę w dowolnym zapisanym live’ie.

1. Wpisz słowa: każde słowo musi wystąpić w wiadomości, nazwie prezentu lub nazwie osoby.
2. Zawęź według rodzaju, konta, okresu, osoby (**From**) i wielkości prezentu.
3. Wiersz podsumowania liczy wyniki, osoby, live’y i diamenty.
4. Otwórz wynik (strzałka albo dwukrotne kliknięcie), by odtworzyć dokładnie ten moment. Trzy kropki dają menu osoby lub **Only this person**.
5. **Export CSV** zapisuje wyniki.

## Przechwytywanie i udostępnianie

**Capture** na dole paska bocznego otwiera menu Capture. Jego skróty działają w każdym oknie aplikacji.

| Zrób to | Jak | Wynik |
|---|---|---|
| Zrzut ekranu | **Ctrl+Shift+S** | PNG okna na wierzchu, skopiowany do schowka |
| Nagrywanie | **Ctrl+Shift+R**, by zacząć i zatrzymać | MP4 z dźwiękiem komputera |
| Zapisz ostatnie 30 sekund | **Ctrl+Shift+L** | Klip wycięty z trwającego nagrania live’a |
| Tryb prezentacji | **Ctrl+Shift+P**, **Esc**, by wyjść | Bez paska bocznego, większy tekst, okno 9:16 |
| Jeden panel | Kliknij tablicę prawym przyciskiem → **Save as image** lub **Record this** | Tylko ta tablica |

Przechwycenia są zapisywane w `Screenshots/<account>` w folderze danych; klipy w `Clips/<account>`.

![Tryb prezentacji](images/dark_presentation.png)

**Karty do udostępnienia.** Analytics → Host → Broadcasts → **Export** → **Share card** robi obraz z liczb live’a: najlepsi darczyńcy z ich zdjęciami profilowymi, wynik bitwy, kamień milowy lub podsumowanie live’a. **Animated card** robi krótkie wideo wyścigu rankingu, odliczania diamentów lub wyniku bitwy. **End-of-live pack** wkłada kartę podsumowania, kartę najlepszych darczyńców, napisy i highlight reel do jednego folderu. Każda karta otwiera się w podglądzie i jest kopiowana do schowka z przygotowanym opisem.

<table>
<tr>
<td width="34%"><img src="images/card_gifters.png" alt="Top gifters card"></td>
<td width="34%"><img src="images/card_safe_zones.png" alt="The same card with the TikTok safe-zone guide"></td>
<td><img src="images/card_recap_square.png" alt="Live recap card, square"><br><img src="images/card_battle_wide.png" alt="Battle result card, wide"></td>
</tr>
</table>

**Brand kit.** Settings → Capture: dwa kolory marki, Twoja informacja o autorze i hashtagi, dla całej aplikacji lub dla konta. Rozmiary to 9:16, 1:1 i 16:9.

**Safe-zone guide.** Pokazuje, gdzie są przyciski i opis TikToka. Jest rysowany tylko na podglądach i w trybie prezentacji, nigdy w zapisanym pliku.

## Settings
![Settings](images/dark_settings_notifications.png)

Każdy zegar i przełącznik, zapisywany w trakcie zmiany. Każdy ma jednowierszowe wyjaśnienie, a pole wyszukiwania na górze znajduje ustawienie po nazwie. Sekcje to Essentials, General, Monitoring, Live, Guests & audience, Followers & following, Insights & clips, Goals & reports, Live helpers, Live co-pilot, Weekly digest, Posts, Notifications, Phone app, Capture, TikTok account, Network, Storage i Updates. Zobacz [opis ustawień](settings.md).

### Essentials i Advanced

Pierwszy wpis, **Essentials**, pokazuje na jednej stronie dwa tuziny ustawień, których potrzebuje większość ludzi. W każdej innej sekcji są one pierwsze, a reszta leży pod **Advanced: N more settings**, co otwiera się kliknięciem i zostaje tak, jak zostawiłeś. **Show all advanced** obok pola wyszukiwania otwiera je wszędzie. Wyszukiwanie zawsze sprawdza każde ustawienie, mówi, ile znalazło, i otwiera wszystko, co pasuje.

![Settings: strona Essentials](images/dark_settings_essentials.png)

### Show these areas

W Essentials i w General. Ukrywa części aplikacji, których nie używasz: Browse, Analytics, Search, Activity, Recordings i współpilota. Ukryta strona znika z menu, a jej Ctrl+numer nic nie robi. Nic nie jest usuwane; włącz to z powrotem w dowolnej chwili. Settings i About są zawsze widoczne.

### Konfiguracja przy pierwszym uruchomieniu

Przy pierwszym uruchomieniu aplikacji bez kont cztery krótkie kroki proponują dodanie konta, wybór tego, co jest nagrywane, ustawienie alertów i godzin ciszy oraz włączenie aplikacji na telefon. Pierwszy krok ma na górze listę Language. Każdy krok można pominąć, a każdy wybór to zwykłe ustawienie. **Run setup again** na dole Essentials otwiera to w dowolnej chwili.

### Language

Aplikacja jest w 26 językach: angielski, gudźarati i nepalski, potem arabski, bengalski, chiński (uproszczony), chiński (tradycyjny), holenderski, filipino, francuski, niemiecki, hindi, indonezyjski, włoski, japoński, koreański, malajski, polski, portugalski, rosyjski, hiszpański, tajski, turecki, ukraiński, urdu i wietnamski. Dopóki nie wybierzesz, używa języka Twojego komputera, jeśli go ma, a w przeciwnym razie angielskiego.

![Settings, General: lista Language z przyciskiem English obok](images/dark_settings_language.png)

![Dashboard po gudźarati](images/dark_dashboard_gujarati.png)

![Dashboard po arabsku, ułożony od prawej do lewej](images/dark_dashboard_arabic.png)

Na tych dwóch obrazkach wiersze aktywności są nadal po angielsku: zapisano je przed zmianą języka, a zapisane wiersze zachowują język, w którym je napisano.

Są trzy miejsca wyboru:

1. **Settings → General → Language**, pierwsze ustawienie na tej stronie. Jest też w Essentials.
2. Pierwszy ekran konfiguracji przy pierwszym uruchomieniu.
3. Menu ikony w zasobniku → **Language**. W innym języku wpis pokazuje własne słowo i „Language” razem, a angielski jest pierwszy na liście z globusem.

Każdy język jest wymieniony własnym pismem z angielską nazwą. Aplikacja zmienia się od razu, bez restartu: menu, każda strona, zasobnik i alerty. Okno, które jest już otwarte samo (replay, współpilot, podgląd live’a), zachowuje swój tekst, dopóki nie otworzysz go ponownie.

**Przycisk English.** Obok listy jest przycisk z napisem **English**. Jest napisany po angielsku, niezależnie od języka aplikacji, więc osoba, która nie czyta ekranu, i tak go znajdzie. Jedno kliknięcie przełącza aplikację z powrotem na angielski.

Co podąża za językiem:

- **Od prawej do lewej.** W arabskim i urdu całe okno jest ułożone od prawej do lewej. Wykresy, oś czasu replay i wideo zachowują swój kierunek, bo czas biegnie tak samo w obu.
- **Daty, liczby i liczba mnoga.** Nazwy miesięcy i dni, kolejność daty, grupowanie cyfr i formy takie jak „1 gift” i „5 gifts”. Cyfry to zawsze od 0 do 9.
- **Aplikacja na telefon.** Podąża za komputerem. Na telefonie **More → Language** wybiera inny, tylko dla tego telefonu.
- **Co wysyłasz.** Raport, karta do udostępnienia, wyeksportowana lista i alert na Discord lub Telegram są pisane w języku, w którym aplikacja jest w tym momencie. Nazwy plików i daty wewnątrz pliku CSV zachowują jedną postać w każdym języku, więc sortują się i otwierają wszędzie.
- **Listy, które wpisujesz.** W Add accounts, w słowach kluczowych czatu i w ustawieniach list współpilota i Analytics przecinek z japońskiej, chińskiej, arabskiej lub urdu klawiatury rozdziela elementy jak zwykły przecinek.

Czego to nie robi:

- **Tłumaczenia powstały maszynowo.** Żaden rodzimy użytkownik języka nie przeczytał ich jeszcze do końca, więc część sformułowań będzie sztywna lub błędna. Aby poprawić jedno, zobacz [Aplikacja w innych językach](translating.md#8-translating-a-language) lub [otwórz zgłoszenie](https://github.com/tthostkit/tthostkit/issues).
- **Strona internetowa i ta pomoc są tylko po angielsku**, tak samo instalator i linie instalacyjne.
- **Czat, nazwy, nazwy prezentów i tytuły live’ów są pokazywane tak, jak wysyła je TikTok.** Aplikacja nie tłumaczy tego, co napisali ludzie, a Twoje własne notatki zostają takie, jak je wpisałeś.
- **Kilka własnych przycisków systemu** (Yes, No, Cancel) zostaje po angielsku.
- **Wpisywane słowa kluczowe zostają po angielsku.** Gdy ustawienie każe wpisać słowo kluczowe z pokazanej listy, wpisz pokazane angielskie słowo.
- **Stare wpisy zachowują swój język.** Alert w Activity, dziennik losowania giveaway i lista kontrolna planu zostają w języku, w którym je zrobiono.

### Przenoszenie na inny komputer

**Settings → Storage → Move to another PC.** Kopiuje Twoje dane jeden raz; nie utrzymuje potem dwóch komputerów w zgodzie.

1. Na starym komputerze naciśnij **Make a file to take to another PC**. Baza danych, Twoje ustawienia i zdjęcia obserwowanych kont zawsze się w nim znajdują. Zaznacz, co jeszcze chcesz: czat i prezenty live’ów (potrzebne do Replay, Search i Analytics zakończonych live’ów), zapisane posty, nagrania. Każde pokazuje swój rozmiar przed startem, a wolne miejsce na wybranym dysku jest sprawdzane.
2. Skopiuj plik na nowy komputer i naciśnij tam **Import a file from another PC**. Widzisz, co jest w pliku, obok tego, co jest na tym komputerze, zanim cokolwiek się zmieni.
3. Uruchom TT HostKit ponownie, gdy o to poprosi. Zaimportowane listy zajmują swoje miejsce przy tym restarcie.

Import **zastępuje** konta, live’y, posty, aktywność i osoby na tym komputerze tymi z pliku. Dwóch zestawów nie da się połączyć. Kopia poprzedniej bazy danych jest zachowana w folderze Backups folderu danych. Nagrania, pliki czatu i posty, które już są na tym komputerze, nigdy nie są usuwane ani nadpisywane.

Czego nie ma w pliku: ustawień aplikacji na telefon, Twojego klucza parowania i listy osób, które mogą się łączyć (włącz aplikację na telefon i sparuj ponownie; import zachowuje parowania i listę komputera, na którym działa), folderów, proxy i ścieżki ffmpeg starego komputera oraz, jeśli nie zaznaczysz **Include my alert keys**, Twojego tematu i tokenu ntfy, linku webhooka Discord oraz tokenu bota i ID czatu Telegram.

Zachowaj plik w prywatności. To zwykły plik zip bez hasła. Zawiera czat, imiona i prezenty innych osób z Twoich live’ów oraz Twoje notatki o widzach. Usuń go po zakończeniu przenoszenia.

## Aplikacja na telefon

**Settings → Phone app** włącza TT HostKit o rozmiarze telefonu, który Twój własny komputer serwuje telefonom w Twojej sieci domowej. Zeskanuj kod na tej stronie aparatem telefonu, by go sparować. Telefon pokazuje te same sekcje główne co Dashboard, kto jest na żywo, każdy zapisany live z nagraniem i czatem, darczyńców i analitykę, a (jeśli **Let the phone make changes** jest włączone) może wstrzymać, sprawdzić teraz, nagrywać, oznaczyć moment i dodać konto. Nigdy niczego nie usunie. Aplikacja na telefon jest w języku komputera; **More → Language** na telefonie wybiera inny, tylko dla tego telefonu. **New key** zmienia tylko Twój własny kod: telefony sparowane z nim skanują nowy, a osoby, które dodałeś, zachowują swoje własne linki.

Jeśli inni pomagają Ci przy live’ach, daj każdemu własny link w **People who can connect**, z pełnym dostępem lub tylko do podglądu. Parowanie, dostęp, notatki, bezpieczeństwo i poprawki są w [TT HostKit na telefonie](phone.md).

## Praca z zespołem

Cztery rzeczy pozwalają innym śledzić Twoje live’y bez siedzenia przy Twoim komputerze. Każda jest wyłączona, dopóki jej nie włączysz.

| Co | Gdzie | Kto co widzi |
|---|---|---|
| Link do aplikacji na telefon dla każdego pomocnika | Settings → Phone app → **People who can connect** | Każdy sparowany widzi to, co aplikacja zapisała: live’y, czat, prezenty, wspierających, nagrania, analitykę. **View only** ogranicza to, co osoba może zmieniać, a nie to, co może widzieć. Tylko sieć domowa. |
| Wspólne notatki | Overview konta (notatka przekazania); strona wspierającego (notatka o widzu) | Notatki przekazania: każdy sparowany. Notatki o widzach: nikt na telefonie, dopóki nie włączysz **Show notes about viewers in the phone app**. |
| Alerty na Discord lub Telegram | Settings → Notifications → **Alerts for a team** | Każdy na tym kanale lub czacie czyta tekst wybranych alertów. |
| Raport z live’a | **Report** w zakończonym live’ie | Ktokolwiek dostanie od Ciebie plik lub tekst. |

Pełny opis, kto co może zobaczyć, i dobre praktyki dla zespołu są w [Prywatność, gdy używa tego zespół](phone.md#part-3-privacy-when-a-team-uses-it).

### Alerty na Discord lub Telegram zespołu

**Settings → Notifications → Alerts for a team** wysyła wybrane alerty na kanał Discord lub czat Telegram, żeby zespół wsparcia widział je bez siedzenia przy tym komputerze. Potrzebujesz własnego webhooka Discord lub własnego bota Telegram; aplikacja nie ma żadnego z nich.

- **Discord:** w ustawieniach kanału otwórz Integrations → Webhooks → New Webhook → Copy Webhook URL i wklej link.
- **Telegram:** utwórz bota przez @BotFather, dodaj bota do swojej grupy i wklej token bota oraz ID czatu grupy.

Włącz kanał i naciśnij **Send a test message**. Które alerty tam trafiają, wybiera się osobno dla każdego alertu w tabeli **Events** (w Advanced na tej samej stronie), w kolumnach Discord i Telegram. Na początku zaznaczone są: wejście na żywo, koniec live’a, post wystrzeliwuje, nagranie zakończone, powtarzające się błędy i digest po live’ie. Do not disturb, godziny ciszy i przełącznik „Alerts on” konta dotyczą też ich.

Co jest wysyłane i do kogo: tekst każdego zaznaczonego alertu (konto, co się stało i, w niektórych alertach, imię widza lub słowa z czatu) oraz link, jeśli alert go ma. Bez obrazów i bez plików. Trafia to do Discord lub Telegram i każdy na tym kanale lub czacie może to przeczytać. Nic nie jest wysyłane, dopóki nie włączysz kanału.

Link webhooka i token bota działają jak hasła. Są przechowywane w pliku ustawień na tym komputerze, wpisywane ukrytym tekstem i nigdy nie trafiają do logu. Jeśli któryś wycieknie, usuń webhook w Discord lub unieważnij token przez @BotFather i wklej nowy.

## About i Logs
**About** ma wersję, **Check for updates**, **Update download tools**, **Open data folder**, **Manage data**, **Settings**, **Website**, **Test with TikTok**, wersje narzędzi i każde położenie plików.

**Logs** jest dostępne z About: **Open logs** pokazuje, co robi aplikacja, z filtrem poziomu, a **Open log folder** otwiera pliki. **Ctrl+Shift+G** otwiera Logs z dowolnego miejsca.

Aktualizacje są sprawdzane przed instalacją: lista sum kontrolnych wydania musi być podpisana kluczem projektu, a pobrany plik musi zgadzać się z listą. Zobacz [Updating](updating.md).

W kopii z Microsoft Store About mówi **Updates come from the Microsoft Store** zamiast przycisków aktualizacji: Store aktualizuje aplikację i narzędzia do pobierania. Zobacz [FAQ](faq.md#i-installed-it-from-the-microsoft-store-how-is-it-updated).

## Zarządzanie danymi
![Manage data](images/dark_manage_data.png)

About → **Manage data**. Pokazuje, co jest przechowywane dla dwunastu rodzajów danych: nagrania, zapisane posty, czat i prezenty live’ów, klipy, eksporty, wpisy aktywności, historia obserwujących, próbki postów, obserwujący, których już nie ma na liście, zapamiętani widzowie, pliki tymczasowe i logi.

1. Zaznacz rodzaj i powiedz, jak stare mogą się stać. Dla nagrań dostępny jest limit rozmiaru.
2. **Would be removed** pokazuje dokładnie, co wybierają reguły, dla wszystkich kont lub jednego.
3. **Clean up now** je uruchamia. Pliki trafiają do Kosza; pliki tymczasowe, logi i wpisy bazy danych są usuwane na zawsze.
4. **Automatic clean-up** uruchamia Twoje zapisane reguły kilka razy dziennie. Jest wyłączone, dopóki go nie włączysz.

Pliki, które są właśnie zapisywane, nigdy nie są ruszane.

**Keep for ever.** Oznacz nagranie **Keep for ever** na stronie Recordings. Żadne czyszczenie go nie usuwa, tak samo czatu i prezentów jego live’a ani obrazu z niego zrobionego; podgląd mówi, ile zachowano. Zachowane nagrania nie liczą się też do limitu rozmiaru, więc zachowanie jednego nigdy nie wypycha innego. Jeśli listy zachowanych nagrań nie da się odczytać albo folderu nie da się odczytać do końca, czyszczenie niczego z niego tym razem nie usuwa.

**Wymazanie jednej osoby.** Gdy widz prosi o usunięcie tego, co aplikacja o nim zapisała, kliknij go prawym przyciskiem → **Erase this person's data…**. Okno liczy, co jest przechowywane, a potem usuwa to na zawsze z bazy danych, jej codziennych kopii, kopii pozostawionych w Backups przez import z innego komputera oraz z logów czatu, a wiersze wszystkich innych zostawia, jak były. Czego nie da się wymazać i jak działa lista „do not store”, jest w [FAQ](faq.md#a-viewer-asked-me-to-remove-their-data-how-do-i-do-that).

## Ikona w zasobniku
Ikona zmienia się ze stanem:

| Stan | Znaczek |
|---|---|
| Ktoś jest na żywo | czerwona kropka |
| Nagrywanie | czerwona kropka z białym środkiem |
| Wstrzymane | bursztynowy |
| Offline (TikTok nieosiągalny) | szary |
| Do not disturb | fioletowy |

Kliknij ją prawym przyciskiem, by zobaczyć **Open TT HostKit**, **Live now**, **Recent posts**, **Check all now**, **Pause monitoring**, **Do not disturb**, **Open downloads**, **Settings**, **Language** i **Quit**. Kliknięcie ikony pokazuje lub ukrywa okno.

**Language** otwiera listę języków, z zaznaczonym używanym i angielskim na początku. To najszybszy sposób powrotu, jeśli aplikacja jest w języku, którego nie umiesz czytać: zobacz [Language](#language).

Domyślnie zamknięcie okna zamyka aplikację. Aby działała dalej w zasobniku, włącz Settings → General → **Close button hides to tray**.

## Skróty klawiszowe
| Klawisze | Działanie |
|---|---|
| `Ctrl+K` | Przejdź do dowolnego konta, widza, obserwującego, strony lub działania |
| `Ctrl+1` … `Ctrl+9` | Menu od góry: Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings |
| `Ctrl+0` | About |
| `Ctrl+Shift+G` | Logs |
| `F5` | Sprawdź teraz wszystkie konta |
| `Ctrl+M` | Oznacz ten moment w live’ie |
| `Enter` | Otwórz zaznaczony wiersz |
| `Del` | Na stronie Recordings: usuń zaznaczone nagranie |
| `Space`, `Left`, `Right` | W Replay: odtwarzaj lub wstrzymaj, 10 sekund wstecz lub do przodu |
| `Ctrl+Shift+S`, `R`, `L`, `P` | Zrzut ekranu, nagrywanie, zapis ostatnich 30 sekund, tryb prezentacji |
| `Ctrl+W` | Ukryj okno |
| `Esc` | Zamknij okno Replay lub profilu |

Numer ukrytej strony nic nie robi; pozostałe numery zostają bez zmian.

## Logowanie do TikToka (opcjonalne)

Wszystko działa bez logowania. Jeśli chcesz, by Browse pokazywał to, co widzi Twoje własne konto, przejdź do **Settings → TikTok account** i naciśnij **Sign in to TikTok**. Logujesz się na własnej stronie TikToka; TT HostKit nigdy nie widzi Twojego hasła. **Sign out** zapomina sesję. **Use my sign-in for checks** sprawia, że pobieranie i sprawdzanie używają Twojej sesji; domyślnie jest wyłączone.

## Co liczby obejmują, a czego nie

1. **Tylko to, co aplikacja widziała.** Wszystko pochodzi z live’ów, do których aplikacja była podłączona. Wszystko sprzed jej dołączenia lub z czasu rozłączenia jest pominięte.
2. **Zarobki to szacunki:** diamenty pomnożone przez ustawioną wartość. Wypłata TikToka jest inna. Income by month i kwota do wypłaty to ten sam szacunek, zsumowany.
3. **Cichych widzów** nie wymieni żadne narzędzie. Aplikacja widzi osoby, które zgłasza TikTok: te, które piszą na czacie, dają prezenty, polubiają, obserwują, udostępniają, dołączają lub są w rankingu.
4. **Listy obserwujących są niepełne dla dużych kont.** TikTok wydaje tylko część dużej listy, więc nikt nie jest oznaczany jako „no longer listed”, chyba że wróciła niemal cała lista.
5. **Starsze live’y zawierają mniej.** Wyniki bitew są zapisywane od 1.4.0; punkty wielu gości, ranking TikToka, udostępnienia, polubienia na osobę i osoby, które tylko oglądały, od 1.5.0.
6. **Sprawdzanie działa na zegarze,** więc alert może przyjść minutę lub dwie po zdarzeniu.
7. **Liczby zaimportowane z TikTok Studio** są liczbami TikToka, a nie aplikacji. Są oznaczone jako zaimportowane i nie są sprawdzane.

## Dane innych osób

Aplikacja zapisuje to, co inni robili w publicznych live’ach: ich imiona, komentarze i prezenty oraz nagrania, na których się pojawiają. Zostaje to na Twoim komputerze, chyba że wyślesz to gdzieś. Warto wiedzieć kilka rzeczy:

1. **Nagrania innych osób to Twoja odpowiedzialność.** To, czy możesz nagrywać, przechowywać lub publikować cudzy live, zależy od prawa tam, gdzie jesteś, i od praw tej osoby. Zapytaj, zanim opublikujesz cudzy live, i usuń nagranie, gdy ktoś o to poprosi.
2. **Widz może poprosić o usunięcie.** **Erase this person's data…** usuwa to, co aplikacja o nim zapisała. Nie może go usunąć z nagrania, klipu, zrzutu ekranu ani pliku, który już wyeksportowałeś; usuń te pliki, jeśli go pokazują.
3. **To, co udostępniasz, niesie ich imiona.** Raport z live’a, lista podziękowań, alert na Discord lub Telegram i plik do przeniesienia na inny komputer zawierają imiona widzów, a niektóre ich słowa. Wysyłaj je tylko osobom, które powinny to zobaczyć.
4. **Pomocnicy widzą to, co Ty.** Każdy, kogo sparujesz z aplikacją na telefon, może czytać zapisany czat, prezenty i wspierających. Zobacz [Prywatność, gdy używa tego zespół](phone.md#part-3-privacy-when-a-team-uses-it).
