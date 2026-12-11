# Dokumentacja techniczna

Opis działania i wdrożenia aplikacji helpers-pwr. Przegląd dla organizatorów jest w [README](../README.md).

Aplikacja na akcję rejestracji dawców szpiku (DKMS) na Politechnice Wrocławskiej: symulator HLA „HLA Match Maker – Sprawdź Parametry”
i towarzyszący konkurs, jednorazowe kody QR (ważne do zeskanowania) pokazywane przez wolontariuszy do zgłoszenia wydziału w statystykach akcji, statystyki ze Wskaźnikiem Zaangażowania oraz wspólny panel personelu.
Reguły wynikają z dwóch regulaminów (do wglądu na `/dokumenty`). Adres docelowy: https://helpers-pwr.rupary.pl.

## Prywatność

**Zapisujemy:**
- stoiska (id, nazwa, budynek, terminy, aktualny genotyp, liczniki), konta personelu: **adresy e-mail wolontariuszy** (z listy wklejonej przez admina) i loginy administratorów, hash hasła, ranga, data ostatniego logowania; infopack (tekst i zdjęcia w `DATA_DIR/infopack`),
- sesje symulatora (losowy identyfikator, liczba prób na dzień, flaga „wygrał”, czas zgody, token i wzór własnego trafienia do odtworzenia certyfikatu),
- dziennik prób symulatora `game_events` (czas UTC, stoisko, wynik 0-10, flaga testu) do statystyk godzinowych. **Bez sesji, IP i urządzenia**: nie da się go powiązać z graczem,
- trafienia 10/10 (Token Losu `HG-XXXX-XXXX`): token, znacznik czasu, wzór, stoisko, numer porządkowy i czas oznaczenia jako wykorzystany. Bez powiązania z sesją (`wins.session_id` jest NULL),
- sesje symulatora (losowy identyfikator w ciasteczku `hp_game`, liczba prób na dzień i stanowisko w `booth_plays`, flaga „wygrał”, czas zgody, dodatkowe próby,
  flaga „wysłał zgłoszenie” `cup_voted`, tymczasowy claim kodu QR na 10 minut, data odebrania bonusu „post”, token i wzór własnego trafienia do odtworzenia certyfikatu),
- zgłoszenia do statystyk (`donors_stats`, dane czysto statystyczne): wydział, kategoria (nowy / zarejestrowany / faktyczny), status (rok studiów 1–5, szkoła doktorska, pracownik), stoisko i znacznik czasu. **Bez powiązania z sesją**, bez urządzenia, bez danych osobowych,
- jednorazowe kody QR zgłoszeń zapisujemy w `cup_qr_codes` (losowy identyfikator, stoisko, kategoria, konto wolontariusza, czasy wygenerowania, zeskanowania i zgłoszenia), bez powiązania z sesją studenta,
- historyczne tabele `registration_codes` i `promo_codes` (z wersji sprzed v3) zostają w starszych bazach, ale nic w nie nie piszemy; czyści je tylko „wipe” w narzędziach testowych,
- dokumenty prawne (treść, wersje), partnerów (nazwa i plik logo w `DATA_DIR/partners`).

**Nie zapisujemy:**
- adresów IP (uvicorn z `--no-access-log`),
- imienia, nazwiska ani ksywki (certyfikaty rysuje przeglądarka), numeru ani daty legitymacji (wolontariusz ją tylko ogląda),
- odcisku urządzenia (fingerprintingu): limit prób opiera się wyłącznie na losowym identyfikatorze sesji w ciasteczku.

## Dokumenty prawne

Treści regulaminów i polityki prywatności są w bazie (`legal_documents`) i edytuje się je w panelu `/login`, sekcja „Regulaminy i dokumenty”, bez deployu.
Markdown jest renderowany na serwerze bez surowego HTML. Pliki w `app/legal/*.md` służą do seedu brakujących dokumentów bazowych oraz do jednorazowego podniesienia
dokumentów w istniejącej bazie do treści v5 (`settings.legal_seed_version`; stara treść trafia do historii wersji jako „system”, wersja +1, więc symulator poprosi o ponowną zgodę;
późniejsze edycje z panelu nie są nadpisywane).
Zmiana tytułu lub treści zwiększa wersję i ustawia datę ostatniej zmiany (tylko serwer), stan sprzed zmiany trafia do historii wersji.
Publicznie: `/dokumenty`, `/dokumenty/{slug}`. Miejsce `{{CONTACT}}` w treści zastępuje `LEGAL_CONTACT` (puste = „[do uzupełnienia]”). `LEGAL_OWNER` już nie istnieje.
Zmiana regulaminu konkursu lub polityki prywatności wymusza ponowną zgodę w symulatorze.

## Role

Jeden panel `/login` dla wszystkich (`/admin` i `/wolontariusz` przekierowują na `/login`); funkcje zależą od rangi konta.
Ranga jest czytana z bazy przy każdym żądaniu, więc degradacja i reset hasła działają od razu.

| Możliwość | Wolontariusz | Koordynator | Admin |
|---|---|---|---|
| Wybór stoiska po zalogowaniu (z potwierdzeniem) | tak | tak | tak |
| Infopack (zwinięty nad panelem) | czyta | czyta | czyta i edytuje |
| Lista zgłoszeń do statystyk, ręczne dodawanie (stoisko, rodzaj; wydział „Inne”), edycja (wydział, rodzaj, status) i usuwanie | nie | tak | tak |
| Kod QR do zgłoszenia (4 kategorie: nowy, zarejestrowany, faktyczny, post) | tylko wybrane stoisko | każde stoisko | każde stoisko |
| Ekran stoiska `/stoisko/{id}` (wymaga zalogowania; bez sesji przekierowanie na `/login?next=...`) | tak | tak | tak |
| Stały link publicznego ekranu `/ekran/{token}` (bez logowania; tworzy i rotuje admin lub koordynator w panelu) | nie | tak | tak |
| Liczniki zgłoszeń | tylko wybrane stoisko | wszystkie stoiska | wszystkie stoiska |
| Zakończenie dnia | zamyka dzień swojego stoiska | zatwierdza, poprawia i cofa zamknięcia | zatwierdza, poprawia i cofa zamknięcia |
| Stoiska: dodawanie, edycja, godziny, link ekranu, zerowanie liczników jednego stoiska | nie | tak | tak |
| Stoiska: usuwanie, zerowanie liczników wszystkich stoisk, stały link do gry Prezentacji | nie | nie | tak |
| Konta: zakładanie pojedynczych kont, reset hasła, usuwanie | nie | tylko konta wolontariuszy | wszystkie konta |
| Konta: lista adresów z Excela, hasło startowe, zmiana rangi | nie | nie | tak |
| Wydziały (liczby studentów i słownik), partnerzy (kolejność strzałkami), ustawienia i terminy | nie | nie | tak |
| Statystyki z filtrem stoisk i okresu, eksport CSV, grafiki podsumowania | nie | tak | tak |
| Trafienia 10/10, weryfikacja Tokenu Losu, dokumenty prawne, podgląd grafik | nie | nie | tak |
| Narzędzia testowe (tylko z `TEST_TOOLS=1`) | nie | nie | tak |
| Statystyki ze Wskaźnikiem Zaangażowania (`/statystyki`; `/puchar` przekierowuje tutaj) | publiczne | publiczne | publiczne |

Wolontariusze logują się adresem e-mail. Admin w sekcji „Konta i rangi” ustawia hasło startowe i wkleja **całą** listę adresów z Excela
(jeden w wierszu): nowe dostają konto, brakujące są usuwane (po potwierdzeniu). Pierwsze logowanie wymusza zmianę hasła; admin może przywrócić startowe.
Starsze konta z pseudonimem działają, dopóki admin ich nie usunie. Pojedyncze konta zakłada się ręcznie w tej samej sekcji: admin dowolnej rangi (administrator, koordynator, wolontariusz), koordynator tylko wolontariuszy.
Rangę konta zmienia tylko admin i dopiero po pierwszym logowaniu (konto z hasłem startowym nie dostanie wyższej rangi).
Koordynator to członek zespołu organizacyjnego: prowadzi przebieg akcji (statystyki, zgłoszenia, zakończenie dnia, stoiska, konta wolontariuszy), bez dostępu do konfiguracji strony.
Admina ani koordynatora nie obowiązują daty stanowisk ani termin zgłoszeń `CUP_DEADLINE` (także dla studenta skanującego jego kod).

**Przed wdrożeniem:** uzupełnij politykę prywatności w panelu o adresy e-mail wolontariuszy (zmiana wymusi ponowną zgodę graczy).

Awaryjne konto: login `admin` + hasło `ADMIN_SECRET` (bez wiersza w bazie, login zastrzeżony;
zmiana `ADMIN_SECRET` wylogowuje). Reset hasła lub usunięcie konta wylogowuje użytkownika. Po 10 błędnych logowaniach w 10 minut
logowanie na dany login jest blokowane na 5 minut (licznik per login, nie per IP, eduroam).

## Limit prób

5 prób na dobę na sesję (ciasteczko `hp_game`) na każdym stoisku (regulamin konkursu §4.2), tabela `booth_plays(session_id, booth_id, date)`; po zmianie doby (Europe/Warsaw) pula wraca.
Dodatkowe próby zużywane są najpierw, przed pulą 5 prób stoiska (pula schodzi dopiero, gdy nie ma dodatkowych prób); nie wygasają o północy: zgłoszenie nowy / zarejestrowany +10, faktyczny +20, „post” +5 (raz dziennie na sesję, także po końcu zbierania zgłoszeń).
Sesja jest tylko w ciasteczku (nagłówek `X-Game-Token` i kopia w `localStorage` zostały usunięte); stare ciasteczka nadal działają. Nie ma już `device_tolerance`.
Dzienny limit, dodatkowe próby (nowy/zarejestrowany, faktyczny, „post”), szansa 10/10 (domyślnie 1 do 300) i rozkład wyników 0-9 edytuje admin w panelu: grupa „Symulator HLA”, sekcja „Szanse i próby”, z historią zmian. Teksty regulaminu konkursu trzeba po zmianie limitu lub bonusów poprawić ręcznie; strony czytają liczby z `GET /api/config` (pole `game`), a w HTML zostają wartości domyślne.

## Stanowisko „Prezentacja” (dawniej „Zajęcia”)

Stoisko `zajecia` (identyfikator bez zmian; `booths.is_lecture=1`, tworzone przy starcie) służy do promocji na wykładach, także przed akcją. Nie ma wolontariusza (kod QR zgłoszenia: 409,
usunięcie: 409), nie ma go w publicznych wykazach, a gra działa na nim bez ograniczenia datami. Prowadzący otwiera na ekranie sali stały link
`/ekran/{token}` (QR co minutę, token QR ok. 2-3 min, przepustka 30 min; bez logowania). Link tworzy admin w panelu (sekcja „Stoiska”,
`POST /api/admin/booths/{id}/screen`); na zwykłych stoiskach ponowne wygenerowanie unieważnia poprzedni. Linki Prezentacji mają adres `/prezentacja/{kod}`; stare `/zajecia/{kod}` i `/ekran/{kod}` nadal działają.

**Stały link do gry** (`/graj?stoisko=zajecia&k=…`, przycisk w wierszu Prezentacji, z pobraniem QR w SVG) prowadzi prosto do symulatora, bez kodu zmienianego co minutę.
Wygenerowanie nowego unieważnia poprzedni. Limit 5 prób na dobę zostaje.

## Eksport statystyk symulatora (CSV)

`GET /api/admin/export-csv?set=gra` (koordynator lub admin; UTF-8 z BOM jak inne eksporty; pobranie w panelu `/login`, sekcja „Statystyki”, przyciski „CSV: symulator HLA” i „CSV: symulator wg godzin”).
Po wdrożeniu zalogowany koordynator/admin pobiera plik przeglądarką z `https://helpers-pwr.rupary.pl/api/admin/export-csv?set=gra` (godziny: `?set=gra-godziny`). Zestawy obejmują całą akcję (filtry dat i stoisk są ignorowane).

`set=gra`: kolumny `section,key,subkey,metric,value`, sekcje: `uczestnicy`, `wynik_best` (0-10), `proby`, `trafienia_10`, `dzien`, `godzina` (godzina lokalna Europe/Warsaw), `wynik_proby_dziennik`, `stoisko`, `stoisko_dzien`, `definicja` (opis każdej metryki w samym pliku).
`set=gra-godziny`: `date,hour,new_sessions,stats_registrations,wins_10,attempts_logged`, wiersz na (data, godzina) z aktywnością.

Definicje i ograniczenia:
- **Unikalni uczestnicy** = liczba sesji (`game_sessions`, ciasteczko `hp_game`). To górna granica osób (drugi telefon lub wyczyszczone ciasteczka = nowa sesja); zawiera sesje testowe admina. Unikalni gracze danego dnia = wiersze `game_attempts` z tej doby.
- **Zgłoszeni do statystyk** = sesje z `cup_voted=1` (kod QR wolontariusza nowy / zarejestrowany / faktyczny zeskanowany i zgłoszenie wysłane, bonus +10/+20). **Tylko zagrali** = zagrali (mają wiersz w `game_attempts`) minus zgłoszeni, którzy zagrali. Rozdzielenie jest **przybliżone**: ta sama osoba zgłoszona na jednym telefonie, a grająca na drugim, liczy się jako „tylko zagrała”; sesja z bonusem „post” (`post_bonus_date`, osobna metryka `bonus_post`) nie jest zgłoszeniem. Dokładniejsza liczba zgłoszeń jest w `donors_stats` (sekcja `uczestnicy`, metryka `zgloszenia_donors_stats` wg kategorii), obejmuje też wpisy ręczne i z zakończenia dnia bez sesji.
- **Wynik best** = maksimum `game_attempts.best` sesji po wszystkich dobach; 10 = trafienie 10/10. Trafienia 10/10 = `wins` bez `is_test`.
- **Użycia bonusów** = próby razem (`game_attempts.attempts`) minus próby z puli stoiska (`booth_plays.attempts`), liczone na dobę (minimum 0). Pole `bonus_attempts` to tylko aktualne saldo (`bonus_saldo_niewykorzystane`). Podział bonusów na kategorie nie jest przechowywany.
- **Godziny**: dane historyczne mają tylko `game_sessions.created_at` (pierwsze wejście sesji), `wins.won_at` i `donors_stats.created_at`; godziny samych prób wcześniej nie były zapisywane (próby mają tylko dobę). Od wdrożenia tabela `game_events` zapisuje każdą próbę (`proby_dziennik`; początek w metryce `dziennik_od`), więc rozkład godzinowy prób jest kompletny dopiero od tej chwili. Wpisy z zakończenia dnia (`closure`) są pominięte w godzinach.
- Migracja jest addytywna: `CREATE TABLE IF NOT EXISTS game_events` przy starcie, bez zmian i usunięć istniejących danych; narzędzia testowe „wipe” czyszczą też `game_events`.

## Konkurs i Token Losu

Wynik 10/10 daje Token Losu na certyfikacie. Zgłoszenia (hasło + certyfikat) idą komentarzem na Facebooku Samorządu (`facebook_url`, domyślnie profil @samorzadpwr).
Komisja w panelu (sekcja „Weryfikacja Tokenu Losu”) sprawdza token (istnieje, wzór i data, nie był użyty) i oznacza go jako wykorzystany (`POST /api/admin/tokens/{token}/submit`, drugi raz 409; `unsubmit` cofa pomyłkę).
Po `CONTEST_DEADLINE` ekran 10/10 pokazuje, że zgłoszenia są zamknięte.

## Statystyki akcji i Wskaźnik Zaangażowania

Puchar Dawcy PWr (konkurs wydziałów) został odwołany. Zostały statystyki: zbierane dane są czysto statystyczne, a adresy API `/api/cup/*` zostały bez zmian.

Wolontariusz po weryfikacji wybiera w panelu `/login` kategorię (nowy dawca, zarejestrowany dawca, faktyczny dawca lub „post / story”), klika „Pokaż kod QR” i pokazuje go osobie na jej telefonie.
Kod (`/potwierdz?t=<id>`) jest **jednorazowy**, nie wygasa z czasem i nie odświeża się: działa do pierwszego zeskanowania. Panel odpytuje `GET /api/volunteer/cup-qr/{id}` i po zeskanowaniu przyciemnia kod (stany: active, scanned, voted, granted, revoked); kolejny kod wymaga ponownego wyboru kategorii. Drugi skan: 410 „Kod został już wykorzystany”. Wystawianie kodów jest zablokowane (409), gdy dziś stanowisko jest poza swoimi datami.
Skan = `POST /api/cup/claim` (kod zużywany dopiero po sprawdzeniu sesji; sesja dostaje claim na 10 minut), potem `POST /api/cup/vote` z wydziałem i statusem (rok 1–5, szkoła doktorska, pracownik). Jedno zgłoszenie na sesję (drugie: 409). Kategoria „post” daje od razu +5 prób (raz dziennie), bez zgłoszenia.
Publiczny ekran `/stoisko/{id}` (kod QR do gry) wymaga zalogowania personelu.
`/statystyki` (`GET /api/stats/live`): wydziały malejąco wg Wskaźnika Zaangażowania `WZ = LD / LS * 100` (API: procent, 3 miejsca po przecinku, połówki w górę; strona i grafika pokazują tę samą wartość jako „na 1000 studentów”, x10), przy równym WZ wg LD; pod liczbami wydziału jest jego WZ (LD = suma trzech kategorii, LS = liczba studentów wpisana przez admina w sekcji „Wydziały”, `GET/PUT /api/admin/students`). Bez progu i bez miejsc. Wydziały bez LS oraz „Inne” nie mają WZ i są na końcu.
WZ całej akcji (`overall`) = suma LD wydziałów z LS / suma ich LS. Grafika social (`GET /api/admin/summary`): 3 wydziały z najwyższym WZ i WZ całej akcji (dla dnia: LD z tej doby / LS oraz WZ łączny).
Po końcu zbierania zgłoszeń (`CUP_DEADLINE`) skan kodu, zgłoszenie i kod QR w panelu zwracają 410 (kategoria „post” działa dalej).

Stoiska w panelu: edycja w formularzu pod wierszem (nazwa, budynek, daty, własne godziny `booths.hours`; puste = wspólne godziny), zerowanie liczników symulatora (próby i trafienia 10/10) jednego stanowiska (`POST /api/admin/booths/{id}/reset-stats`) albo wszystkich (`POST /api/admin/booths/reset-stats`). Zgłoszenia, tokeny trafień i limity prób graczy zostają.

Terminy (czas Europe/Warsaw): `CUP_DEADLINE` (domyślnie 2026-12-11T16:30) i `CONTEST_DEADLINE` (domyślnie 2026-12-13T23:59) można ustawić w `.env`,
a **w panelu admina** (sekcja „Ustawienia”) wpisać nową datę i godzinę dla obu terminów: „Koniec zbierania zgłoszeń do statystyk” i „Koniec przyjmowania zgłoszeń do konkursu HLA”.
Wartość z panelu (`settings.cup_deadline`, `settings.contest_deadline`) ma pierwszeństwo przed `.env`; puste pole przywraca domyślną. Zmiana działa od razu (bez restartu), także w komunikatach i w `/api/config`.
Daty wpisane na stałe w treści regulaminów nie zmieniają się automatycznie.

## Jak powstaje obraz

Push do gałęzi `main` ze zmianami w `app/`, `Dockerfile`, `requirements.txt`, `.dockerignore` lub w workflow uruchamia
`.github/workflows/helpers-pwr.yml`. Najpierw przechodzą testy (`pytest -q`), potem budowany jest obraz
(`linux/amd64` i `linux/arm64`) i wysyłany do GHCR jako `ghcr.io/rochmir/helpers-pwr` z tagami `latest` i `sha-<skrót>`.
Workflow można też odpalić ręcznie (`workflow_dispatch`).

## Jednorazowa konfiguracja GHCR

Wybierz jedno:

- **Pakiet publiczny:** GitHub, Packages, `helpers-pwr`, Package settings, Change visibility, Public. Serwer pobiera obraz bez logowania.
- **Pakiet prywatny:** na serwerze `docker login ghcr.io -u rochmir` i jako hasło token PAT z uprawnieniem `read:packages`.

## Pierwsze wdrożenie

Repozytorium na serwerze nie jest potrzebne, wystarczą `docker-compose.yml` i `.env`.

1. Katalog i pliki (dla prywatnego repozytorium `curl` nie zadziała: skopiuj pliki ręcznie, np. `scp`):
   ```bash
   mkdir -p ~/helpers-pwr && cd ~/helpers-pwr
   curl -fsSLO https://raw.githubusercontent.com/rochmir/helpers-pwr/main/docker-compose.yml
   curl -fsSLO https://raw.githubusercontent.com/rochmir/helpers-pwr/main/.env.example
   cp .env.example .env
   mkdir -p data && sudo chown 10001 data
   ```
2. W `.env` uzupełnij `ADMIN_SECRET` (długi, losowy) i `LEGAL_CONTACT` (kontakt w dokumentach prawnych).
   Opcjonalnie `BOOTSTRAP_BOOTHS=c13:Budynek C-13,w4:Budynek W-4` (`id:Nazwa`; stary format `id:Nazwa:PIN` też działa,
   PIN jest ignorowany) utworzy przy starcie brakujące stoiska; potem usuń tę linię.
3. `docker compose pull && docker compose up -d`: aplikacja nasłuchuje na `127.0.0.1:8010`, dane w `./data`.
4. Cloudflare, tunel:
   Zero Trust → Networks → Tunnels → istniejący tunel → Public Hostname → dodaj `helpers-pwr.rupary.pl`
   → usługa `http://localhost:8010`.
5. Wejdź na `/login` (login `admin`, hasło `ADMIN_SECRET`), w sekcji „Wydziały” **zweryfikuj słownik wydziałów** (seed w `app/seed_dictionary.json` jest tylko
   punktem wyjścia), dodaj stoiska i konta wolontariuszy, wpisz tam też liczby studentów (do Wskaźnika Zaangażowania) i sprawdź link do Facebooka w ustawieniach.

## Aktualizacja

```bash
docker compose pull && docker compose up -d
```

Cofnięcie wersji: w `docker-compose.yml` zmień tag `latest` na wybrany `sha-xxxxxxx` (lista tagów w GitHub, Packages, `helpers-pwr`)
i uruchom `docker compose up -d`.

## Migracja z obecnego wdrożenia

Dziś serwer ma sklonowane repozytorium z `./data` i `.env`. W tym samym katalogu:

1. Podmień `docker-compose.yml` na nowy (z repozytorium, `curl` jak wyżej albo `scp`).
2. `docker compose pull && docker compose up -d`. Dane zostają w `./data`, `.env` bez zmian.
3. Potem resztę plików repozytorium możesz usunąć, zostawiając `data/`, `.env` i `docker-compose.yml`.
4. Stary, zbudowany lokalnie obraz: `docker image rm helpersi-pwr`.

## Test lokalny w Dockerze

Wymagany jest tylko Docker. W katalogu repozytorium:

```bash
./lokalnie.sh          # Windows: .\lokalnie.ps1
```

To samo co `docker compose -f docker-compose.local.yml up --build`. Strona: `http://localhost:8000` (inny port: zmienna `HELPERS_PORT`).
Panel `/login`: login `admin`, hasło `dev`. Ciasteczka bez HTTPS.
Test na telefonie w tej samej sieci Wi-Fi: uruchom z `PUBLIC_URL=http://<adres IP komputera>:8000` (np. `$env:PUBLIC_URL='http://192.168.0.10:8000'; .\lokalnie.ps1`),
bo kody QR kierują na `PUBLIC_URL`. Certyfikaty i kody QR warto sprawdzić na prawdziwym iPhonie i Androidzie. Katalog `app/` jest podpięty tylko do odczytu
z live reloadem: zmiany w HTML, CSS, JS i Pythonie widać po odświeżeniu, bez przebudowy obrazu (statyki bez cache'u,
`DEV_NO_CACHE=1`). Zmiany w `requirements.txt` lub `Dockerfile` wymagają ponownego `up --build`. Dane trafiają do folderu
`data-lokalne/` obok projektu (ignorowany przez git); żeby zacząć od zera, zatrzymaj kontener i usuń ten folder.

## Testy bez Dockera

Linux/macOS:

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/pytest -q
```

Windows:

```powershell
python -m venv .venv; .venv\Scripts\pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest -q
```

Uruchomienie bez Dockera: `ADMIN_SECRET=dev COOKIE_SECURE=0 DATA_DIR=./data .venv/bin/uvicorn app.main:app --reload --port 8000`

Narzędzia testowe admina (`/api/admin/test/*`) działają tylko z `TEST_TOOLS=1` (w testach i w `docker-compose.local.yml` ustawione; na produkcji wyłączone).
(Windows: ustaw te zmienne w `$env:`).
