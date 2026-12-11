"""Eksport statystyk symulatora HLA (set=gra, gra-godziny), dziennik game_events i addytywna migracja."""
import csv
import io
import sqlite3

from app import config, db

from test_api import new_session, vote_new
from test_iter3 import force_matches, roll


def rows(r):
    return list(csv.reader(io.StringIO(r.content.decode("utf-8-sig"))))


def metric(table, section, key, name, subkey=""):
    return next(int(r[4]) if r[4].lstrip("-").isdigit() else r[4]
                for r in table if r[:4] == [section, key, subkey, name])


def test_export_requires_staff_and_bom(client, admin):
    r = admin.get("/api/admin/export-csv?set=gra")
    assert r.status_code == 200 and r.content.startswith(b"\xef\xbb\xbf")
    assert r.headers["content-disposition"] == 'attachment; filename="gra-statystyki.csv"'
    assert rows(r)[0] == ["section", "key", "subkey", "metric", "value"]
    h = admin.get("/api/admin/export-csv?set=gra-godziny")
    assert rows(h)[0] == ["date", "hour", "new_sessions", "stats_registrations", "wins_10", "attempts_logged"]
    client.cookies.clear()
    assert client.get("/api/admin/export-csv?set=gra").status_code == 401


def test_game_export_counts(admin, booth, client, other_clients, monkeypatch):
    force_matches(monkeypatch, [3, 7, 3])
    a, b = other_clients(), other_clients()
    new_session(a, booth)
    new_session(b, booth)
    new_session(client)  # sesja bez prob
    roll(a, booth), roll(a, booth)
    roll(b, booth)
    t = rows(admin.get("/api/admin/export-csv?set=gra"))
    assert metric(t, "uczestnicy", "", "unikalni_uczestnicy") == 3
    assert metric(t, "uczestnicy", "", "zagrali") == 2
    assert metric(t, "uczestnicy", "", "zgloszeni_do_statystyk") == 0
    assert metric(t, "uczestnicy", "", "tylko_zagrali") == 2
    assert metric(t, "wynik_best", "7", "sesje") == 1 and metric(t, "wynik_best", "3", "sesje") == 1
    assert metric(t, "proby", "", "proby_razem") == 3 and metric(t, "proby", "", "proby_z_bonusow") == 0
    assert metric(t, "dzien", config.today(), "gracze") == 2
    assert metric(t, "stoisko", booth, "proby_z_puli") == 3 and metric(t, "stoisko", booth, "gracze_z_puli") == 2
    assert metric(t, "wynik_proby_dziennik", "3", "proby") == 2 and metric(t, "wynik_proby_dziennik", "7", "proby") == 1
    assert any(r[0] == "definicja" and r[1] == "tylko_zagrali" for r in t)


def test_game_export_registered_wins_and_bonus(admin, booth, client, monkeypatch, conn):
    # sesja zgloszona do statystyk (bonus +10) zuzywa najpierw proby dodatkowe
    new_session(client, booth)
    conn.execute("UPDATE game_sessions SET cup_voted=1, bonus_attempts=2, consent_at=?", (config.now_iso(),))
    force_matches(monkeypatch, [4, 4, 4, 4])
    for _ in range(3):
        assert roll(client, booth).status_code == 200
    t = rows(admin.get("/api/admin/export-csv?set=gra"))
    assert metric(t, "uczestnicy", "", "zgloszeni_do_statystyk") == 1
    assert metric(t, "uczestnicy", "", "zgloszeni_i_zagrali") == 1 and metric(t, "uczestnicy", "", "tylko_zagrali") == 0
    assert metric(t, "uczestnicy", "", "zgoda") == 1
    assert metric(t, "proby", "", "proby_razem") == 3 and metric(t, "proby", "", "proby_z_bonusow") == 2
    assert metric(t, "proby", "", "bonus_saldo_niewykorzystane") == 0
    # trafienie 10/10 (nietestowe) i testowe
    from app.gra import logic
    monkeypatch.setattr(logic, "is_win", lambda *a, **k: True)
    monkeypatch.setattr(logic, "roll", lambda *a, **k: (_ for _ in ()).throw(AssertionError))
    conn.execute("UPDATE game_sessions SET bonus_attempts=1")
    assert roll(client, booth).json()["win"] is True
    t = rows(admin.get("/api/admin/export-csv?set=gra"))
    assert metric(t, "trafienia_10", "", "razem") == 1 and metric(t, "wynik_best", "10", "sesje") == 1
    assert metric(t, "stoisko", booth, "trafienia_10") == 1


def test_hours_use_warsaw_time(admin, booth, conn):
    # 2026-07-01 22:30 UTC = 2026-07-02 00:30 w Warszawie (CEST); zima: 23:30 UTC = 00:30 CET
    conn.execute("INSERT INTO game_sessions(session_id,created_at) VALUES('a','2026-07-01T22:30:00Z')")
    conn.execute("INSERT INTO game_sessions(session_id,created_at) VALUES('b','2026-12-01T23:30:00Z')")
    conn.execute("INSERT INTO game_events(ts,booth_id,score) VALUES('2026-07-01T10:05:00Z','c13',5)")
    r = rows(admin.get("/api/admin/export-csv?set=gra-godziny"))
    assert ["2026-07-02", "00", "1", "0", "0", "0"] in r
    assert ["2026-12-02", "00", "1", "0", "0", "0"] in r
    assert ["2026-07-01", "12", "0", "0", "0", "1"] in r
    t = rows(admin.get("/api/admin/export-csv?set=gra"))
    assert metric(t, "godzina", "00", "nowe_sesje") == 2 and metric(t, "godzina", "12", "proby_dziennik") == 1
    assert metric(t, "godzina", "", "dziennik_od", "") == "2026-07-01T10:05:00Z"


def test_game_events_anonymous(booth, client, conn, monkeypatch):
    force_matches(monkeypatch, [6])
    new_session(client, booth)
    roll(client, booth)
    cols = [c["name"] for c in conn.execute("PRAGMA table_info(game_events)")]
    assert cols == ["id", "ts", "booth_id", "score", "is_test"]
    ev = conn.execute("SELECT booth_id, score, is_test FROM game_events").fetchall()
    assert [tuple(e) for e in ev] == [(booth, 6, 0)]


def test_migration_additive_on_existing_db(tmp_path, monkeypatch):
    """Stara baza bez game_events: init_db dodaje tabele i nie rusza istniejacych danych."""
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    db.init_db()
    c = db.connect()
    c.execute("INSERT INTO game_sessions(session_id,created_at,cup_voted,bonus_attempts) VALUES('s','2026-12-10T09:00:00Z',1,7)")
    c.execute("INSERT INTO game_attempts(session_id,date,attempts,best) VALUES('s','2026-12-10',4,8)")
    c.execute("INSERT INTO booth_plays(session_id,booth_id,date,attempts) VALUES('s','zajecia','2026-12-10',4)")
    c.execute("DROP TABLE game_events")
    c.close()
    db.init_db()
    db.init_db()  # idempotentnie
    c = db.connect()
    assert c.execute("SELECT COUNT(*) FROM game_events").fetchone()[0] == 0
    s = c.execute("SELECT cup_voted, bonus_attempts FROM game_sessions WHERE session_id='s'").fetchone()
    assert tuple(s) == (1, 7)
    assert c.execute("SELECT best FROM game_attempts WHERE session_id='s'").fetchone()[0] == 8
    from app.gra import export
    t = export.game_rows(c)
    assert ["uczestnicy", "", "", "zgloszeni_do_statystyk", 1] in t and ["wynik_best", "8", "", "sesje", 1] in t
    c.close()
