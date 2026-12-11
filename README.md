# helpers-pwr: panel akcji rejestracji dawców szpiku

Panel dla liderów i wolontariuszy, który pomaga prowadzić studencką akcję rejestracji potencjalnych dawców szpiku.
Wolontariusz ma na telefonie wszystko, czego potrzebuje przy stoisku, a liderzy akcji (administratorzy i koordynatorzy) widzą
na bieżąco, ile osób się zarejestrowało, na którym stoisku i z którego wydziału. Częścią panelu jest moduł atrakcji:
symulator zgodności tkankowej „HLA Match Maker”, który przyciąga ludzi do stoiska i tłumaczy, o co chodzi w doborze dawcy.

Aplikacja powstała na akcję na Politechnice Wrocławskiej, ale nie jest z nią związana na sztywno: wydziały, stoiska,
terminy, regulaminy i partnerów ustawia się w panelu, bez zmian w kodzie.

Adres produkcyjny: https://helpers-pwr.rupary.pl

Zrzuty ekranu w tym pliku pochodzą z danych testowych.

![Panel lidera, sekcja Statystyki: zgłoszenia na żywo z podziałem na stoiska, dni i wydziały](docs/img/panel-admina.png)

## Problem, który rozwiązuje

**Wcześniej:**
- przy stoiskach prowadzono papierowe listy, a wyniki dnia liczono ręcznie,
- liderzy znali wyniki dopiero po zebraniu i podliczeniu kartek,
- nie było żadnych statystyk z podziałem na wydziały, więc nie dało się sprawdzić, gdzie akcja dociera, a gdzie trzeba wzmocnić promocję.

**Teraz:**
- każda rejestracja trafia do systemu w chwili, gdy się wydarzy, przez jednorazowy kod QR,
- statystyki per wydział i per stoisko są dostępne od razu, także publicznie,
- wolontariusz zamyka dzień w dwóch krokach, a lider zatwierdza wynik w panelu,
- dane do raportu i grafiki do mediów społecznościowych są gotowe bez przepisywania.

## Jak wygląda dzień akcji

1. **Przed akcją.** Na wykładach prowadzący wyświetla na projektorze stanowisko „Prezentacja”: kod QR prowadzi do symulatora HLA,
   więc studenci poznają temat, zanim zobaczą stoisko.
2. **Start dnia.** Wolontariusz loguje się na telefonie (adres e-mail i hasło), wybiera stoisko i otwiera ekran stoiska na laptopie,
   monitorze albo tablecie. Ekran pokazuje kod QR do gry, który zmienia się co minutę, i nie wygasza się w trakcie dnia.
   Infopack (najważniejsze informacje i odpowiedzi na typowe pytania) jest pod ręką w tym samym panelu.
3. **Rozmowa przy stoisku.** Osoba skanuje kod z ekranu i gra w symulator. To naturalny początek rozmowy o rejestracji.
4. **Po rejestracji.** Wolontariusz wybiera kategorię: nowy dawca, zarejestrowany dawca, faktyczny dawca albo post / story,
   i pokazuje na telefonie jednorazowy kod QR. Osoba skanuje go, wybiera wydział i status (rok studiów, szkoła doktorska, pracownik)
   i dostaje dodatkowe próby w symulatorze. Kod działa tylko raz; telefon wolontariusza od razu pokazuje, że został wykorzystany.
5. **W trakcie dnia.** Liderzy śledzą statystyki na żywo, poprawiają pojedyncze zgłoszenia i weryfikują Tokeny Losu zwycięzców konkursu.
6. **Koniec dnia.** Wolontariusz klika „Zakończ dzień”, wpisuje, ile pakietów rejestracyjnych zebrał, i potwierdza.
   Lider porównuje tę liczbę z danymi z kodów QR i zatwierdza. Jeśli część osób nie zeskanowała kodu, brakujące rejestracje
   trafiają do statystyk jako wydział „Inne”, więc suma zgadza się z faktyczną liczbą pakietów.
7. **Podsumowanie.** Lider generuje grafikę z wynikami dnia lub całej akcji i eksportuje dane do CSV.

![Widok wolontariusza na telefonie: wybór kategorii zgłoszenia i przycisk pokazania kodu QR](docs/img/widok-stoiska.png)

## Role: kto co robi

| Co można zrobić | Wolontariusz | Koordynator | Administrator |
|---|---|---|---|
| Praca przy stoisku: ekran z kodem QR do gry, kody QR do zgłoszeń, infopack | swoje stoisko | każde stoisko | każde stoisko |
| Zakończenie dnia | wpisuje liczbę pakietów | zatwierdza, poprawia, cofa | zatwierdza, poprawia, cofa |
| Statystyki z filtrem stoisk i okresu, eksport CSV, grafika podsumowania | nie | tak | tak |
| Lista zgłoszeń: dodawanie, edycja, usuwanie | nie | tak | tak |
| Stoiska: dodawanie, edycja, godziny, link ekranu | nie | tak | tak |
| Stoiska: usuwanie | nie | nie | tak |
| Konta | nie | tylko konta wolontariuszy | wszystkie konta i rangi, lista e-maili z Excela |
| Wydziały, infopack (edycja), partnerzy, regulaminy, ustawienia | nie | nie | tak |
| Symulator HLA: trafienia 10/10, weryfikacja Tokenu Losu, szanse i próby | nie | nie | tak |

**Wolontariusz** pracuje przy jednym stoisku: pokazuje kody QR, odpowiada na pytania z pomocą infopacku i zamyka dzień.

**Koordynator** to członek zespołu organizacyjnego, który prowadzi przebieg akcji: pilnuje statystyk, poprawia zgłoszenia,
zatwierdza zakończenia dni, zarządza stoiskami i kontami wolontariuszy. Nie ma dostępu do konfiguracji strony
(dokumenty prawne, partnerzy, ustawienia, wydziały, konkurs, narzędzia testowe), nie usuwa stoisk i nie zmienia rang.

**Administrator** ma pełny dostęp. Zakłada konta, wklejając listę adresów e-mail prosto z Excela; każdy wolontariusz
przy pierwszym logowaniu musi zmienić hasło startowe.

## Panel lidera

Wszyscy logują się w jednym miejscu (`/login`), a panel pokazuje tylko to, do czego dana osoba ma dostęp. Menu ma cztery grupy:

- **Na żywo:** Widok stoiska, Statystyki (z eksportem CSV i grafiką), Zgłoszenia do statystyk, Zakończenie dnia
- **Symulator HLA:** Trafienia 10/10, Weryfikacja Tokenu Losu, Podgląd grafik, Szanse i próby (szansa 10/10, rozkład wyników, limit prób, dodatkowe próby, termin konkursu, link Facebook; z historią zmian)
- **Przygotowanie:** Stoiska, Konta i rangi, Wydziały (liczby studentów i słownik), Infopack, Partnerzy, Regulaminy i dokumenty, Ustawienia
- **Testy:** Narzędzia testowe (tylko w środowisku testowym, `TEST_TOOLS=1`)

Koordynator widzi: Widok stoiska, Statystyki, Zgłoszenia do statystyk, Zakończenie dnia, Stoiska oraz Konta i rangi.

Kluczowa miara akcji to **Wskaźnik Zaangażowania (WZ)**: liczba dawców na 1000 studentów wydziału. Dzięki niemu można porównać
wydziały różnej wielkości. Publiczna strona `/statystyki` pokazuje wydziały uszeregowane według WZ i WZ całej akcji.

![Publiczna strona statystyk: wydziały uszeregowane według Wskaźnika Zaangażowania](docs/img/statystyki.png)

![Panel lidera, sekcja Zakończenie dnia: liczby zgłoszone przez wolontariuszy obok danych z systemu, do zatwierdzenia](docs/img/zakonczenie-dnia.png)

## Moduł atrakcji: symulator HLA

Stoiska często mają „koło fortuny”, które przyciąga ludzi, ale nic nie mówi o temacie akcji. Tu jego miejsce zajmuje
**HLA Match Maker**: symulator, w którym gracz losuje parametry zgodności tkankowej i próbuje trafić w genotyp pacjenta (wynik od 0 do 10).

- **Jako przynęta:** to pierwszy kontakt ze stoiskiem i prosta lekcja tego, czym jest dobór dawcy i dlaczego zgodność 10/10 jest tak rzadka.
- **Jako nagroda:** rejestracja albo post w mediach społecznościowych dają dodatkowe próby, a wynik 10/10 daje Token Losu
  w konkursie. Komisja sprawdza token w panelu i oznacza go jako wykorzystany.

Symulator jest osobnym modułem. Inna uczelnia może go zostawić albo podmienić na własną atrakcję; kody QR zgłoszeń,
statystyki i zakończenie dnia działają niezależnie od niego.

![Symulator HLA na telefonie: ekran startowy z listą stanowisk, gra startuje po zeskanowaniu kodu QR przy stoisku](docs/img/symulator.png)

## Prywatność

Aplikacja zbiera tylko dane statystyczne, nie dane osobowe dawców.

- Zgłoszenie do statystyk to wydział, kategoria, status, stoisko i czas. Nie ma w nim imienia, nazwiska, adresu e-mail ani numeru telefonu.
- Zgłoszenia nie są powiązane z sesją gracza ani z urządzeniem.
- Statystyki godzinowe symulatora (`game_events`: czas, stoisko, wynik) nie zawierają sesji, IP ani urządzenia. Eksport CSV (`set=gra`, `set=gra-godziny`) jest w panelu Statystyki, opis w dokumentacji technicznej.
- Serwer nie zapisuje adresów IP i nie stosuje odcisku urządzenia (fingerprintingu). Limit prób w symulatorze opiera się
  wyłącznie na losowym identyfikatorze w ciasteczku.
- Certyfikaty z imieniem lub ksywką rysuje przeglądarka na telefonie gracza; te dane nie trafiają na serwer.
- Wolontariusz tylko ogląda legitymację, niczego z niej nie zapisuje.

Pełna lista tego, co jest i czego nie jest zapisywane, jest w [dokumentacji technicznej](docs/TECHNICZNE.md#prywatność).

## Jak usprawnia akcję

- Liczby są znane w trakcie dnia, a nie po zebraniu kartek.
- Pierwszy raz widać zaangażowanie poszczególnych wydziałów, w liczbach bezwzględnych i jako WZ.
- Promocję można kierować tam, gdzie zaangażowanie jest najniższe, a stoiska i godziny dopasować do danych z poprzednich dni.
- Wolontariusz nie prowadzi list ani nie liczy ręcznie: pokazuje kod QR i na koniec wpisuje jedną liczbę.
- Zakończenie dnia uzgadnia dane z systemu z faktyczną liczbą pakietów, więc raport dla fundacji jest spójny.
- Nowy wolontariusz dostaje konto w kilka sekund, a infopack ma zawsze w telefonie.
- Raport i posty w mediach społecznościowych powstają z gotowych danych: eksport CSV i grafiki podsumowania.
- Symulator daje ludziom powód, by podejść do stoiska, i od razu uczy, czym jest zgodność HLA.
- Brak danych osobowych dawców upraszcza kwestie RODO.

## Wdrożenie w skrócie

Aplikacja działa w jednym kontenerze Docker (FastAPI i SQLite, dane w katalogu `./data`).

1. Pobierz `docker-compose.yml` i `.env.example`, skopiuj `.env.example` do `.env`.
2. W `.env` ustaw `ADMIN_SECRET` (długie, losowe hasło awaryjnego konta `admin`) i `LEGAL_CONTACT`.
3. `docker compose pull && docker compose up -d`
4. Zaloguj się na `/login`, uzupełnij wydziały i liczby studentów, dodaj stoiska i konta, sprawdź regulaminy i ustawienia.

Test lokalny (wymaga tylko Dockera): `./lokalnie.sh`, na Windows `.\lokalnie.ps1`. Strona działa wtedy pod `http://localhost:8000`.

Szczegóły (konfiguracja, terminy, budowanie obrazu, aktualizacja, testy) są w [docs/TECHNICZNE.md](docs/TECHNICZNE.md).

## Autor

Roch Rupar (GitHub: [rochmir](https://github.com/rochmir)).

Organizatorem akcji jest Samorząd Studencki Politechniki Wrocławskiej wraz z zespołem Helpers' Generation.
Aplikację hostuje KN Solvro (ze względu na wymogi uczelni); koło zapewnia hosting i nie jest współautorem.

To strona studenckiej akcji, a nie oficjalna strona Fundacji DKMS.
