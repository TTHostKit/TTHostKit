# Zasady podpisywania kodu

**Status: instalator nie jest jeszcze podpisany dla Windows.** TT HostKit przygotowuje wniosek
do SignPath Foundation o bezpłatne podpisywanie kodu dla projektów open source. Dopóki wniosek nie zostanie przyjęty,
`TTHostKit-Setup.exe` jest niepodpisany, Windows pokazuje ostrzeżenie „Windows protected your PC”, a
każde wydanie publikuje sumy kontrolne SHA-256, żeby można było sprawdzić pobrany plik.

**Kopia z Microsoft Store jest podpisana.** Od wersji 2.2.4 każde wydanie buduje też z tego samego kodu źródłowego pakiet Microsoft Store (MSIX). Store podpisuje ten pakiet, więc kopia zainstalowana ze Store otwiera się bez ostrzeżenia. Instalator na GitHubie się nie zmienił i nadal jest niepodpisany.

Osobno: od wersji 2.2.0 aplikacja sprawdza własne aktualizacje. Lista sum kontrolnych wydania jest
podpisana kluczem należącym do tego projektu, a aplikacja odrzuca aktualizację, której lista nie jest
nim podpisana. To nie jest certyfikat podpisywania kodu dla Windows i nie usuwa ostrzeżenia.
Zobacz [Własny klucz aktualizacji projektu](#the-projects-own-update-key).

Gdy projekt zostanie przyjęty, wydania będą zawierać to oświadczenie:

> Free code signing provided by SignPath.io, certificate by SignPath Foundation

Certyfikat należy do SignPath Foundation, więc Windows pokaże **SignPath Foundation**
jako wydawcę instalatora.

## Co jest podpisywane

Tylko `TTHostKit-Setup.exe`, instalator, zbudowany ze źródeł z
[tthostkit/tthostkit](https://github.com/tthostkit/tthostkit). Zawiera pliki tego projektu
i nic od nikogo innego; pełna lista jest w
[informacjach o składnikach zewnętrznych](https://github.com/tthostkit/tthostkit/blob/main/THIRD-PARTY-NOTICES.md).

## Własny klucz aktualizacji projektu

`SHA256SUMS.txt`, lista sum kontrolnych plików wydania dla Windows, jest podpisywana podczas budowania
kluczem Ed25519. Podpis jest publikowany obok, jako `SHA256SUMS.txt.sig`. Część prywatna
jest sekretem repozytorium GitHub i używa jej tylko build; część publiczna jest w aplikacji
(`tthostkit/update_key.py`). Przed instalacją aktualizacji aplikacja sprawdza podpis na
liście, potem pobrany plik względem listy, a jeśli któreś sprawdzenie zawiedzie, niczego nie instaluje.

Od wersji 2.2.0 lista sum kontrolnych plików dla Mac (`SHA256SUMS-mac-*.txt`) jest podpisywana
w ten sam sposób, a jej podpis leży obok. Nic nie sprawdza tego podpisu za Ciebie: jest dla
każdego, kto chce sprawdzić pobranie dla Mac ręcznie.

Czego to nie obejmuje: instalatora pobranego ręcznie, linii instalacyjnych dla Windows i Mac
(sprawdzają tylko sumę kontrolną) oraz klonu z gita. Nie chroni też przed kimś, kto
przejął samo repozytorium.

## Jak budowane jest wydanie

1. Do repozytorium trafia tag wersji (na przykład `v2.0.4`).
2. GitHub Actions uruchamia [`build-installer.yml`](https://github.com/tthostkit/tthostkit/blob/main/.github/workflows/build-installer.yml)
   na maszynie z Windows hostowanej przez GitHub. Nic nie jest budowane na komputerze osobistym.
3. Build pakuje do zip pliki śledzone przez git i kompiluje instalator. Potem instaluje wynik
   w folderze tymczasowym, uruchamia tam testy aplikacji i odinstalowuje ją.
4. Po przyjęciu wniosku ten sam przebieg wyśle instalator do SignPath. Każde wydanie wymaga ręcznego
   zatwierdzenia prośby o podpis, a SignPath sprawdza, że plik pochodzi z tego buildu
   tego repozytorium.
5. Ten sam przebieg dołącza instalator, zip, ich sumy kontrolne SHA-256, podpis
   tej listy i skrypty instalacyjne do szkicu wydania GitHub dla tagu. Jedyny krok wykonywany przez człowieka to przeczytanie tego szkicu i opublikowanie go;
   żaden plik nie jest ponownie pobierany i wgrywany ręcznie.

## Role w zespole

| Rola | Kto |
|---|---|
| Autorzy zmian i recenzenci | [Właściciele organizacji TTHostKit](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |
| Zatwierdzający | [Właściciele organizacji TTHostKit](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |

Projekt ma jednego opiekuna, KIT ([@kit.surii](https://www.tiktok.com/@kit.surii)), który pisze
kod, przegląda każdy wkład od kogokolwiek innego przed włączeniem i zatwierdza każdą
prośbę o podpis. Każdy z dostępem loguje się wieloskładnikowo na GitHubie i w SignPath.

## Polityka prywatności

TT HostKit nie ma konta ani własnego serwera i nikomu nie wysyła telemetrii, analityki ani
raportów o awariach. To, co zapisuje, zostaje na komputerze użytkownika.

Aby działać, łączy się z poniższymi usługami i z niczym poza nimi:

- **TikTok**, aby sprawdzać dodane konta, odtwarzać i nagrywać live’y oraz czytać czat na żywo.
- **Usługa podpisująca (Euler Stream)**, której używa biblioteka TikTokLive o otwartym kodzie do otwarcia
  połączenia z czatem na żywo. Dostaje nazwę użytkownika live’a, z którym się łączy.
- **GitHub**, domyślnie raz dziennie, aby sprawdzić, czy jest nowsza wersja; można to wyłączyć
  w Settings → Updates. Także indeks pakietów Python (PyPI): gdy aplikacja aktualizuje się sama oraz
  domyślnie raz dziennie, aby utrzymać aktualne narzędzia do pobierania, co można wyłączyć w tym samym miejscu.
- **ntfy.sh**, tylko jeśli użytkownik włączy powiadomienia na telefon. Domyślnie wyłączone.
- **Discord lub Telegram**, tylko jeśli użytkownik ustawi alerty dla zespołu przy użyciu własnego webhooka lub
  bota. Domyślnie wyłączone, a wysyłany jest tylko tekst wybranych alertów.

Aplikacja na telefon, także domyślnie wyłączona, jest serwowana przez komputer użytkownika na urządzenia w jego
własnej sieci i niczego nie wysyła do internetu.

Pełne oświadczenie jest na [stronie prywatności](https://tthostkit.github.io/privacy.html), a
instalator odsyła do niego, zanim cokolwiek zainstaluje.

## Instalacja i usuwanie

Instalator mówi, co doda (skróty i uruchamianie razem z Windows, każde z własnym polem wyboru),
zanim cokolwiek zrobi, nie wymaga praw administratora i rejestruje dezinstalator
w Windows Settings → Apps. Odinstalowanie zachowuje nagrania, dane i ustawienia użytkownika.

## Zgłaszanie problemu

Jeśli uważasz, że plik podpisany dla tego projektu łamie zasady SignPath, napisz na
support@signpath.io. W każdej innej sprawie [otwórz zgłoszenie](https://github.com/tthostkit/tthostkit/issues).
