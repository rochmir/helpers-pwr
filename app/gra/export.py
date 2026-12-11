"""Eksport statystyk symulatora HLA do CSV (tylko odczyt; nic nie zmienia w bazie).

Dane historyczne mają tylko ``game_sessions.created_at`` / ``won_at``, ``wins.won_at`` oraz dzienne liczniki
(``game_attempts``, ``booth_plays``). Godzinowy rozkład prób powstaje dopiero od wdrożenia ``game_events``."""
from __future__ import annotations

import sqlite3
from collections import Counter, defaultdict
from datetime import datetime, timezone

from .. import config

HEADER = ["section", "key", "subkey", "metric", "value"]
HOURS_HEADER = ["date", "hour", "new_sessions", "stats_registrations", "wins_10", "attempts_logged"]

DEFINITIONS = {
    "unikalni_uczestnicy": "Liczba sesji gry (game_sessions). Sesja = losowe ciasteczko przegladarki; ta sama osoba na drugim telefonie lub po wyczyszczeniu ciasteczek liczy sie ponownie, wiec to gorna granica osob. Zawiera tez sesje testowe admina.",
    "zagrali": "Sesje z co najmniej jednym wierszem w game_attempts, czyli z przynajmniej jedna proba.",
    "tylko_zagrali": "Zagrali i NIE zgloszeni do statystyk (cup_voted=0). Przyblizenie: osoba zgloszona na innym telefonie liczy sie tu jako 'tylko zagrala'.",
    "zgloszeni_do_statystyk": "Sesje z cup_voted=1: kod QR wolontariusza (nowy / zarejestrowany / faktyczny) zeskanowany i zgloszenie wyslane (bonus +10/+20 prob). Dokladny znacznik, ale tylko dla zgloszen zlozonych przez ta sesje.",
    "zgloszeni_i_zagrali": "Zgloszeni do statystyk, ktorzy tez zagrali.",
    "zgloszeni_bez_gry": "Zgloszeni do statystyk, ktorzy nie wykonali zadnej proby.",
    "bonus_post": "Sesje, ktore kiedykolwiek odebraly bonus za post/story (post_bonus_date nie jest puste). To NIE jest zgloszenie do statystyk.",
    "zgoda": "Sesje ze zlozona zgoda na regulamin (consent_at nie jest puste).",
    "zgloszenia_donors_stats": "Wszystkie wiersze donors_stats wg kategorii. Moze byc wiecej niz zgloszeni_do_statystyk: wlicza zgloszenia dodane recznie przez koordynatora i z zakonczenia dnia, ktore nie maja sesji.",
    "wynik_best": "Rozklad najlepszego wyniku sesji (max z game_attempts.best po wszystkich dniach), 0-10, tylko sesje z probami. 10 = trafienie calego genotypu.",
    "wynik_proby_dziennik": "Rozklad wyniku pojedynczych prob z game_events (tylko od wdrozenia dziennika; patrz dziennik_od).",
    "trafienia_10": "Trafienia 10/10 z tabeli wins bez is_test; 'testowe' to trafienia z narzedzi testowych admina.",
    "proby_razem": "Suma game_attempts.attempts (kazda proba, takze z puli dodatkowej).",
    "proby_z_puli_stoiska": "Suma booth_plays.attempts (proby z dziennej puli 5 na stoisko).",
    "proby_z_bonusow": "Proby razem minus proby z puli stoiska (liczone na dobe, minimum 0); to zuzyte proby dodatkowe. Pole sesji bonus_attempts to tylko aktualne saldo, nie historia.",
    "bonus_saldo_niewykorzystane": "Suma bonus_attempts: przyznane, ale jeszcze niewykorzystane proby dodatkowe.",
    "dzien": "Dane na dobe w Europe/Warsaw: gracze (unikalne sesje z probami tego dnia), proby, proby_z_bonusow, nowe_sesje (wg created_at), trafienia_10, zgloszenia_donors_stats (bez wpisow z zakonczenia dnia).",
    "godzina": "Rozklad po godzinie lokalnej (Europe/Warsaw), wszystkie dni razem: nowe_sesje = godzina pierwszego wejscia sesji (created_at), trafienia_10 = wins.won_at, zgloszenia_donors_stats = czas zgloszenia (bez zakonczenia dnia), proby_dziennik = tylko od dziennika game_events. Godziny SAMYCH prob sprzed dziennika nie istnieja.",
    "stoisko": "Na stoisko: gracze_z_puli (unikalne sesje z probami z puli), proby_z_puli, trafienia_10, licznik_rolls/licznik_matches (booths.*; admin moze je wyzerowac), proby_dziennik. Proby z puli dodatkowej nie maja przypisanego stoiska w danych historycznych.",
    "stoisko_dzien": "Z booth_plays: gracze (sesje) i proby z puli stoiska na dobe.",
    "dziennik_od": "Czas UTC pierwszego wpisu w game_events; wczesniejsze proby nie maja godzin.",
}


def hour_of(iso_ts: str) -> tuple[str, str]:
    """(data, godzina HH) czasu lokalnego Europe/Warsaw dla znacznika UTC ``%Y-%m-%dT%H:%M:%SZ``."""
    dt = datetime.strptime(iso_ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).astimezone(config.TZ)
    return dt.date().isoformat(), f"{dt.hour:02d}"


def _one(conn: sqlite3.Connection, sql: str, args: tuple = ()) -> int:
    return conn.execute(sql, args).fetchone()[0] or 0


def game_rows(conn: sqlite3.Connection) -> list[list]:
    rows: list[list] = []

    def add(section, key, subkey, metric, value):
        rows.append([section, key, subkey, metric, value])

    sessions = _one(conn, "SELECT COUNT(*) FROM game_sessions")
    played = _one(conn, "SELECT COUNT(*) FROM game_sessions WHERE session_id IN (SELECT session_id FROM game_attempts)")
    reg = _one(conn, "SELECT COUNT(*) FROM game_sessions WHERE cup_voted=1")
    reg_played = _one(conn, "SELECT COUNT(*) FROM game_sessions WHERE cup_voted=1 "
                            "AND session_id IN (SELECT session_id FROM game_attempts)")
    for metric, value in (
            ("unikalni_uczestnicy", sessions), ("zagrali", played), ("tylko_zagrali", played - reg_played),
            ("zgloszeni_do_statystyk", reg), ("zgloszeni_i_zagrali", reg_played), ("zgloszeni_bez_gry", reg - reg_played),
            ("bonus_post", _one(conn, "SELECT COUNT(*) FROM game_sessions WHERE post_bonus_date IS NOT NULL")),
            ("zgoda", _one(conn, "SELECT COUNT(*) FROM game_sessions WHERE consent_at IS NOT NULL"))):
        add("uczestnicy", "", "", metric, value)
    for r in conn.execute("SELECT category, COUNT(*) n FROM donors_stats GROUP BY category ORDER BY category"):
        add("uczestnicy", r["category"], "", "zgloszenia_donors_stats", r["n"])

    best = Counter(r[0] for r in conn.execute("SELECT MAX(best) FROM game_attempts GROUP BY session_id"))
    for score in range(11):
        add("wynik_best", str(score), "", "sesje", best.get(score, 0))

    ga_day = {r["date"]: (r["players"], r["att"]) for r in conn.execute(
        "SELECT date, COUNT(*) players, SUM(attempts) att FROM game_attempts GROUP BY date")}
    bp_day = {r["date"]: r["att"] for r in conn.execute("SELECT date, SUM(attempts) att FROM booth_plays GROUP BY date")}
    add("proby", "", "", "proby_razem", sum(a for _, a in ga_day.values()))
    add("proby", "", "", "proby_z_puli_stoiska", sum(bp_day.values()))
    add("proby", "", "", "proby_z_bonusow", sum(max(0, a - bp_day.get(d, 0)) for d, (_, a) in ga_day.items()))
    add("proby", "", "", "bonus_saldo_niewykorzystane", _one(conn, "SELECT SUM(bonus_attempts) FROM game_sessions"))

    wins = [r for r in conn.execute("SELECT booth_id, won_at, is_test FROM wins")]
    add("trafienia_10", "", "", "razem", sum(1 for w in wins if not w["is_test"]))
    add("trafienia_10", "", "", "testowe", sum(1 for w in wins if w["is_test"]))

    # doby
    days: dict[str, Counter] = defaultdict(Counter)
    for d, (players, att) in ga_day.items():
        days[d]["gracze"], days[d]["proby"] = players, att
        days[d]["proby_z_bonusow"] = max(0, att - bp_day.get(d, 0))
    for r in conn.execute("SELECT created_at FROM game_sessions"):
        days[config.warsaw_date(r[0])]["nowe_sesje"] += 1
    for w in wins:
        if not w["is_test"]:
            days[config.warsaw_date(w["won_at"])]["trafienia_10"] += 1
    for r in conn.execute("SELECT created_at FROM donors_stats WHERE closure IS NULL"):
        days[config.warsaw_date(r[0])]["zgloszenia_donors_stats"] += 1
    for d in sorted(days):
        for metric in ("gracze", "proby", "proby_z_bonusow", "nowe_sesje", "trafienia_10", "zgloszenia_donors_stats"):
            add("dzien", d, "", metric, days[d][metric])

    # godziny lokalne (wszystkie dni razem)
    hours: dict[str, Counter] = {f"{h:02d}": Counter() for h in range(24)}
    for date_hour, metric in _hourly_events(conn):
        hours[date_hour[1]][metric] += 1
    for h in sorted(hours):
        for metric in ("nowe_sesje", "trafienia_10", "zgloszenia_donors_stats", "proby_dziennik"):
            add("godzina", h, "", metric, hours[h][metric])
    first = conn.execute("SELECT MIN(ts) FROM game_events").fetchone()[0]
    add("godzina", "", "", "dziennik_od", first or "")
    ev_scores = Counter(r[0] for r in conn.execute("SELECT score FROM game_events WHERE is_test=0"))
    for score in range(11):
        add("wynik_proby_dziennik", str(score), "", "proby", ev_scores.get(score, 0))

    # stoiska
    ev_booth = {r["booth_id"]: r["n"] for r in conn.execute("SELECT booth_id, COUNT(*) n FROM game_events GROUP BY booth_id")}
    win_booth = Counter(w["booth_id"] for w in wins if not w["is_test"])
    pool = {r["booth_id"]: r for r in conn.execute(
        "SELECT booth_id, COUNT(DISTINCT session_id) players, SUM(attempts) att FROM booth_plays GROUP BY booth_id")}
    for b in conn.execute("SELECT id, name, rolls_count, matches_count FROM booths ORDER BY id"):
        i = b["id"]
        for metric, value in (("nazwa", b["name"]), ("gracze_z_puli", pool[i]["players"] if i in pool else 0),
                              ("proby_z_puli", pool[i]["att"] if i in pool else 0), ("trafienia_10", win_booth[i]),
                              ("licznik_rolls", b["rolls_count"]), ("licznik_matches", b["matches_count"]),
                              ("proby_dziennik", ev_booth.get(i, 0))):
            add("stoisko", i, "", metric, value)
    for r in conn.execute("SELECT booth_id, date, COUNT(DISTINCT session_id) players, SUM(attempts) att FROM booth_plays "
                          "GROUP BY booth_id, date ORDER BY booth_id, date"):
        add("stoisko_dzien", r["booth_id"], r["date"], "gracze", r["players"])
        add("stoisko_dzien", r["booth_id"], r["date"], "proby_z_puli", r["att"])

    for metric, text in DEFINITIONS.items():
        add("definicja", metric, "", "", text)
    return rows


def _hourly_events(conn: sqlite3.Connection):
    """((data, godzina), metryka) dla każdego zdarzenia z czasem."""
    for r in conn.execute("SELECT created_at FROM game_sessions"):
        yield hour_of(r[0]), "nowe_sesje"
    for r in conn.execute("SELECT won_at FROM wins WHERE is_test=0"):
        yield hour_of(r[0]), "trafienia_10"
    for r in conn.execute("SELECT created_at FROM donors_stats WHERE closure IS NULL"):
        yield hour_of(r[0]), "zgloszenia_donors_stats"
    for r in conn.execute("SELECT ts FROM game_events WHERE is_test=0"):
        yield hour_of(r[0]), "proby_dziennik"


def hours_rows(conn: sqlite3.Connection) -> list[list]:
    """Wiersz na (data, godzina lokalna) z niezerową aktywnością."""
    names = {"nowe_sesje": "new_sessions", "zgloszenia_donors_stats": "stats_registrations",
             "trafienia_10": "wins_10", "proby_dziennik": "attempts_logged"}
    cells: dict[tuple[str, str], Counter] = defaultdict(Counter)
    for key, metric in _hourly_events(conn):
        cells[key][names[metric]] += 1
    return [[d, h, *(cells[(d, h)][c] for c in HOURS_HEADER[2:])] for d, h in sorted(cells)]
