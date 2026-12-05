# TT HostKit na telefonie

Są dwie osobne rzeczy i możesz używać jednej albo obu. [Część 3](#part-3-privacy-when-a-team-uses-it) dotyczy sytuacji, gdy przy Twoich live'ach pomagają inni: kto co widzi i dobre praktyki dla zespołu.

| | Alerty na telefon | Aplikacja na telefon |
|---|---|---|
| Co to jest | Wiadomość na telefonie w chwili, gdy coś się dzieje | Dodatek do aplikacji na komputerze: sam TT HostKit w rozmiarze telefonu, w dowolnej przeglądarce |
| Do czego | "Nova is LIVE", nowe posty, zakończone nagranie | Przeglądanie, odtwarzanie live'a z czatem, darczyńcy, analityka, rozpoczęcie nagrywania |
| Działa gdzie | Wszędzie tam, gdzie telefon ma internet | W domu, w tym samym Wi-Fi co komputer |
| Potrzebne na telefonie | Darmowa aplikacja **ntfy** | Nic do instalowania: wystarczy przeglądarka. Działa też tablet lub inny komputer |
| Potrzebne na komputerze | Uruchomiony TT HostKit | Uruchomiony TT HostKit |
| Konfiguracja w | Settings → **Notifications** | Settings → **Phone app** |

W obu przypadkach całą pracę wykonuje komputer. Jeśli komputer jest wyłączony lub uśpiony albo TT HostKit jest zamknięty, nic nie jest sprawdzane i żadne z rozwiązań nie ma nic do pokazania.

---

## Część 1. Alerty na telefon

Alerty są wysyłane przez **ntfy**, darmową usługę powiadomień. Komputer publikuje każdy alert na prywatnym kanale, a aplikacja ntfy na telefonie go pokazuje.

### Konfiguracja

1. Na telefonie zainstaluj **ntfy** ze Sklepu Play (Android) lub App Store (iPhone).
2. Na komputerze otwórz TT HostKit → **Settings** → **Notifications**. Na górze pokazuje się kod.
3. W aplikacji ntfy dotknij **+** i zeskanuj kod. Jeśli aparat telefonu otworzy stronę internetową, dotknij na niej **Subscribe**.
4. Wróć na komputer i włącz **ntfy push to phone**.
5. Naciśnij **Send test to phone**. Telefon powinien zawibrować w ciągu kilku sekund.

### Zobacz to bez telefonu

Settings → Notifications → **See it on a phone** pokazuje ekran blokady telefonu z przykładami alertów, jakie wysłałyby Twoje przełączniki, słowami samej aplikacji. Nic nie jest wysyłane. Dokładny wygląd zależy od telefonu; **Send test to phone** sprawdza prawdziwy.

### Wybierz, co trafia na telefon

- **Które zdarzenia.** Settings → Notifications ma wiersz dla każdego rodzaju zdarzenia, z jednym przełącznikiem dla komputera i jednym dla telefonu.
- **Które konta.** Otwórz konto → jego własne ustawienia → **Alerts on**, aby wyciszyć jedno konto, nie ruszając reszty.
- **Kiedy.** **Quiet hours** wstrzymują alerty na noc; **Do not disturb** wstrzymuje wszystko, dopóki go nie wyłączysz.
- **Jak głośno.** Każde zdarzenie ma priorytet od 1 do 5. Aplikacja ntfy może traktować wysokie priorytety inaczej, na przykład przepuszczając je przez własny tryb nie przeszkadzać na telefonie.

### Zachowaj prywatność

Nazwa kanału jest długa i losowa, a działa jak hasło: **każdy, kto ją zna, może czytać Twoje alerty**. Nie publikuj zrzutu ekranu z kodem. Jeśli mógł wyciec, naciśnij **New topic** w Settings → Notifications i zeskanuj nowy kod.

Alerty przechodzą przez usługę ntfy.sh w internecie. Zawierają to, co widzisz w alercie: nazwę konta i to, co się stało. Jeśli wolisz nie korzystać z publicznej usługi, ntfy można uruchomić na własnym serwerze; wpisz jego adres w **ntfy server**.

### Alerty na telefon: gdy coś jest nie tak

| Co widzisz | Dlaczego | Co zrobić |
|---|---|---|
| Test nigdy nie przychodzi | Telefon nie subskrybuje tego kanału | Zeskanuj kod ponownie w aplikacji ntfy i sprawdź, czy kanał na liście w aplikacji zgadza się z linkiem pokazanym na komputerze. |
| Test przychodzi, prawdziwe alerty nie | Przełącznik telefonu dla tego zdarzenia jest wyłączony albo alerty konta są wyłączone | Settings → Notifications: włącz kolumnę telefonu dla zdarzeń, które chcesz. Sprawdź **Alerts on** samego konta. |
| Nic nie przychodzi o pewnych porach | Quiet hours lub Do not disturb w TT HostKit | Settings → Notifications → **Quiet**. **Quiet** na dole paska bocznego pokazuje, czy Do not disturb jest włączone. |
| Alerty przychodzą z opóźnieniem na Androidzie | Telefon oszczędza baterię, usypiając ntfy | Android Settings → Apps → ntfy → Battery → **Unrestricted**. W ntfy ustawienia kanału mogą też używać "instant delivery". |
| Alerty przychodzą bez dźwięku | Ustawienia powiadomień telefonu dla ntfy | Phone Settings → Notifications → ntfy: zezwól na dźwięk. W ntfy sprawdź, czy kanał nie jest wyciszony. |
| W ogóle nic, a komputer pokazuje w Logs "ntfy failed" | Komputer nie może połączyć się z serwerem ntfy | Sprawdź internet na komputerze. Jeśli używasz VPN lub proxy, sprawdź, czy przepuszcza ntfy.sh. |
| Alerty przestały przychodzić po "New topic" | Telefon nadal słucha starego kanału | Zeskanuj nowy kod. Usuń stary kanał w aplikacji ntfy. |

---

## Część 2. Aplikacja na telefon

Włącz ją, a telefon będzie mógł otworzyć TT HostKit w przeglądarce: bez sklepu z aplikacjami, bez instalowania i bez wysyłania czegokolwiek do internetu. Telefon rozmawia tylko z Twoim komputerem.

To **dodatek** do aplikacji na komputerze, a nie osobna aplikacja z własnymi danymi. Obserwowanie, nagrywanie i zapisywanie nadal robi komputer; dodatek jest oknem na niego. Ponieważ to strona internetowa serwowana przez Twój komputer, **otworzy ją każda nowoczesna przeglądarka w Twojej sieci domowej**: telefon, tablet, laptop lub inny komputer.

### Co możesz w niej zrobić

<table>
<tr>
<td><img src="images/phone_home.png" alt="Ekran główny aplikacji na telefon: kto jest teraz na żywo, szybkie przyciski i ostatnia aktywność"></td>
<td><img src="images/phone_replay.png" alt="Zapisany live na telefonie: nagranie z czatem równo z wideo"></td>
<td><img src="images/phone_insights.png" alt="Analityka na telefonie: jak przebiegało dawanie prezentów w wybranym okresie"></td>
<td><img src="images/phone_supporters.png" alt="Najlepsi darczyńcy na telefonie"></td>
</tr>
</table>

| Tab | Co tam jest |
|---|---|
| **Home** | Kto jest teraz na żywo, z biegnącym zegarem. Przyciski Check all, Pause i Quiet. Dalej te same sekcje co w Dashboard na komputerze, w kolejności wybranej tam przez **Customise**: nagrane i pominięte, ostatni live na tle normy, ten tydzień, darczyńcy do podziękowania, wolne miejsce, trend obserwujących, ostatnia aktywność. |
| **Accounts** | Każde obserwowane konto. Otwórz jedno, aby zobaczyć trend obserwujących, live'y, najnowsze posty i jego trzy przełączniki: obserwuj, alerty, nagrywaj każdy live. Konto dodasz przyciskiem **+**. |
| **Replays** | Każdy zapisany live. Otwórz jeden, aby **odtworzyć nagranie z czatem, prezentami i bitwami przewijającymi się równo z wideo**. Dotknij dowolnej linii czatu, najlepszego momentu lub gościa, aby przeskoczyć tam w wideo. |
| **Insights** | Analityka z komputera: przegląd, cele, prezenty, darczyńcy, kogo odzyskać, czas prezentów, bitwy, co działa, najlepsza długość, jak poszedł każdy post, wzrost postów, najlepsza pora na post, lista podziękowań, dochód według miesięcy, liczby zaimportowane z TikTok Studio i więcej, za dowolny okres. |
| **More** | Cała aktywność z wyszukiwaniem, wyszukiwanie wśród kont i osób, zajęte miejsce, tryb ciemny lub jasny, język i "Forget this phone". |

**Język.** Aplikacja na telefon używa języka aplikacji na komputerze i zmienia się razem z nim: wybierz go na komputerze w Settings → General → **Language**. Aby jeden telefon miał inny język, otwórz na nim **More → Language** i wybierz język; **Same as the PC** wraca do poprzedniego. Zmienia się tylko ten telefon, a wybór jest na nim zapamiętany. Liczby i raporty obliczone na komputerze zostają w języku komputera. English jest pierwszy na liście i zawsze zapisany jako "English". Arabski i urdu są układane od prawej do lewej. Tłumaczenia powstały maszynowo i nie przeczytali ich jeszcze rodzimi użytkownicy języka; czat, nazwy i nazwy prezentów są pokazywane tak, jak wysyła je TikTok.

Gdy konto jest na żywo, dotknięcie go w Home otwiera jego **live room**: widzowie, diamenty, polubienia i prezenty na bieżąco, dotychczasowi najlepsi darczyńcy, czat w miarę napływania oraz przyciski **Record** i **Mark moment**.

### Czego potrzebujesz

- TT HostKit 2.1 lub nowszy, otwarty na komputerze. Link dla każdego pomocnika, dostęp tylko do podglądu i wspólne notatki wymagają 2.2.
- Telefon i komputer w **tym samym Wi-Fi lub sieci domowej**.
- Dowolna nowoczesna przeglądarka: Chrome na Androidzie, Safari na iPhonie lub iPadzie albo Edge, Chrome lub Safari na innym komputerze.

### Sparuj telefon

1. Na komputerze: **Settings** → **Phone app** → włącz **Phone app**.
2. Jeśli Windows pokaże niebieskie okno **Windows Defender Firewall**, zaznacz **Private networks** i naciśnij **Allow access**. Dzięki temu telefon dotrze do komputera; "Public networks" zostaw niezaznaczone.
3. U góry tej strony pojawia się kod. Skieruj na niego **aparat** telefonu i dotknij linku, który się pojawi.
4. TT HostKit otworzy się w przeglądarce telefonu. Ten telefon jest teraz sparowany i taki pozostaje.

Każdy telefon paruje się raz. Aby sparować kolejny telefon lub tablet, zeskanuj na nim ten sam kod.

### Otwórz na tablecie lub innym komputerze

Tablet paruje się jak telefon: zeskanuj kod aparatem. Komputer nie ma aparatu, na który można wskazać, więc użyj linku.

1. Na komputerze z TT HostKit: Settings → Phone app → **Copy link**.
2. Wyślij link do siebie, na przykład w e-mailu lub notatce, którą możesz czytać tylko Ty.
3. Na drugim komputerze otwórz link w przeglądarce. Jest teraz sparowany, tak samo jak telefon.

Drugi komputer musi być w tej samej sieci. Link zawiera klucz parowania, więc wysyłaj go tylko na własne urządzenia. Na szerokim ekranie dodatek pozostaje schludną kolumną na środku okna.

### Najpierw wypróbuj na komputerze

Settings → Phone app → **Try it on this PC** otwiera aplikację na telefon w oknie o rozmiarze telefonu na komputerze, z Twoimi własnymi danymi. Telefon nie jest potrzebny, więc to szybki sposób, by zobaczyć, co robi, i odróżnić usterkę aplikacji od usterki sieci: jeśli działa tutaj, a nie na telefonie, przyczyną jest Wi-Fi, zapora lub VPN (zobacz tabelę poniżej).

Okno używa Edge lub Chrome, jeśli któraś jest zainstalowana, a w przeciwnym razie Twojej zwykłej przeglądarki.

### Dodaj na ekran główny

Wtedy otwiera się na pełnym ekranie z ikony, jak każda inna aplikacja.

- **Android (Chrome):** dotknij **⋮** w prawym górnym rogu → **Add to Home screen**.
- **iPhone (Safari):** dotknij przycisku **Share** → **Add to Home Screen**.

### Tylko podgląd albo podgląd i sterowanie

Settings → Phone app → **Let the phone make changes** (w **Advanced** na tej stronie).

- **On:** telefon może wstrzymywać i wznawiać sprawdzanie, sprawdzać teraz, wyciszać alerty, rozpoczynać i kończyć nagrywanie, oznaczać moment, dodawać konto i przełączać trzy przełączniki konta.
- **Off:** telefon może tylko patrzeć.

Tak czy inaczej, telefon **nie może niczego usunąć**, nie może zmieniać pozostałych ustawień aplikacji i nie widzi Twoich plików: dostaje tylko obrazy i wideo, które zapisał sam TT HostKit.

### Wyślij jedno nagranie na telefon

Na stronie **Recordings** na komputerze naciśnij trzy kropki przy nagraniu → **Send to phone…** i zeskanuj kod sparowanym telefonem w tym samym Wi-Fi. Nagranie odtwarza się tam, a przeglądarka telefonu może je zapisać. Kod nie zawiera klucza: telefon niesparowany zostanie najpierw poproszony o parowanie. Tak można wysyłać tylko nagrania i klipy.

### Udostępnij pomocnikom: osobny link dla każdej osoby

Kod na górze Settings → Phone app jest **Twój**. Jeśli przy live'ach pomagają inni, nie dawaj im swojego kodu: daj każdemu osobny link z jego imieniem. Wtedy zobaczysz, kto jest połączony, możesz niektórym pozwolić tylko patrzeć i możesz zatrzymać jedną osobę, nie przeszkadzając nikomu innemu.

![Settings, Phone app: osoby, które mogą się łączyć, każda z własnym dostępem](images/dark_phone_people.png)

![Aplikacja na telefon dla pomocnika z dostępem tylko do podglądu](images/phone_view_only.png)

**Dodaj osobę**

1. Na komputerze: Settings → Phone app → **People who can connect**.
2. Wpisz jej imię, wybierz **Full access** lub **View only** i naciśnij **Add a person**.
3. Pojawia się kod i link, **jeden raz**. Osoba skanuje kod telefonem albo wysyłasz jej link. Musi być w tym samym Wi-Fi co komputer.

Aplikacja przechowuje tylko zaszyfrowaną postać klucza każdej osoby, więc link nie może zostać pokazany drugi raz. Jeśli zginie, naciśnij **New link** przy jej imieniu; stary link przestaje działać natychmiast.

**Co może każdy rodzaj osoby**

| | Ty (własny kod) | Full access | View only |
|---|---|---|---|
| Zobaczyć, kto jest na żywo, powtórki, czat, darczyńców, analitykę, aktywność | Tak | Tak | Tak |
| Przeczytać notatkę przekazania przy koncie | Tak | Tak | Tak |
| Czytać notatki o widzach | Tylko jeśli to włączysz | Tylko jeśli to włączysz | Tylko jeśli to włączysz |
| Wstrzymać, sprawdzić teraz, wyciszyć alerty, nagrywać, oznaczyć moment, dodać konto, przełączyć przełączniki konta | Tak | Tak | **Nie** |
| Pisać notatki przekazania oraz notatki o widzach, gdy są udostępnione | Tak | Tak | Nie, chyba że pozwolisz |
| Usuwać cokolwiek, zmieniać inne ustawienia, widzieć Twoje pliki, dodawać lub usuwać osoby | Nie. Robi się to na komputerze | Nie | Nie |

Osoba z dostępem view-only widzi **View only** u góry każdego ekranu, a przycisków zmieniających cokolwiek nie ma. Zasadę egzekwuje komputer, nie strona: zmiana wysłana z telefonu view-only jest odrzucana bez względu na to, co ten telefon pokazuje. Wyłączenie **Let the phone make changes** zatrzymuje każdą zmianę z każdego telefonu, także Twojego, i obejmuje pisanie notatek. Twój telefon mówi wtedy w **More**, że zmiany z telefonu są wyłączone na komputerze.

Ekran każdej osoby mówi, kim jest: **More** → **Signed in as Maya · view only**.

**Zmień lub usuń osobę**

- **Zmień jej dostęp:** wybierz Full access lub View only przy jej imieniu. Działa od jej najbliższego dotknięcia.
- **Daj jej nowy link:** **New link**. Link, który miała, przestaje działać natychmiast.
- **Usuń ją:** kosz przy jej imieniu, potem **Remove**. Jej link przestaje działać, a otwarty telefon jest odcinany w ciągu kilku sekund. Notatki, które napisała, zostają, z jej imieniem. Nikt inny nie jest dotknięty.

**New key** (przy Twoim własnym kodzie) zmienia tylko Twój własny kod. Nie usuwa osób z listy: usuń je tam.

Lista pokazuje, kiedy każda osoba połączyła się ostatnio. Wskaż tę linię, aby zobaczyć adres w Twojej sieci, z którego się połączyła.

### Notatki, które dzieli Twój zespół

Są dwa rodzaje notatek i są udostępniane inaczej.

- **Notatki przekazania** są dla zespołu. Każdy sparowany może je czytać, zawsze.
- **Notatki o widzach** zostają na komputerze. Żaden telefon nie może ich czytać ani pisać, dopóki nie włączysz **Show notes about viewers in the phone app**. Domyślnie jest wyłączone, więc notatki napisane tylko dla Ciebie nie zostaną przypadkiem pokazane pomocnikom.

**Notatka o widzu.** Gdy to włączysz, otwórz darczyńcę w aplikacji na telefon (konto → **Supporters** → osoba), aby przeczytać notatkę o nim i, jeśli możesz, ją napisać: urodziny, co lubi, co obiecano. To ta sama notatka, którą pokazuje aplikacja na komputerze po otwarciu tego darczyńcy, a komputer mówi, jaka to: "Private note (only on this PC)" albo notatka, którą mogą czytać sparowani. Pod nią widać, kto ją ostatnio zmienił i kiedy, na przykład "Last edited by Maya, 2 h ago", a **History** pokazuje każdą wcześniejszą wersję. Mała ikona ołówka przy nazwie na liście Supporters oznacza, że ta osoba ma notatkę.

Jeśli dwie osoby zmienią tę samą notatkę w tej samej chwili, widoczny jest późniejszy zapis. Wcześniejszy tekst **nie przepada**: jest w History, a osoba, która zapisała jako druga, dostaje informację, że notatka zmieniła się, gdy pisała. Na komputerze aplikacja najpierw pyta: jeśli ktoś zmienił notatkę o widzu, gdy miałeś ją otwartą, pokazuje jego notatkę i Twoją i nic nie jest zapisywane, dopóki nie wybierzesz **Keep theirs**, **Keep mine** lub **Go back**, aby dalej edytować.

**Notatka przekazania przy koncie.** Krótka notatka "dla tego, kto jest następny", u góry ekranu tego konta: co jest zaplanowane, na co uważać. Każdy sparowany może ją czytać, bez względu na przełącznik notatek o widzach. Na komputerze jest u góry Overview konta. Ma tę samą linię "last edited by" i History.

Notatki są zwykłym tekstem, do 2000 znaków dla widza i 500 dla notatki przekazania.

Dwa przełączniki w Settings → Phone app → **Notes** (w **Advanced** na tej stronie):

- **Show notes about viewers in the phone app.** Domyślnie wyłączone: notatki o widzach zostają na komputerze, a żaden sparowany telefon nie może ich czytać ani pisać. Włącz, a każdy sparowany przeczyta je na stronie darczyńcy. Najpierw przeczytaj swoje notatki: wszystko, co napisałeś tylko dla siebie, zobaczą Twoi pomocnicy.
- **View-only people may write notes.** Domyślnie wyłączone. Włącz, aby osoby view-only mogły pisać notatki przekazania i, gdy są udostępnione, notatki o widzach. Nadal nie mogą zmieniać niczego innego.

### Kto co widzi

Powiedziane wprost, żeby nie było niespodzianek:

- **Każdy, kogo sparowałeś**, Twoim kodem lub własnym linkiem, widzi to, co aplikacja zapisała o obserwowanych kontach: live'y, czat, prezenty, darczyńców, nagrania, posty, analitykę, aktywność, ile miejsca na dysku zajęto oraz notatki przekazania. View only ogranicza to, co osoba może **zmieniać**, a nie to, co może **widzieć**.
- **Notatki o widzach** nie widzi nikt na telefonie, dopóki nie włączysz "Show notes about viewers in the phone app". Gdy jest włączone, widzą je wszyscy sparowani.
- **Imię osoby** jest pokazywane przy notatkach, które pisze, wszystkim sparowanym.
- **Ty**, na komputerze, widzisz imię każdej osoby, jej dostęp, kiedy ostatnio się połączyła i adres w Twojej sieci, z którego się połączyła. Nic więcej o jej telefonie nie jest zapisywane.
- **Nikt spoza Twojej sieci** nic nie widzi. Aplikacja na telefon odpowiada tylko urządzeniom w tej samej sieci co komputer i nic z niej nie jest wysyłane do internetu. Pomocnik w innym domu nie może jej użyć; dla niego użyj alertów na telefon lub alertów dla zespołu w Settings → Notifications.
- **Usunięcie osoby** na jej prośbę (jej danych, z komputera) usuwa też notatkę o niej i każdą jej wcześniejszą wersję.

### Jak jest zabezpieczona

- Jest **wyłączona**, dopóki jej nie włączysz.
- Odpowiada tylko urządzeniom w sieci tego komputera. Wywołanie z internetu lub z drugiej strony VPN jest odrzucane bez względu na posiadany klucz.
- Nic nie otwiera się bez **klucza parowania**, który jest w kodzie, który skanujesz. Traktuj zdjęcie tego kodu jak hasło.
- Klucza nie da się zgadnąć, jest o wiele za długi. Po dziesięciu błędnych kluczach z jednego adresu w Twojej sieci w ciągu dziesięciu minut ten adres dostaje polecenie czekania dziesięć minut; właściwy klucz nadal działa od razu, więc nikt nie może Cię zablokować.
- Aby rozparować jeden telefon: na tym telefonie **More** → **Forget this phone**.
- Aby rozparować naraz każdy telefon, który używał **Twojego własnego kodu**: na komputerze Settings → Phone app → **New key**. Telefon połączony w tej chwili jest odcinany w ciągu kilku sekund. Potem zeskanuj nowy kod na telefonach, które nadal chcesz.
- Aby zatrzymać dodaną osobę: Settings → Phone app → **People who can connect** → kosz przy jej imieniu. Jest odcinana w ciągu kilku sekund. Klucz każdej osoby jest jej własny, a na komputerze przechowywana jest tylko jego zaszyfrowana postać.
- Aby zatrzymać wszystkich naraz: wyłącz **Phone app**.

Jedno warto wiedzieć: w Twojej sieci domowej połączenie nie jest szyfrowane, tak samo jak w drukarce czy telewizorze smart. Używaj jej w sieci, której ufasz. Nie włączaj jej, gdy komputer jest w publicznym Wi-Fi, takim jak w kawiarni czy hotelu.

### Aplikacja na telefon: gdy coś jest nie tak

| Co widzisz | Dlaczego | Co zrobić |
|---|---|---|
| Strona nigdy się nie ładuje ("site can't be reached") | Telefon i komputer nie są w tej samej sieci | Podłącz telefon do tego samego Wi-Fi co komputer. Dane mobilne nie zadziałają. Sieć **guest** zwykle nie sięga innych urządzeń: użyj głównej. |
| Nigdy się nie ładuje, a oba są w tym samym Wi-Fi | Zapora Windows ją blokuje | Na komputerze: Start → wpisz **Allow an app through Windows Firewall** → Change settings → znajdź **Python** (na nim działa TT HostKit) → zaznacz **Private** → OK. Potem spróbuj ponownie. |
| Nigdy się nie ładuje, a zapora jest dozwolona | VPN na komputerze odcina go od sieci domowej | W aplikacji VPN włącz "allow local network access" (może się nazywać LAN access lub split tunnelling). Bez tego VPN ukrywa komputer przed telefonem. |
| Działało, a teraz się nie ładuje | Komputer poszedł spać, TT HostKit zamknięto albo router nadał komputerowi nowy adres | Obudź komputer i otwórz TT HostKit. Jeśli nadal nie działa, zeskanuj kod ponownie: adres w nim jest zawsze aktualny. |
| Pojawia się strona "Pair this phone" | Ten telefon nie ma klucza albo klucz zmieniono przez **New key** | Zeskanuj kod w Settings → Phone app ponownie. |
| "That code is no longer valid" | Kod zeskanowano ze starego zdjęcia lub starego linku | Zeskanuj kod tak, jak jest teraz na ekranie komputera. |
| "Too many wrong tries" | Z tego telefonu przyszło dziesięć błędnych kluczy, zwykle ze starego linku | Zeskanuj kod tak, jak jest teraz na ekranie komputera. Właściwy klucz działa od razu. |
| Settings mówi "could not start on this port" | Inny program używa tego numeru portu | Settings → Phone app → **Port**: spróbuj 8788 lub 8790. Kod aktualizuje się sam; zeskanuj go ponownie. |
| Nie pokazuje się kod | Aplikacja na telefon jest wyłączona | Włącz **Phone app** na tej stronie. |
| Powtórka pokazuje czat, ale "No recording for this live" | Ten live nie był nagrywany | Włącz **Record every live** dla konta. Czat, prezenty i liczby są zapisywane dla każdego live'a, do którego aplikacja dołączy (Settings → Live → **Auto-connect to live chat**). |
| "The recording cannot play in a phone browser" | Zapisano go jako MKV, którego telefony nie odtwarzają | Settings → Live → **Recording format** → MP4. Nagrania robione od tej pory odtworzą się na telefonie. |
| Wideo jest czarne lub nie startuje na starszym telefonie | Nagranie używa nowszego formatu wideo, którego telefon nie potrafi zdekodować | Settings → Live → Smaller recordings → **Encode with** → **H.264: plays everywhere**, dla nagrań robionych od tej pory. To odtwórz na komputerze. |
| Brakuje przycisków, takich jak Record | Sterowanie jest wyłączone | Settings → Phone app → Advanced → **Let the phone make changes**. |
| U góry jest "View only" i brakuje przycisków | Ten telefon sparowano z linkiem view-only | Właściciel zmienia to na komputerze: Settings → Phone app → People who can connect → **Full access** przy Twoim imieniu. |
| Pomocnik nagle widzi "Pair this phone" | Został usunięty albo dostał nowy link | Wyślij mu nowy link albo dodaj go ponownie w People who can connect. |
| Na stronie darczyńcy nie ma notatki | Notatki o widzach zostają na komputerze, dopóki ich nie udostępnisz | Settings → Phone app → Advanced → Notes → **Show notes about viewers in the phone app**. Wszyscy sparowani będą mogli je czytać. |
| "Too many wrong tries" tylko na telefonie pomocnika | Ten telefon ciągle otwierał stary link | Daj mu **New link**. Inne osoby nie są dotknięte: licznik jest prowadzony dla każdego adresu w Twojej sieci. |
| Live room mówi "not connected to this live's chat" | Aplikacja nie dołączyła do tego pokoju | Settings → Live → **Auto-connect to live chat** albo otwórz live w podglądzie na komputerze. |
| Aplikacja na telefon jest w języku, którego nie rozumiem | Zmieniono język komputera albo wybrano język na tym telefonie | Na telefonie: **More** (ostatnia karta) → otwórz listę rozwijaną na tym ekranie → **English**. Jest blisko początku listy i zawsze zapisany jako "English". Aby zmienić komputer i każdy telefon, który za nim podąża, zobacz [Rozwiązywanie problemów](troubleshooting.md#language). |
| Liczby wyglądają na stare | Strona była w tle | Otwórz ją ponownie; odświeża się sama. Jeśli nie, pociągnij w dół lub otwórz kartę jeszcze raz. |
| Nie działa poza domem | Tak ma być | Aplikacja na telefon jest dla Twojej sieci domowej. Poza domem używaj alertów na telefon (Część 1). |

Nadal nie działa? Zobacz [Rozwiązywanie problemów](troubleshooting.md) albo [zgłoś problem](https://github.com/tthostkit/tthostkit/issues/new/choose), opisując, co próbowałeś.

---

## Część 3. Prywatność, gdy korzysta z niej zespół

TT HostKit zapisuje to, co inni zrobili w publicznych live'ach: ich nazwy, komentarze, prezenty i nagrania, w których występują. Sam, to zostaje na Twoim komputerze. Z zespołem część trafia do innych osób. Ta część mówi dokładnie co i jak to utrzymać w porządku.

### Każdy sposób, w jaki coś trafia do innej osoby

| Co włączasz lub robisz | Co opuszcza komputer | Kto to potem widzi | Jak to zatrzymać |
|---|---|---|---|
| Aplikacja na telefon z Twoim własnym kodem | Nic nie idzie do internetu. Urządzenia w Twojej sieci, które mają Twój klucz, mogą czytać to, co aplikacja zapisała | Ty, na własnych urządzeniach | **New key** (zmienia tylko Twój kod; pomocnicy zachowują swoje linki) albo wyłącz aplikację na telefon |
| Link dla pomocnika (full access lub view only) | To samo, dla urządzenia tej osoby | Ta osoba: live'y, czat, prezenty, darczyńcy, nagrania, posty, analityka, aktywność, notatki przekazania | Kosz przy jej imieniu |
| **Show notes about viewers in the phone app** (domyślnie wyłączone) | Twoje notatki o widzach, na sparowane urządzenia | Wszyscy sparowani, z imieniem autora każdej notatki | Wyłącz to z powrotem |
| Alerty na telefon (ntfy) | Tekst każdego alertu, przez usługę ntfy | Każdy, kto zna nazwę Twojego kanału | **New topic** |
| **Alerts for a team** (Discord lub Telegram) | Tekst każdego zaznaczonego alertu i jego link, jeśli go ma. Bez obrazów, bez plików | Wszyscy na tym kanale lub w tym czacie oraz sam Discord lub Telegram | Wyłącz kanał; usuń webhook lub unieważnij token bota |
| **Report** live'a, lista podziękowań, wyeksportowana lista | Plik lub tekst, który wysyłasz sam | Ten, komu go wyślesz, i ten, komu on go przekaże | Po wysłaniu nie można tego cofnąć |
| **Send to phone…** | Jedno nagranie, na sparowany telefon w Twojej sieci | Osoba trzymająca ten telefon, która może zapisać plik | Po zapisaniu nie można tego cofnąć |
| **Move to another PC** | Jeden plik zip z bazą danych i tym, co zaznaczysz | Ten, kto ma plik. Nie ma hasła | Usuń plik po przeniesieniu |

Nic z tej tabeli nie jest włączone, dopóki tego nie włączysz lub nie zrobisz. Aplikacja nie ma własnego serwera ani telemetrii.

### Co view only znaczy, a czego nie znaczy

**View only** powstrzymuje osobę przed zmienianiem rzeczy: nie może wstrzymywać, nagrywać, oznaczać momentu, dodawać konta ani, chyba że pozwolisz, pisać notatek. Niczego nie ukrywa. Pomocnik view-only czyta ten sam czat, prezenty, darczyńców i analitykę co Ty, razem z kwotami pieniężnymi. Jeśli ktoś nie powinien tego widzieć, nie paruj go; wyślij mu raport albo użyj alertów dla zespołu.

### Co Ty, właściciel, możesz zobaczyć o pomocnikach

Imię każdej osoby, jej dostęp, kiedy ostatnio się połączyła i adres w Twojej sieci, z którego się połączyła. Nic więcej o jej telefonie nie jest zapisywane. Jej imię jest pokazywane przy notatkach, które pisze, wszystkim sparowanym i zostaje przy tych notatkach po tym, jak ją usuniesz.

### Co jest przechowywane gdzie

- **Klucze parowania.** Aplikacja przechowuje tylko zaszyfrowaną postać klucza każdego pomocnika, więc link nie może być pokazany dwa razy. Twój własny klucz parowania oraz klucze Discord i Telegram są przechowywane w pliku ustawień na komputerze tak, jak są: każdy, kto może otworzyć Twoje konto Windows, może je przeczytać.
- **W Twojej sieci** połączenie aplikacji na telefon nie jest szyfrowane. Używaj jej w sieci, której ufasz.
- **Plik dla innego komputera** nie zawiera listy pomocników ani żadnego klucza parowania. Import pliku zostawia parowania tego komputera bez zmian, więc na nowym komputerze włączasz aplikację na telefon i dodajesz pomocników od nowa.

### Gdy widz prosi o usunięcie

Na komputerze kliknij osobę prawym przyciskiem → **Erase this person's data…**. Usuwa to, co aplikacja o niej zapisała, razem z Twoją notatką o niej i każdą jej wcześniejszą wersją, i może powstrzymać ponowne zapisanie jej. Nie sięga tego, co już opuściło komputer: raportu, który komuś wysłano, wiadomości na Discordzie lub Telegramie, nagrania zapisanego na telefonie pomocnika, pliku zrobionego dla innego komputera. Poproś tych, którzy to mają, o usunięcie. Nagrania, klipy i zrzuty ekranu, na których widać osobę, też nie są zmieniane; usuń pliki, jeśli mają zniknąć. Szczegóły są w [FAQ](faq.md#a-viewer-asked-me-to-remove-their-data-how-do-i-do-that).

### Dobre praktyki dla zespołu

1. **Jeden link na osobę.** Nigdy nie dawaj swojego kodu ani linku jednego pomocnika drugiej osobie. Wtedy usunięcie jednej osoby nikomu innemu nie przeszkadza, a każda notatka ma właściwe imię.
2. **Zacznij od View only.** Full access daj ludziom, którzy naprawdę muszą wstrzymywać, nagrywać lub dodawać konta.
3. **Przeczytaj notatki, zanim je udostępnisz.** Włącz notatki o widzach tylko wtedy, gdy wszystko w nich nadaje się do przeczytania przez cały zespół. Pisz notatki tak, jakby widz mógł kiedyś poprosić o ich pokazanie.
4. **Usuwaj ludzi, gdy odchodzą z zespołu,** tego samego dnia. Zaglądaj od czasu do czasu na "last connected"; usuń każdego, kogo nie poznajesz, i naciśnij **New key** dla swojego kodu.
5. **Trzymaj alerty zespołu na prywatnym kanale.** Użyj kanału Discord lub czatu Telegram, w którym jest tylko zespół, i zaznacz tylko alerty, których zespół potrzebuje. Alerty mogą zawierać nazwę lub słowa widza.
6. **Traktuj linki, kody i klucze jak hasła.** Wysyłaj link do parowania prosto do osoby, nigdy do grupy. Nie publikuj zrzutu ekranu strony Phone app ani Notifications.
7. **Raporty wysyłaj tylko hostowi i osobom, które host wskaże.** Wymieniają widzów i to, ile każdy dał.
8. **Usuwaj to, co było potrzebne tylko raz:** plik zrobiony dla innego komputera, nagranie wysłane na telefon, wyeksportowaną listę.
9. **Nagrania innych osób są Twoją odpowiedzialnością.** To, czy wolno Ci nagrywać, zachowywać lub publikować cudzy live, zależy od prawa tam, gdzie jesteś, i od praw tej osoby. Ustalcie w zespole, kto może co publikować, i usuń nagranie, gdy poprosi o to osoba, która na nim jest.
10. **Tylko w sieci, której ufasz.** Wyłącz aplikację na telefon, gdy komputer jest w publicznym Wi-Fi.
