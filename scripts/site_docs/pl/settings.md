# Opis ustawień

Każde ustawienie znajduje się na stronie **Settings** i zapisuje się od razu po zmianie. Ta strona jest generowana z `tthostkit/settings_schema.py`.

Ustawienia **dla konta** można zmienić dla jednego konta w **Accounts → Overrides**. **Restart** oznacza, że zmiana zadziała po ponownym uruchomieniu aplikacji.

## General

| Setting | Default | Uwagi |
|---|---|---|
| Language | auto | Język aplikacji. Przycisk English obok zawsze przełącza z powrotem na angielski. |
| Theme | Dark | Ciemne lub jasne kolory. 'Follow Windows' dopasowuje się do ustawienia Windows. |
| Sidebar | Pinned open | Pinned zostawia menu otwarte. Auto-hide zwija je do ikon i otwiera, gdy na nie wskażesz. |
| Sidebar side | Follow the language | Ustawia menu po lewej lub po prawej. 'Follow the language' daje prawą stronę dla arabskiego i urdu, a lewą dla pozostałych. |
| Back and Forward bar | On | Pokazuje, skąd przyszedłeś, z przyciskami Back i Forward w prawym górnym rogu. Działają też Alt+Left, Alt+Right i boczne przyciski myszy. |
| Start with Windows | On | Uruchamia TT HostKit automatycznie po zalogowaniu do Windows, żeby nie przegapić żadnego live'a. |
| Start minimised to tray | On | Gdy aplikacja startuje z Windows, czeka cicho w zasobniku zamiast otwierać okno. |
| Close button hides to tray | Off | On: X chowa okno do ikony w zasobniku i dalej obserwuje. Off: X zamyka aplikację całkowicie. |
| Ask before quitting | Off | Pyta 'Are you sure?' przed zamknięciem, żebyś nie przerwał obserwowania przez przypadek. |
| Log level | Info | Ile szczegółów trafia na stronę Logs. Zostaw Info, chyba że zgłaszasz problem. |
| Browse | On | Pokazuje Browse w menu. Wyłącz, jeśli nigdy nie oglądasz TikToka w aplikacji; nic nie jest usuwane. |
| Analytics | On | Pokazuje Analytics w menu. Wyłącz, jeśli tylko nagrywasz live'y; nic nie jest usuwane. |
| Search | On | Pokazuje Search w menu. Wyłącz, jeśli nigdy nie szukasz w czatach i wśród osób; nic nie jest usuwane. |
| Activity | On | Pokazuje Activity w menu. Wyłącz, jeśli nie czytasz listy zdarzeń; nadal są zapisywane. |
| Recordings | On | Pokazuje Recordings w menu. Wyłącz, jeśli nie nagrywasz live'ów; zapisane już pliki zostają. |
| Live co-pilot | On | Pokazuje przyciski Co-pilot w Analytics i w podglądzie live'a. Wyłącz, jeśli nigdy sam nie prowadzisz live'a; nic nie jest usuwane. |

## Monitoring

| Setting | Default | Uwagi |
|---|---|---|
| Profile check interval | 900 s | Jak często sprawdzać profil każdej osoby pod kątem nowych obserwujących oraz zmian nazwy, opisu i zdjęcia. _(dla konta)_ |
| Posts check interval | 1200 s | Jak często szukać nowych filmów i postów ze zdjęciami. _(dla konta)_ |
| Stories check interval | 1800 s | Jak często szukać nowych stories. Stories znikają po 24 godzinach, więc co 30 minut w zupełności wystarczy. _(dla konta)_ |
| Follower / following list interval | 86400 s | Jak często ponownie czytać listy obserwujących i obserwowanych. Są duże, więc raz dziennie to rozsądnie. _(dla konta)_ |
| Live check interval | 60 s | Jak często sprawdzać, czy ktoś wszedł na żywo. Krócej oznacza szybsze alerty, ale więcej ruchu. _(dla konta)_ |
| Check more often near usual live times | On | W porze dnia, o której konto zwykle wchodzi na żywo, sprawdzanie odbywa się dwa razy częściej (nigdy rzadziej niż co 30 sekund). _(dla konta)_ |
| Jitter | 20 % | Dodaje odrobinę losowości do czasu każdego sprawdzenia, żeby aplikacja zachowywała się mniej jak robot. |
| Stagger between accounts | 8 s | Rozkłada w czasie pierwsze sprawdzenia przy starcie aplikacji, zamiast sprawdzać wszystkich naraz. |
| Concurrent requests | 3 | Ile sprawdzeń może działać jednocześnie. Mniej jest łagodniejsze dla Twojego łącza. |
| Request timeout | 30 s | Jak długo czekać na odpowiedź TikToka, zanim to sprawdzenie zostanie porzucone. |
| Backoff base | 60 s | Po nieudanym sprawdzeniu tyle czeka się przed kolejną próbą. Czas oczekiwania podwaja się przy każdej porażce. |
| Backoff ceiling | 600 s | Najdłuższy czas oczekiwania między próbami, gdy coś ciągle się nie udaje. |
| Alert after consecutive failures | 5 | Powiadamia, gdy konto nie przeszło tylu sprawdzeń z rzędu. |
| Follower milestone step | 1000 | Alert, gdy liczba obserwujących przekroczy okrągłą wartość, np. co 1000. Ustaw 0, aby wyłączyć. _(dla konta)_ |
| Minimum gap between history points | 600 s | Jak często punkt jest zapisywany na wykresie obserwujących, gdy nic się nie zmieniło. Zmiany są zawsze zapisywane. |

## Live

| Setting | Default | Uwagi |
|---|---|---|
| Auto-connect to live chat | On | Gdy ktoś wchodzi na żywo, cicho dołącza do czatu (bez logowania), by zapisywać komentarze, prezenty i gości. _(dla konta)_ |
| Auto-open live viewer | Off | Otwiera okno podglądu live'a automatycznie w chwili, gdy ktoś wchodzi na żywo. _(dla konta)_ |
| Auto-record lives | Off | Automatycznie nagrywa każdy live do pliku wideo na Twoim komputerze. _(dla konta)_ |
| Viewer starts muted | On | Podgląd live'a otwiera się bez dźwięku. Kliknij głośnik, aby włączyć. |
| Viewer volume | 60 % | Początkowa głośność podglądu live'a. |
| Stream quality | Best available | Jakość obrazu przy oglądaniu i nagrywaniu. Niższa zużywa mniej internetu i miejsca na dysku. |
| Save chat logs | On | Zachowuje kopię czatu, prezentów i gości z każdego live'a, żebyś mógł je przeczytać później. _(dla konta)_ |
| Log viewer joins | Off | Zapisuje też każdego, kto wchodzi na live. Przydatne do wypatrywania osób, ale logi są wtedy dużo większe. |
| Chat lines kept in viewer | 2000 | Ile wiadomości czatu podgląd trzyma na ekranie. Starsze znikają z widoku. |
| Reconnect attempts | 5 | Jeśli połączenie z live'em się zerwie, a on wciąż trwa, spróbuj połączyć się ponownie tyle razy. |
| End-of-live grace | 90 s | Po zerwaniu połączenia tyle czeka się, zanim uzna się, że live naprawdę się skończył. |
| Chat keywords to alert on | auto | Słowa lub nazwy, na które nasłuchiwać w czatach live'ów, oddzielone przecinkami. Alert pojawia się, gdy któreś padnie. _(dla konta)_ |
| Keyword alert cooldown | 120 s | Po alercie o słowie kluczowym tyle czasu milczy o tym samym słowie w tym samym live'ie. |
| ffmpeg | auto | Darmowe narzędzie, które nagrywa live'y. Zostaw puste, a aplikacja sama je znajdzie. |
| Recordings to keep per account | 0 recordings | Zachowywane są tylko najnowsze nagrania każdego konta; starsze trafiają do Kosza. 0 zachowuje wszystkie. _(dla konta)_ |
| Make recordings smaller | Off: keep as recorded | Po zakończeniu live'a koduje nagranie ponownie, żeby zajmowało mniej miejsca. Przez pewien czas obciąża procesor komputera. _(dla konta)_ |
| Custom: quality number | 29 | Dla Custom. 18 jest prawie jak nagrane, 40 jest bardzo małe i rozmyte. 26 do 32 pasuje do większości live'ów. _(dla konta)_ |
| Custom: picture size | Keep the size | Dla Custom. Zmniejsza sam obraz, co oszczędza najwięcej miejsca. _(dla konta)_ |
| Encode with | H.265: smallest | H.265 daje najmniejszy plik. H.264 jest większy, ale odtworzy go wszystko, także stare telefony i edytory. |
| Recording format | MP4 (remux after) | Typ pliku nagrań. MP4 odtwarza się wszędzie. TS to plik surowy i najbezpieczniejszy, gdy komputer się zawiesi. |
| Maximum recording length | 6.0 h | Zatrzymuje nagrywanie po tym czasie, żeby zapomniany live nie zapełnił dysku. _(dla konta)_ |
| Stop recording below free space | 5.0 GB | Zatrzymuje nagrywanie, gdy dysk jest tak blisko zapełnienia. |
| Warn when free space is below | 10.0 GB | Status nagrywania ostrzega, gdy na dysku z nagraniami jest mniej wolnego miejsca, zanim nagrywanie będzie musiało się zatrzymać. |

## Guests & audience

| Setting | Default | Uwagi |
|---|---|---|
| Detect guests in watched rooms | On | Pokazuje na ekranie, kto dołącza do hosta w live'ach z wieloma gośćmi. _(dla konta)_ |
| Alert on every guest | Off | Alert przy każdym gościu. Off: alert tylko wtedy, gdy ktoś, kogo obserwujesz, dołączy jako gość. |
| Resolve guest names | On | Dopasowuje nazwy do gości, porównując ich z osobami widzianymi na czacie lub we wcześniejszych live'ach. |
| Audience spotting | On | Śledzi czaty live'ów w poszukiwaniu osób, na których Ci zależy, i mówi, gdy się pojawią. |
| Spot watched accounts in audiences | On | Wypatruje też kont z Twojej listy Accounts, gdy pojawiają się w cudzym live'ie. |
| Extra people to spot | auto | Inne @username do wypatrywania w live'ach, oddzielone przecinkami. Nie musisz ich obserwować. |
| Spot alert cooldown per person/room | 1800 s | Po zauważeniu kogoś tyle czasu czeka się, zanim znów zaalarmuje o nim w tym samym live'ie. |

## Followers & following

| Setting | Default | Uwagi |
|---|---|---|
| Cache follower and following lists | On | Trzyma kopię tego, kto obserwuje każde konto i kogo ono obserwuje, żebyś mógł szukać i widzieć zmiany. _(dla konta)_ |
| Cache followers | On | Uwzględnia listę osób, które je obserwują. _(dla konta)_ |
| Cache following | On | Uwzględnia listę osób, które ono obserwuje. _(dla konta)_ |
| Most people kept per list | 20000 | Przestaje czytać listę po tylu osobach. Ogromne listy trwają długo i wymagają wielu zapytań. _(dla konta)_ |
| Pause between pages | 1.5 s | Krótka przerwa między stronami listy, żeby nie zasypywać TikToka zapytaniami zbyt szybko. |

## Insights & clips

| Setting | Default | Uwagi |
|---|---|---|
| Value of one diamond | 0.005 | Mniej więcej tyle zarabia jeden diament z prezentu; służy do szacowania zarobków. Prawdziwe wypłaty bywają inne. _(dla konta)_ |
| Currency symbol | $ | Symbol waluty pokazywany przy szacunkach zarobków. _(dla konta)_ |
| Clip lead-in | 15 s | Ile wideo zachować przed najlepszym momentem przy tworzeniu klipu. |
| Clip lead-out | 20 s | Ile wideo zachować po najlepszym momencie przy tworzeniu klipu. |
| Clip export | Instant, lossless | Instant jest szybki i zachowuje pełną jakość, ale może zacząć się o sekundę wcześniej. Frame-accurate jest dokładny, ale wolniejszy. |
| Chat subtitle display time | 4.0 s | Jak długo każda wiadomość czatu zostaje na ekranie w wyeksportowanych napisach z czatu. |
| Gone quiet after | 3 lives | Najlepszy darczyńca jest oznaczany jako 'gone quiet', gdy opuści tyle Twoich live'ów z rzędu. |
| Follower attribution window | 172800 s | Nowy lub utracony obserwujący jest przypisywany do ostatniego live'a lub posta z tego czasu przed zdarzeniem. |
| Highlight reel length | 60 s | Mniej więcej tak długi ma być automatyczny film z najlepszymi momentami. |
| Captions on reel moments | On | Pokazuje krótki podpis przy każdym momencie filmu, np. 'Gift burst'. |
| Vertical reel (9:16) | On | Robi film pionowy (9:16) na TikToka, Reels i Shorts. Off zachowuje kształt nagrania. |

## Goals & reports

| Setting | Default | Uwagi |
|---|---|---|
| Monthly diamond goal | 0 | Analytics pokazuje Twoje tempo względem niego. 0 = brak celu. Każde konto może mieć własny. _(dla konta)_ |
| Monthly follower goal | 0 | Ilu nowych obserwujących zdobyć w miesiącu. 0 = brak celu. Każde konto może mieć własny. _(dla konta)_ |
| Make a monthly report | On | Na początku każdego miesiąca zapisywany jest jednostronicowy raport z poprzedniego miesiąca dla każdego hosta, który wszedł na żywo. |
| Tell me about unusual lives | On | Po live'ie: rekord, najlepszy darczyńca wracający po przerwie albo live znacznie poniżej Twojej normy. |
| Raise the live goal when it is reached | Off | Cel co-pilota rośnie o krok podany niżej za każdym razem, gdy go osiągniesz. _(dla konta)_ |
| Raise it by | 25 % | O ile wyższy jest następny cel. _(dla konta)_ |
| Never raise it past | 0 | 0 = bez limitu. _(dla konta)_ |
| Show take-home money | Off | Dodaje obok szacowanej wartości to, co zostaje Ci po udziale platformy i prowizji agencji. _(dla konta)_ |
| Platform's share | 0.0 % | Część wartości diamentu, którą zatrzymuje platforma. 0, jeśli Twoja wartość diamentu jest już tym, co otrzymujesz. _(dla konta)_ |
| Agency's fee | 0.0 % | Pobierana z tego, co zostaje po udziale platformy. _(dla konta)_ |
| Show the forecast | On | Szacunek diamentów dla planowanych godzin, w Analytics → Overview. |
| Hours I plan to go live | 10.0 h | Prognoza dotyczy tylu godzin. _(dla konta)_ |
| Base it on my last | 12 lives | Ile ostatnich live'ów wykorzystuje szacunek. |
| Ideal length: lives needed | 2 lives | Fragment live'a jest oceniany, gdy co najmniej tyle live'ów trwało tak długo. |
| Ideal length: tailing off means | 40 % | Tempo spadło, gdy utrzymuje się poniżej tego udziału Twojego najlepszego fragmentu. |
| Hosts side by side: measures | auto | Zostaw puste dla wszystkich. Wybierz z: lives, hours, diamonds, value, rate, gifters, peak, viewers, comments, follows. |
| Rival to compare with | auto | @username innego hosta obserwowanego przez tę aplikację. Puste = obserwowany host, z którym dzielisz najwięcej widzów. _(dla konta)_ |
| Posts: a live counts as following if within | 24 h | Godziny między postem a początkiem następnego live'a. |
| Posts: compare with my last | 10 lives | Twoja norma to środkowe tempo z tylu poprzednich live'ów. |
| Posts: a gap needs at least | 2 posts | Odstęp między postem a wejściem na żywo jest uznany za najlepszy tylko przy tylu postach. |
| Posts: your usual needs at least | 5 posts | Post jest uznany za powyżej lub poniżej normy tylko wtedy, gdy co najmniej tyle innych postów ma odczyt w tym samym wieku. |
| Posts: a best day or hour needs at least | 3 posts | Dzień lub godzina są uznane za najlepszy czas na post tylko wtedy, gdy mają co najmniej tyle postów. |
| Posts: taking off means | 3.0 times usual | Ostatni post wystrzeliwuje, gdy jego wyświetlenia sięgną tylu razy normy konta w tym samym wieku. Niższa wartość daje częstsze alerty. _(dla konta)_ |
| Best times: diamonds per viewer hour | On | Dodaje tę miarę do mapy cieplnej Best times. |
| Message for a supporter gone quiet | Hi {name}, we have missed you in {host}'s lives. Hope to see you again soon! | Kopiowana do schowka, żebyś mógł ją wysłać sam. Możesz użyć {name}, {username}, {host} i {days}. _(dla konta)_ |

## Live helpers

| Setting | Default | Uwagi |
|---|---|---|
| Warn when the room is emptying | On | Co-pilot ostrzega, gdy widzowie lub czat szybko spadają. |
| Warn at a fall of | 30 % | Jak duży spadek widzów lub czatu liczy się jako spadek. |
| Measured over | 120 s | Odcinek czasu, w którym mierzy się spadek. |
| Then stay quiet for | 300 s | Żeby jeden spadek nie ostrzegał w kółko. |
| Watch | Viewers and chat | Czy obserwować liczbę widzów, tempo czatu, czy oba. |
| Tell me when a top supporter arrives | On | Pokazywane w co-pilocie, gdy do Twojego live'a dołączy ktoś z segmentów poniżej. |
| Which supporters | Whale, Regular | Segmenty z Analytics → Gifters: Whale, Regular, New, Lapsed, One-time, Occasional. |
| Sound | No sound | Dźwięk po przybyciu najlepszego darczyńcy, odtwarzany na tym komputerze. |
| Show the battle gap | On | Pod paskiem bitwy: różnica, jak szybko punktuje każda strona i ile potrzeba, by wyrównać. |
| Highlight the last | 30 s | Końcowe sekundy bitwy są wyróżnione. |
| Scoring rate measured over | 30 s | Tempo punktowania pod paskiem bitwy jest uśredniane z tego czasu. |
| Hide repeated messages | On | Wiadomość powtórzona zbyt często nie trafia na listy co-pilota. |
| Repeated at least | 3 times | Ile razy ta sama wiadomość musi się pojawić, zanim zostanie ukryta. |
| Within | 60 s | Powtórzenia muszą nastąpić w tym czasie. |
| My warn words | auto | Twoja własna lista. Co-pilot oznacza komentarz, który zawiera któreś z tych słów. Nic nie mówi o zasadach TikToka. |
| Moderator view | Off | Co-pilot bez kwot pieniężnych, dla kogoś, kto pomaga w pokoju. |
| Panels to show | alerts, questions, returning, first, goal | Dowolne z: alerts, questions, returning, first, goal. |
| Digest after every live | On | Najlepsze momenty, największe spadki, nowi najlepsi darczyńcy i kilka sugestii, zapisywane po zakończeniu live'a. |
| Top moments to list | 5 | Ile najlepszych momentów live'a wymienia podsumowanie. |
| Drop-offs to list | 3 | Ile największych spadków widzów wymienia podsumowanie. |
| A drop-off is a fall of | 20 % | Widzowie spadają o tyle z jednej minuty na następną. |
| Top gifters to check for new faces | 5 | Podsumowanie wymienia każdego nowego wśród tylu najlepszych darczyńców. |
| Overlays for OBS | Off | Udostępnia pięć stron jako źródła przeglądarki wyłącznie na tym komputerze: pasek celu, ranking darczyńców, ostatnie prezenty, wyniki ankiety i zwycięzcę rozdania. _(restart)_ |
| Port | 8765 | Strony są pod adresem http://127.0.0.1:<port>/ na tym komputerze. _(restart)_ |
| Leaderboard rows | 5 | Ilu darczyńców pokazuje nakładka z rankingiem. |
| Recent gifts shown | 6 | Ile ostatnich prezentów pokazuje nakładka z ostatnimi prezentami. |
| Gift-tier triggers | Off | Zapisuje linię do Triggers/events.jsonl i na serwer nakładek, gdy prezent osiągnie próg, dla innych narzędzi. |
| Tiers (diamonds) | 100, 1000, 5000 | Prezent uruchamia najwyższy próg, jaki osiągnie. |
| Remind me before a planned live | 15 min | Alert tyle czasu przed terminem z Twojego planu tygodnia (co-pilot → Before you go live). 0 = bez przypomnień. |
| Speak alerts during a live | Off | Gdy co-pilot jest otwarty podczas live'a, komputer mówi zdarzenia wybrane poniżej. Nic nie jest wysyłane do samego live'a. |
| Mute voice alerts for now | Off | Wycisza mowę i dźwięki bez zmieniania Twoich wyborów. Przycisk głośnika w co-pilocie robi to samo. |
| A gift arrives | Say it | Co się dzieje, gdy przychodzi prezent o wartości co najmniej takiej jak niżej: wypowiadany jest nadawca i nazwa albo odtwarzany jest krótki dźwięk. |
| Only gifts worth at least | 100 diamonds | Mniejsze prezenty pozostają ciche, żeby strumień róż nie mówił Ci do słowa. |
| A top supporter arrives | Say it | Gdy dołączy ktoś z wybranych segmentów (Supporter arrives, wyżej): 'Maya is here' albo krótki dźwięk. |
| A new follower | Nothing | Gdy ktoś zaczyna obserwować podczas live'a. Domyślnie wyłączone: w ruchliwym live'ie to dużo mówienia. |
| A question in chat | Nothing | Gdy komentarz kończy się znakiem zapytania, jest czytany na głos. Domyślnie wyłączone. |
| Voice volume | 80 % | Jak głośny jest głos. Dźwięki używają głośności systemu. |
| Voice speed | 0 | 0 to normalna prędkość głosu. Niżej wolniej, wyżej szybciej. |
| Voice | auto | Nazwa zainstalowanego głosu. Puste = domyślny głos systemu. Wybierz z listy w Voice alerts w co-pilocie. |
| Pause between lines | 1.5 s | Cisza po każdej wypowiedzianej linii, żeby alerty nigdy się nie zlewały. |
| Lines that may wait | 5 | Gdy czeka więcej linii niż tyle, najstarsza jest porzucana, żeby burza prezentów nie mówiła przez minuty. |

## Live co-pilot

| Setting | Default | Uwagi |
|---|---|---|
| Goal | Diamonds | Co liczy pasek postępu w oknie co-pilota podczas live'a. |
| Goal target | 1000 | Liczba, którą chcesz osiągnąć w jednym live'ie. 0 ukrywa pasek celu. |
| Question stays open for | 180 s | Jak długo pytanie bez odpowiedzi zostaje w co-pilocie, zanim zniknie. |
| Window opacity | 92 % | Jak przezroczyste jest okno co-pilota, żeby mogło leżeć nad innymi aplikacjami. |
| Text size | 13 px | Rozmiar tekstu w oknie co-pilota. |
| Open when my account goes live | Off | Otwiera co-pilota automatycznie, gdy konto podane niżej wejdzie na żywo. |
| My account | auto | Twój własny @username. Co-pilot traktuje to konto jako hosta. |

## Weekly digest

| Setting | Default | Uwagi |
|---|---|---|
| Make a weekly digest | On | Raz w tygodniu tworzy jednostronicowe podsumowanie wzrostu, najlepszego live'a, najlepszych darczyńców i najlepszej pory. |
| Day | Monday | W który dzień powstaje tygodniowe podsumowanie. |
| Time | 09:00 | O której godzinie powstaje tygodniowe podsumowanie. |
| Send headline to phone | On | Wysyła też najważniejsze liczby na Twój telefon, jeśli alerty na telefon są włączone. |
| Open the digest when it is ready | Off | Otwiera stronę podsumowania w przeglądarce od razu po jej utworzeniu. |

## Posts

| Setting | Default | Uwagi |
|---|---|---|
| Track posts | On | Obserwuje nowe filmy i posty ze zdjęciami. _(dla konta)_ |
| Auto-download new posts | On | Zapisuje każdy nowy post na Twoim komputerze, gdy tylko się pojawi. _(dla konta)_ |
| Download existing posts at first check | Off | Zapisuje też posty, które były już na koncie, gdy je dodałeś. _(dla konta)_ |
| Track stories | On | Obserwuje nowe stories. _(dla konta)_ |
| Auto-download stories | On | Zapisuje stories na Twoim komputerze, zanim znikną po 24 godzinach. _(dla konta)_ |
| Posts examined per check | 30 | Ile najnowszych postów sprawdzać przy każdym sprawdzeniu. 30 w zupełności wystarczy, chyba że ktoś publikuje bardzo dużo. |
| yt-dlp format | bv*+ba/b | Zaawansowane: jaką jakość wideo wybiera program pobierający. Zostaw bez zmian, chyba że wiesz, że trzeba. |
| gallery-dl fallback for photo posts | On | Używa drugiego narzędzia do pobierania pokazów zdjęć, gdy pierwsze sobie nie radzi. |
| Download timeout | 600 s | Rezygnuje z pojedynczego pobierania, jeśli trwa dłużej niż to. |
| Download sub-folder | {handle} | Jak pobrane pliki są sortowane do folderów, np. jeden folder na konto. |
| Latest posts shown for an account | 12 posts | Ile postów pokazuje na początku Overview konta. More dodaje tyle samo. Każde konto może mieć własne. _(dla konta)_ |
| Track post performance | On | Zapisuje wyświetlenia i polubienia każdego ostatniego posta w czasie, żebyś widział, jak szybko rósł. _(dla konta)_ |
| Sample views and likes every | 3600 s | Jak często odnotowuje się wyświetlenia i polubienia. Są odczytywane podczas zwykłego sprawdzania postów. _(dla konta)_ |
| Track each post for | 14 days | Posty starsze niż to nie są już próbkowane. |

## Notifications

| Setting | Default | Uwagi |
|---|---|---|
| Alerts on | On | Off: żadnych wyskakujących okien ani alertów na telefon. Każde konto można wyłączyć osobno; jego aktywność nadal jest zapisywana. _(dla konta)_ |
| Windows toasts | On | Pokazuje wyskakujące powiadomienia na tym komputerze. |
| Toast sound | On | Odtwarza dźwięk przy każdym wyskakującym oknie. |
| Which sound | Windows default | Dźwięk odtwarzany przy alercie. Każde konto może mieć własny, żebyś wiedział, o kogo chodzi, bez patrzenia. _(dla konta)_ |
| My own sound file | auto | Plik .wav odtwarzany, gdy wybrano 'My own sound file'. Każde konto może mieć własny. _(dla konta)_ |
| ntfy push to phone | Off | Wysyła alerty na telefon przez darmową aplikację ntfy. Zeskanuj kod QR powyżej, aby ją skonfigurować. |
| ntfy server | https://ntfy.sh | Używana usługa ntfy. Zostaw ntfy.sh, chyba że prowadzisz własną. |
| ntfy topic | auto | Nazwa Twojego prywatnego kanału alertów na telefon. Każdy, kto ją zna, może je czytać, więc zachowaj ją w tajemnicy. |
| ntfy access token | auto | Potrzebny tylko wtedy, gdy prowadzisz własny serwer ntfy chroniony hasłem. |
| Attach cover/avatar images | On | Dodaje zdjęcie profilowe lub okładkę wideo do alertów na telefon. |
| Discord alerts for a team | Off | Wysyła alerty zaznaczone w Events na kanał Discord. Wszyscy na tym kanale mogą je czytać. |
| Discord webhook link | auto | Wklej link webhooka z ustawień kanału (Integrations, Webhooks). Zachowaj go w tajemnicy: pozwala każdemu tam pisać. |
| Telegram alerts for a team | Off | Wysyła alerty zaznaczone w Events do czatu Telegram przez Twojego własnego bota. Wszyscy w tym czacie mogą je czytać. |
| Telegram bot token | auto | Token, który BotFather dał Twojemu botowi. Zachowaj go w tajemnicy: pozwala każdemu pisać jako bot. |
| Telegram chat ID | auto | Numer czatu lub grupy, w której pisze bot (numer grupy zaczyna się od -), albo publiczny @channelname. |
| Do not disturb | Off | Wycisza każdy alert. Wszystko nadal jest zapisywane w Activity. |
| Quiet hours | Off | Włącza ciche godziny, na przykład w nocy. |
| Quiet from | 23:00 | Kiedy zaczynają się ciche godziny. |
| Quiet until | 07:30 | Kiedy kończą się ciche godziny. |
| During quiet hours | Deliver silently | Co dzieje się w ciche godziny: alerty przychodzą po cichu, są wstrzymywane albo przechodzą tylko live'y. |
| Toast 'Mute' button duration | 60 min | Jak długo przycisk Mute w wyskakującym oknie wycisza alerty. |

### Per-event notifications

| Event | Windows toast | Phone (ntfy) | ntfy priority |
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

| Setting | Default | Uwagi |
|---|---|---|
| Phone app | Off | Udostępnia TT HostKit w rozmiarze telefonu telefonom sparowanym przez zeskanowanie kodu. Tylko w Twoim własnym Wi-Fi; domyślnie wyłączone. |
| Let the phone make changes | On | On: sparowany telefon może wstrzymywać, sprawdzać, nagrywać i dodawać konta. Off: może tylko patrzeć. Nigdy nie może niczego usuwać. |
| Port | 8787 | Port, na którym udostępniana jest aplikacja na telefon. Windows może raz zapytać, czy zezwolić na niego w sieciach prywatnych: zgódź się. |
| Pairing key | auto | Sekret zawarty w kodzie parowania. Każdy w Twoim Wi-Fi, kto go ma, może otworzyć aplikację na telefon, więc zachowaj go w tajemnicy. |
| Show notes about viewers in the phone app | Off | On: notatki o widzach są widoczne w aplikacji na telefon dla wszystkich sparowanych. Off: są tylko na tym komputerze. |
| View-only people may write notes | Off | On: osoby z dostępem tylko do podglądu mogą też pisać notatki o widzach i notatki przekazania. Nadal nie mogą zmieniać niczego innego. |

## Capture

| Setting | Default | Uwagi |
|---|---|---|
| Screenshot shortcut | Ctrl+Shift+S | Działa w każdym oknie aplikacji. Puste = bez skrótu. |
| Copy each screenshot to the clipboard | On | Gotowy do wklejenia do czatu lub edytora. |
| Screenshots folder | auto | Puste = <data>/Screenshots. W środku jeden folder na konto. |
| Record shortcut | Ctrl+Shift+R | Włącza i wyłącza nagrywanie okna na wierzchu. Puste = bez skrótu. |
| Record sound | On | To, co odtwarza komputer (live lub powtórka tak, jak ją słyszysz), trafia do nagrania. |
| Recording shape | As the window | Stały kształt dopasowuje okno wewnątrz tej ramki. |
| Save the last | 30 s | Ile live'a skrót 'Save the last seconds' wycina z trwającego nagrania. |
| Save the last seconds shortcut | Ctrl+Shift+L | Puste = bez skrótu. |
| Card size | 9:16 vertical, 1080x1920 (TikTok, Reels, Shorts) | Kształt kart do udostępniania i kart animowanych. |
| Show the TikTok safe-zone guide | Off | Zaznacza, gdzie leżą własne przyciski i podpis TikToka, w trybie prezentacji i na podglądach kart. Nigdy w zapisanym pliku. |
| Presentation mode shortcut | Ctrl+Shift+P | Puste = bez skrótu. Esc zawsze wychodzi z trybu prezentacji. |
| Text size in presentation mode | 125 % | Większy tekst lepiej się czyta na telefonie. 100 % to normalny rozmiar. |
| Stamp captures with the brand | On | Dodaje wąski pasek ze zdjęciem hosta, nazwą i Twoją informacją o autorze pod zrzutami ekranu, obrazami paneli i nagraniami tego hosta. _(dla konta)_ |
| Brand colour | #7C6CFF | Kolor jako #RRGGBB. Używany na kartach i w stemplu. _(dla konta)_ |
| Second brand colour | #22D3EE | Kolor jako #RRGGBB. _(dla konta)_ |
| Editor's credit | auto | Na przykład: Edit by @yourname. Pokazywane małym drukiem na kartach i w stemplu. _(dla konta)_ |
| Hashtags for captions | #tiktoklive #live | Dodawane do każdego przygotowanego opisu. _(dla konta)_ |

## TikTok account

| Setting | Default | Uwagi |
|---|---|---|
| Use my sign-in for checks | Off | Pozwala sprawdzaniu i pobieraniu widzieć to, co widzi Twoje konto. Off jest najbezpieczniejsze: TikTok może ograniczać konta używane przez narzędzia. |

## Network

| Setting | Default | Uwagi |
|---|---|---|
| Proxy | auto | Zostaw puste, jeśli VPN obejmuje cały komputer. Wypełnij tylko wtedy, gdy używasz aplikacji proxy. _(restart)_ |
| Browser impersonation | Chrome | Za jaką przeglądarkę aplikacja się podaje, gdy rozmawia z TikTokiem. Chrome działa najlepiej. |
| Pause checks while offline | On | Jeśli TikToka nie można osiągnąć (na przykład VPN jest wyłączony), wstrzymaj sprawdzanie zamiast gromadzić błędy. |
| Offline retry | 20 s | Gdy brak połączenia, jak często sprawdzać, czy TikTok znów jest osiągalny. |

## Storage

| Setting | Default | Uwagi |
|---|---|---|
| Data folder | auto | Główny folder danych aplikacji. Zostaw puste dla standardowego miejsca w Windows. _(restart)_ |
| Downloads folder | auto | Dokąd trafiają zapisane posty i stories. Zostaw puste, aby trzymać je w folderze danych. _(restart)_ |
| Recordings folder | auto | Dokąd trafiają nagrane live'y. Wybierz duży dysk, jeśli dużo nagrywasz. _(restart)_ |
| Chat logs folder | auto | Dokąd trafiają zapisane czaty live'ów. _(restart)_ |
| Keep logs for | 14 days | Stare pliki logów są usuwane po tylu dniach. |
| Keep cache for | 30 days | Pliki tymczasowe (obrazy, podglądy) są czyszczone po tylu dniach. |
| Keep activity for | 365 days | Wpisy w Activity starsze niż to są usuwane. |
| Clean up automatically | Off | Stosuje zasady poniżej samo kilka razy dziennie. Off: nic z poniższego nie jest usuwane, dopóki nie posprzątasz ręcznie. |
| Keep recordings for | 0 days | Nagrania starsze niż to trafiają do Kosza. 0 zachowuje je na zawsze. |
| Most space for recordings | 0 GB | Gdy nagrania zajmują więcej miejsca niż to, najstarsze idą pierwsze. 0 oznacza brak limitu. |
| Keep saved posts for | 0 days | Zapisane posty i stories starsze niż to trafiają do Kosza. 0 zachowuje je na zawsze. |
| Keep chat and gifts of lives for | 0 days | Starsze live'y tracą czat i prezenty, więc znikają z Replay, Search i Insights. 0 zachowuje je na zawsze. |
| Keep clips for | 0 days | Klipy i filmy z najlepszymi momentami starsze niż to trafiają do Kosza. 0 zachowuje je na zawsze. |
| Keep exports for | 0 days | Wyeksportowane pliki starsze niż to trafiają do Kosza. 0 zachowuje je na zawsze. |
| Keep screenshots and app recordings for | 0 days | Zrzuty ekranu, nagrania aplikacji i karty starsze niż to trafiają do Kosza. 0 zachowuje je na zawsze. |
| Keep follower history for | 0 days | Punkty wykresu obserwujących starsze niż to są usuwane. 0 zachowuje całą historię. |
| Keep post view samples for | 0 days | Odczyty wyświetleń postów starsze niż to są usuwane. 0 zachowuje wszystkie. |
| Keep "no longer listed" followers for | 0 days | Osoby, które zniknęły z listy obserwujących, są zapominane po tym czasie. 0 zachowuje je na zawsze. |
| Keep remembered viewers for | 0 days | Widzowie niewidziani w live'ie przez tyle czasu są zapominani. 0 zachowuje ich na zawsze. |

## Updates

| Setting | Default | Uwagi |
|---|---|---|
| Check GitHub for app updates | On | Raz dziennie sprawdza, czy jest nowsza wersja TT HostKit. |
| Install app updates automatically | Off | Instaluje nowe wersje samo. Off: najpierw jesteś pytany. Nigdy nie aktualizuje w trakcie nagrywania. |
| Include pre-releases | Off | Oferuje też wersje testowe, zanim będą skończone. Zostaw wyłączone dla stabilności. |
| Auto-update tools | On | Utrzymuje narzędzia do pobierania w aktualnej wersji. TikTok często się zmienia, więc dzięki temu wszystko działa. |
| Check every | 24 h | Jak często sprawdzać aktualizacje. |
| Update yt-dlp | On | Utrzymuje program do pobierania wideo w aktualnej wersji. |
| Update gallery-dl | On | Utrzymuje program do pobierania zdjęć w aktualnej wersji. |
| Update TikTokLive | Within 7.x only | Utrzymuje narzędzie do czatu live w aktualnej wersji. 'Within 7.x' unika dużych zmian, które mogłyby zepsuć funkcje. |
