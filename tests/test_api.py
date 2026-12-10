import json
import re
from datetime import timedelta

import pytest

from app import config, db

JSON = {"Content-Type": "application/json"}


def new_session(c, booth=None):
    """Sesja gry; z ``booth`` od razu z przepustką (jak po zeskanowaniu QR)."""
    r = c.post("/api/game/session", json={})
    assert r.status_code == 200
    if booth:
        enter(c, booth)
    return r.json()


def enter(c, booth, t=None, consent=True):
    from app.gra import qrtoken
    return c.post("/api/game/enter", json={"booth_id": booth, "t": t or qrtoken.current(booth), "consent": consent})


def volunteer(other_clients, booth="c13", login="tester", password="tajne-haslo1"):
    v = other_clients()
    r = v.post("/api/auth/login", json={"login": login, "password": password})
    assert r.status_code == 200, r.text
    r = v.post("/api/auth/booth", json={"booth_id": booth})
    assert r.status_code == 200, r.text
    return v


def cup_token(booth, category="nowy"):
    """Jednorazowy kod QR wstawiony prosto do bazy (jak po POST /api/volunteer/cup-qr); zwraca jego id."""
    import secrets
    from app import config, db
    code = secrets.token_urlsafe(16)
    conn = db.connect()
    try:
        conn.execute("INSERT INTO cup_qr_codes(id,booth_id,category,issued_by,created_at) VALUES(?,?,?,?,?)",
                     (code, booth, category, "test-helper", config.now_iso()))
    finally:
        conn.close()
    return code


def claim(c, booth, category="nowy", t=None):
    return c.post("/api/cup/claim", json={"t": t or cup_token(booth, category)})


def vote(c, booth, category="nowy", faculty="W4N", study_year="1"):
    """Skan kodu QR + oddanie głosu; zwraca odpowiedź z /api/cup/vote (asercja na claim)."""
    r = claim(c, booth, category)
    assert r.status_code == 200, r.text
    return c.post("/api/cup/vote", json={"faculty": faculty, "study_year": study_year})


def voter():
    """Nowy, niezależny klient (osobne ciasteczka = osobna sesja gry)."""
    from fastapi.testclient import TestClient
    from app.main import app
    return TestClient(app, base_url="http://testserver")


def vote_new(booth, category="nowy", faculty="W4N", study_year="1"):
    return vote(voter(), booth, category, faculty, study_year)


# --- gra ------------------------------------------------------------------------
def test_session_and_roll(client, booth, other_clients):
    s = new_session(client, booth)
    assert s["attempts_left"] == 5 and s["has_won"] is False and "token" not in s and s["bonus_attempts"] == 0
    r = client.post("/api/game/roll", json={"booth_id": booth})
    assert r.status_code == 200
    d = r.json()
    assert 0 <= d["matches"] <= 9 and d["win"] is False and d["attempts_left"] == 4
    assert len(d["player_genotype"]) == 10 and len(d["booth_genotype"]) == 10
    me = client.get("/api/game/me").json()
    assert me["attempts_left"] == 4 and me["has_won"] is False and me["best_today"] == d["matches"] == d["best_today"]
    st = other_clients().get(f"/api/booth/{booth}/state").json()  # anonimowo
    assert st["rolls_count"] == 1 and st["play_path"] is None


def test_session_reused_without_captcha(client):
    new_session(client)
    token = client.cookies.get("hp_game")
    new_session(client)
    assert client.cookies.get("hp_game") == token


def test_roll_requires_session_and_booth(client, booth):
    assert client.post("/api/game/roll", json={"booth_id": booth}).status_code == 401
    new_session(client, booth)
    assert client.post("/api/game/roll", json={"booth_id": "nope"}).status_code == 404


def test_roll_limit_then_daily_reset(client, booth, monkeypatch):
    new_session(client, booth)
    for i in range(5):
        assert client.post("/api/game/roll", json={"booth_id": booth}).status_code == 200
    r = client.post("/api/game/roll", json={"booth_id": booth})
    assert r.status_code == 429 and r.json()["attempts_left"] == 0 and r.json()["detail"] == "Limit prób na tym stanowisku na dziś wykorzystany. Zagraj na innym stanowisku albo wróć jutro."
    assert client.get(f"/api/booth/{booth}/state").json()["rolls_count"] == 5
    monkeypatch.setattr(config, "today", lambda: "2099-01-01")
    assert client.get("/api/game/me").json()["attempts_left"] == 5
    assert client.post("/api/game/roll", json={"booth_id": booth}).status_code == 200


def test_forced_win(client, booth, monkeypatch):
    from app.gra import logic as game
    monkeypatch.setattr(game, "is_win", lambda rng=None: True)
    new_session(client, booth)
    old = client.get(f"/api/booth/{booth}/state").json()["genotype"]
    d = client.post("/api/game/roll", json={"booth_id": booth}).json()
    assert d["win"] is True and d["matches"] == 10 and d["has_won"] is True
    assert d["player_genotype"] == old == d["booth_genotype"]
    st = client.get(f"/api/booth/{booth}/state").json()
    assert st["matches_count"] == 1 and st["genotype"] != old
    # druga wygrana w tej sesji niemożliwa
    d2 = client.post("/api/game/roll", json={"booth_id": booth}).json()
    assert d2["win"] is False and d2["matches"] <= 9
    assert client.get(f"/api/booth/{booth}/state").json()["matches_count"] == 1
    # inna sesja może wygrać; genotyp w historii jest oznaczony
    conn = db.connect()
    assert conn.execute("SELECT matched_at FROM genotype_history WHERE genotype=?", (old,)).fetchone()[0]
    assert conn.execute("SELECT COUNT(*) FROM genotype_history WHERE booth_id=?", (booth,)).fetchone()[0] == 2
    conn.close()


def test_header_token_ignored(client, booth):
    """Od v3 sesja gry jest wyłącznie w ciasteczku; nagłówek X-Game-Token jest ignorowany."""
    new_session(client, booth)
    token = client.cookies.get("hp_game")
    assert token
    client.cookies.clear()
    assert client.get("/api/game/me").status_code == 401
    assert client.get("/api/game/me", headers={"X-Game-Token": token}).status_code == 401
    assert client.post("/api/game/roll", json={"booth_id": booth}, headers={"X-Game-Token": token}).status_code == 401


# --- wolontariusz ---------------------------------------------------------------
def test_volunteer_auth(booth, other_clients):
    v = other_clients()
    ok = {"login": "tester", "password": "tajne-haslo1"}
    assert v.post("/api/auth/login", json={**ok, "password": "zle-haslo-1"}).status_code == 401
    assert v.post("/api/auth/login", json={**ok, "login": "nikt"}).status_code == 401
    assert v.get("/api/auth/me").status_code == 401
    assert v.get("/api/volunteer/me").status_code == 401
    r = v.post("/api/auth/login", json={**ok, "login": " Tester "})  # login bez rozróżniania wielkości liter
    assert r.status_code == 200 and r.json() == {"login": "tester", "role": "volunteer", "booth": None, "must_change": False}
    assert v.get("/api/auth/me").json() == {"login": "tester", "role": "volunteer", "booth": None, "must_change": False}
    # bez stoiska akcje na stoisku dają 409
    assert v.get("/api/volunteer/me").status_code == 409
    assert v.post("/api/volunteer/cup-qr", json={"category": "nowy"}).status_code == 409
    assert v.post("/api/auth/booth", json={"booth_id": "zzz"}).status_code == 404
    r = v.post("/api/auth/booth", json={"booth_id": "c13"})
    assert r.status_code == 200 and r.json()["booth"] == {"id": "c13", "name": "Budynek C-13"}
    assert v.get("/api/auth/me").json()["booth"] == {"id": "c13", "name": "Budynek C-13"}
    me = v.get("/api/volunteer/me").json()
    assert me["role"] == "volunteer" and me["booth"]["id"] == "c13" and "codes" not in me
    assert (me["registered_nowy"], me["registered_zarejestrowany"], me["registered_faktyczny"]) == (0, 0, 0)
    v.post("/api/auth/logout", json={})
    assert v.get("/api/auth/me").status_code == 401


def test_volunteer_throttle(booth, other_clients):
    v = other_clients()
    bad = {"login": "tester", "password": "zle-haslo-1"}
    for _ in range(10):
        assert v.post("/api/auth/login", json=bad).status_code == 401
    # po 10 błędach nawet dobre hasło jest blokowane (per login)
    assert v.post("/api/auth/login", json={**bad, "password": "tajne-haslo1"}).status_code == 429


def test_summary_counts_bonus_rolls(admin, booth, client, monkeypatch):
    """Rzut z puli dodatkowej też zwiększa rolls w podsumowaniu dnia (limit puli liczy booth_plays osobno)."""
    from app.gra import logic as game
    monkeypatch.setattr(game, "is_win", lambda rng=None: False)
    new_session(client, booth)
    for _ in range(config.DAILY_ATTEMPTS):
        assert client.post("/api/game/roll", json={"booth_id": booth}).status_code == 200
    assert client.post("/api/game/roll", json={"booth_id": booth}).status_code == 429
    conn = db.connect()
    conn.execute("UPDATE game_sessions SET bonus_attempts=2")
    conn.close()
    assert client.post("/api/game/roll", json={"booth_id": booth}).status_code == 200  # z puli dodatkowej
    day = admin.get(f"/api/admin/summary?date={config.today()}").json()["game"]
    assert day["rolls"] == config.DAILY_ATTEMPTS + 1


def test_admin_delete_vote(admin, booth, client, other_clients):
    assert vote(client, booth, "nowy", "W4N", "1").status_code == 200
    conn = db.connect()
    vid = conn.execute("SELECT id FROM donors_stats").fetchone()[0]
    conn.close()
    v = volunteer(other_clients)
    assert v.delete(f"/api/admin/votes/{vid}", headers=JSON).status_code == 403
    assert admin.delete(f"/api/admin/votes/{vid}", headers=JSON).json() == {"ok": True}
    assert admin.delete(f"/api/admin/votes/{vid}", headers=JSON).status_code == 404
    assert admin.get("/api/admin/summary?date=all").json()["registered"] == 0


def test_cup_qr_closed_outside_booth_dates(admin, booth, other_clients):
    v = volunteer(other_clients)
    admin.patch(f"/api/admin/booths/{booth}", json={"date_from": "2020-01-01", "date_to": "2020-01-02"})
    r = v.post("/api/volunteer/cup-qr", json={"category": "nowy"})
    assert r.status_code == 409 and "poza datami" in r.json()["detail"]
    admin.patch(f"/api/admin/booths/{booth}", json={"date_from": "", "date_to": ""})
    assert v.post("/api/volunteer/cup-qr", json={"category": "nowy"}).status_code == 200


def test_throttle_prunes_only_old_keys(monkeypatch):
    from types import SimpleNamespace
    from app import auth
    clock = [0.0]
    monkeypatch.setattr(auth, "time", SimpleNamespace(monotonic=lambda: clock[0]))
    t = auth.Throttle()
    t.fail("stary")
    clock[0] = 1000.0  # „stary” poza oknem WINDOW
    t.fail("swiezy")
    for i in range(1001):  # przekroczenie 1000 kluczy uruchamia przycinanie
        t.fail(f"k{i}")
    assert "swiezy" in t._fails and "stary" not in t._fails


def test_volunteer_permissions(admin, booth, other_clients):
    admin.post("/api/admin/booths", json={"id": "w4", "name": "W-4"})
    v = volunteer(other_clients)
    assert v.post("/api/volunteer/cup-qr", json={"category": "nowy", "booth_id": "w4"}).status_code == 403
    assert v.post("/api/volunteer/cup-qr", json={"category": "nowy"}).status_code == 200
    for path in ("/api/admin/booths", "/api/admin/wins", "/api/admin/settings", "/api/admin/students", "/api/admin/dictionary",
                 "/api/admin/summary", "/api/admin/days", "/api/admin/export-csv", "/api/admin/volunteers"):
        assert v.get(path).status_code == 403, path
    assert v.put("/api/admin/dictionary", json={"faculties": []}).status_code == 403
    # usunięte endpointy tokenów
    assert v.post("/api/volunteer/generate-code", json={}).status_code in (404, 405)
    assert admin.get("/api/admin/codes").status_code in (404, 405)
    # bez logowania
    assert other_clients().get("/api/volunteer/me").status_code == 401


def test_admin_login(client):
    assert client.post("/api/auth/login", json={"login": "admin", "password": "zly"}).status_code == 401
    assert client.get("/api/auth/me").status_code == 401
    r = client.post("/api/auth/login", json={"login": "admin", "password": "test-admin-secret"})
    assert r.json() == {"login": "admin", "role": "admin", "booth": None, "must_change": False}
    assert client.get("/api/auth/me").json() == {"login": "admin", "role": "admin", "booth": None, "must_change": False}
    assert client.get("/api/admin/booths").status_code == 200
    client.post("/api/auth/logout", json={})
    assert client.get("/api/auth/me").status_code == 401
    # stare punkty logowania nie istnieją
    assert client.post("/api/admin/login", json={"secret": "test-admin-secret"}).status_code == 404
    assert client.post("/api/volunteer/auth", json={}).status_code == 404


# --- głosowanie ------------------------------------------------------------------
def test_vote_flow(admin, booth, client):
    r = client.get("/api/dictionary/faculties").json()
    assert {"code": "1", "label": "1. rok"} in r["study_years"]
    d = vote(client, booth, "nowy").json()
    assert d["ok"] is True and d["faculty_name"] == "Wydział Informatyki i Telekomunikacji" and d["booth_name"] == "Budynek C-13"
    assert d["category"] == "nowy" and d["bonus_attempts_granted"] == config.CATEGORY_BONUS["nowy"]
    assert claim(client, booth, "nowy").status_code == 409
    conn = db.connect()
    row = conn.execute("SELECT * FROM donors_stats").fetchone()
    assert (row["faculty"], row["category"], row["study_year"], row["booth_id"]) == ("W4N", "nowy", "1", "c13")
    conn.close()


def test_vote_invalid_dictionary(admin, booth, client):
    assert claim(client, booth).status_code == 200
    assert client.post("/api/cup/vote", json={"faculty": "XX", "study_year": "1"}).status_code == 422
    assert client.post("/api/cup/vote", json={"faculty": "W4N", "study_year": "zly"}).status_code == 422
    assert client.post("/api/cup/vote", json={"faculty": "W4N"}).status_code == 422
    assert client.post("/api/cup/vote", json={"faculty": "W13", "study_year": "dr"}).status_code == 200


def test_donors_stats_privacy(admin, booth, client):
    """Rekord głosu: wydział, kategoria, rok studiów, stoisko, czas; bez sesji, urządzenia, tokenu i legitymacji."""
    vote(client, booth)
    conn = db.connect()
    cols = [r[1] for r in conn.execute("PRAGMA table_info(donors_stats)")]
    assert cols == ["id", "faculty", "created_at", "category", "study_year", "booth_id", "closure"]
    row = conn.execute("SELECT * FROM donors_stats").fetchone()
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", row["created_at"])
    sid_cols = {r[1] for r in conn.execute("PRAGMA table_info(game_sessions)")}
    assert not sid_cols & {"device_key", "device_ext_key"}
    conn.close()


# --- statystyki i admin ---------------------------------------------------------
def seed_regs(admin, client, booth):
    for fac in ("W4N", "W4N", "W4N", "W13", "W3"):
        assert vote_new(booth, "nowy", fac).status_code == 200


def test_csv_export_zestawienie(admin, booth, client):
    """Zestawienie wydział × kategoria × status: COUNT(*) w długim formacie, nazwa wydziału i etykieta statusu."""
    seed_regs(admin, client, booth)
    r = admin.get("/api/admin/export-csv?set=zestawienie")
    assert r.headers["content-disposition"] == 'attachment; filename="statystyki-zestawienie.csv"'
    lines = r.content.decode("utf-8-sig").splitlines()
    assert lines[0] == "faculty,faculty_name,category,study_year,status_label,count"
    assert len(lines) == 4 and lines[1].startswith("W13,") and lines[1].endswith(",nowy,1,1. rok,1")
    assert lines[3].startswith("W4N,") and lines[3].endswith(",nowy,1,1. rok,3")


def test_live_stats(admin, booth, client):
    seed_regs(admin, client, booth)
    new_session(client, booth)
    client.post("/api/game/roll", json={"booth_id": booth})
    s = client.get("/api/stats/live").json()
    assert s["total"] == 5
    assert len(s["faculties"]) == 15
    # Wskaźnik Zaangażowania (LS z seedu): W13 1/641 = 0.156, W3 1/1490 = 0.067, W4N 3/4576 = 0.066; potem WZ 0
    # w kolejności słownika, „Inne” (bez WZ) na końcu
    codes = [f["code"] for f in s["faculties"]]
    assert codes[:5] == ["W13", "W3", "W4N", "W1", "W2"] and codes[-1] == "INNE"
    assert [f["wz"] for f in s["faculties"][:3]] == [0.156, 0.067, 0.066] and s["faculties"][-1]["wz"] is None
    assert {f["code"]: f["count"] for f in s["faculties"] if f["count"]} == {"W4N": 3, "W13": 1, "W3": 1}
    assert all(set(f) == {"code", "name", "count", "nowy", "zarejestrowany", "faktyczny", "students", "wz"}
               for f in s["faculties"])
    # całość: 5 / suma LS 14 wydziałów z seedu (20893) * 100 = 0.024
    assert s["overall"] == {"registered": 5, "students": 20893, "wz": 0.024}
    assert "Sprawozdanie Rektora" in s["students_source"]
    assert (s["total_nowy"], s["total_zarejestrowany"], s["total_faktyczny"]) == (5, 0, 0)
    assert s["booths"] == [{"id": "c13", "name": "Budynek C-13", "registered": 5, "nowy": 5, "zarejestrowany": 0,
                            "faktyczny": 0, "matches_count": 0, "rolls_count": 1}]
    assert s["game"] == {"rolls": 1, "matches": 0, "players": 6}


def test_admin_summary_day_vs_all(admin, booth, client, monkeypatch):
    conn = db.connect()
    seed_regs(admin, client, booth)
    conn.execute("UPDATE donors_stats SET created_at='2020-01-01T12:00:00Z' WHERE id<=2")
    today = config.today()
    d = admin.get(f"/api/admin/summary?date={today}").json()
    assert d["scope"] == "day" and d["date"] == today and d["registered"] == 3 and d["registered_total"] == 5
    # top wg WZ doby (LS z seedu): W13 1/641, W3 1/1490, W4N 1/4576
    assert [(f["code"], f["count"]) for f in d["top"]] == [("W13", 1), ("W3", 1), ("W4N", 1)]
    assert not {"battle", "cup", "podium"} & set(d)
    assert d["wz"] == 0.014 and d["wz_total"] == 0.024  # 3 / 20893 i 5 / 20893
    a = admin.get("/api/admin/summary?date=all").json()
    assert a["scope"] == "all" and a["registered"] == 5 and a["top"][0]["code"] == "W13"
    assert [f["code"] for f in a["top"]] == ["W13", "W3", "W4N"] and a["top"][2]["count"] == 3
    assert a["wz"] == a["wz_total"] == 0.024
    old = admin.get("/api/admin/summary?date=2020-01-01").json()
    assert old["registered"] == 2 and old["game"] == {"players": 0, "rolls": 0, "matches": 0}
    assert admin.get("/api/admin/summary?date=zle").status_code == 422
    days = admin.get("/api/admin/days").json()
    assert today in days and "2020-01-01" in days and days == sorted(days, reverse=True)
    conn.close()


def test_admin_summary_game_by_day(admin, booth, client, monkeypatch):
    from app.gra import logic as game
    monkeypatch.setattr(game, "is_win", lambda rng=None: True)
    new_session(client, booth)
    client.post("/api/game/roll", json={"booth_id": booth})
    day = admin.get(f"/api/admin/summary?date={config.today()}").json()["game"]
    assert day == {"players": 1, "rolls": 1, "matches": 1}
    assert admin.get("/api/admin/summary?date=all").json()["game"] == {"players": 1, "rolls": 1, "matches": 1}
    assert admin.get("/api/admin/summary?date=2001-01-01").json()["game"]["matches"] == 0


def test_csv_export(admin, booth, client):
    seed_regs(admin, client, booth)
    r = admin.get("/api/admin/export-csv")
    assert r.headers["content-type"].startswith("text/csv")
    assert r.content.startswith(b"\xef\xbb\xbf")
    lines = r.content.decode("utf-8-sig").splitlines()
    assert lines[0] == "id,faculty,category,study_year,booth_id,created_at"
    assert len(lines) == 6 and lines[1].startswith("1,W4N,nowy,1,c13,20")
    assert "device_hash" not in r.text
    r = admin.get("/api/admin/export-csv?set=stoiska")
    lines = r.content.decode("utf-8-sig").splitlines()
    assert lines[0] == "booth_id,category,date,count" and lines[1] == f"c13,nowy,{config.today()},5"


def test_dictionary_put(admin, booth, client):
    d = admin.get("/api/admin/dictionary").json()
    assert "_note" in d and len(d["faculties"]) == 15 and d["faculties"][-1] == {"code": "INNE", "name": "Inne"}
    assert all(set(f) == {"code", "name"} for f in d["faculties"])
    pub = client.get("/api/dictionary/faculties").json()
    assert set(pub) == {"faculties", "study_years"}
    facs = d["faculties"]
    bad = [
        [],
        [{"code": "A", "name": ""}],
        [{"code": "A", "name": "a"}, {"code": "A", "name": "b"}],
        [{"code": "A B", "name": "a"}],
    ]
    for b in bad:
        assert admin.put("/api/admin/dictionary", json={"faculties": b}).status_code == 422, b
    assert admin.put("/api/admin/dictionary", json={"nope": 1}).status_code == 422
    # usunięcie wydziału z rejestracjami -> 409, bez rejestracji -> OK
    assert vote(client, booth, "nowy", "W4N").status_code == 200
    without_w4 = [f for f in facs if f["code"] != "W4N"]
    r = admin.put("/api/admin/dictionary", json={"faculties": without_w4})
    assert r.status_code == 409 and "W4N" in r.json()["detail"]
    without_w1 = [f for f in facs if f["code"] != "W1"]
    assert admin.put("/api/admin/dictionary", json={"faculties": without_w1}).status_code == 200
    assert len(client.get("/api/dictionary/faculties").json()["faculties"]) == 14
    assert admin.get("/api/admin/dictionary").json()["_note"]


def test_booth_admin_crud(admin, booth):
    assert admin.post("/api/admin/booths", json={"id": "c13", "name": "x"}).status_code == 409
    assert admin.post("/api/admin/booths", json={"id": "C 1", "name": "x"}).status_code == 422
    assert admin.post("/api/admin/booths", json={"id": "z1", "name": " "}).status_code == 422
    row = admin.get("/api/admin/booths").json()[0]
    assert row["id"] == "c13" and set(row) == {"id", "name", "current_genotype", "genotype_updated_at",
                                               "matches_count", "rolls_count", "registered",
                                               "building", "date_from", "date_to", "hours", "is_lecture", "has_screen"}
    g = admin.post("/api/admin/booths/c13/reset-genotype", json={}).json()["genotype"]
    assert g != row["current_genotype"] and len(g) == 10
    vote_new("c13")
    assert admin.get("/api/admin/booths").json()[0]["registered"] == 1
    assert admin.delete("/api/admin/booths/c13", headers=JSON).status_code == 409
    admin.post("/api/admin/booths", json={"id": "tmp", "name": "T"})
    assert admin.delete("/api/admin/booths/tmp", headers=JSON).status_code == 200
    assert admin.delete("/api/admin/booths/tmp", headers=JSON).status_code == 404



def test_booth_reset_stats(admin, booth, client, other_clients):
    """Zerowanie liczników symulatora (próby, trafienia) jednego stanowiska albo wszystkich, także Zajęć;
    zgłoszenia do statystyk zostają."""
    vote_new("c13")
    conn = db.connect()
    conn.execute("UPDATE booths SET rolls_count=7, matches_count=2")
    conn.close()
    assert admin.post("/api/admin/booths/nie-ma/reset-stats", json={}).status_code == 404
    assert other_clients().post("/api/admin/booths/c13/reset-stats", json={}).status_code == 401
    assert admin.post("/api/admin/booths/c13/reset-stats", json={}).json() == {"ok": True}
    rows = {r["id"]: r for r in admin.get("/api/admin/booths").json()}
    assert (rows["c13"]["rolls_count"], rows["c13"]["matches_count"], rows["c13"]["registered"]) == (0, 0, 1)
    assert (rows["zajecia"]["rolls_count"], rows["zajecia"]["matches_count"]) == (7, 2)
    assert other_clients().post("/api/admin/booths/reset-stats", json={}).status_code == 401
    assert admin.post("/api/admin/booths/reset-stats", json={}).json() == {"ok": True, "booths": 2}
    rows = admin.get("/api/admin/booths").json()
    assert all(r["rolls_count"] == 0 and r["matches_count"] == 0 for r in rows) and len(rows) == 2
    assert client.get("/api/stats/live").json()["total"] == 1

# --- ogólne ---------------------------------------------------------------------
def test_json_content_type_required(client, booth):
    r = client.post("/api/game/session", content="{}", headers={"Content-Type": "text/plain"})
    assert r.status_code == 415
    r = client.post("/api/game/session", data={"a": "b"})
    assert r.status_code == 415
    assert client.get("/api/config").status_code == 200


def test_headers(client):
    r = client.get("/api/config")
    assert r.headers["cache-control"] == "no-store, no-cache, must-revalidate"
    assert r.headers["pragma"] == "no-cache"
    assert "cloudflare" not in r.headers["content-security-policy"]
    assert "script-src 'self';" in r.headers["content-security-policy"]
    assert r.headers["x-content-type-options"] == "nosniff" and r.headers["referrer-policy"] == "same-origin"
    d = r.json()
    assert "turnstile_site_key" not in d and d["public_url"] == "https://helpers-pwr.rupary.pl"
    assert d["facebook_url"] == "https://www.facebook.com/samorzadpwr"  # domyślny profil Samorządu z seedu
    assert d["legal_updated_at"].endswith("Z") and d["cup_deadline"] == "2026-12-11T15:30:00Z"
    assert d["contest_deadline"] == "2026-12-13T22:59:00Z"
    h = client.get("/healthz")
    assert h.json() == {"ok": True} and "content-security-policy" in h.headers and h.headers["cache-control"] == "no-cache"


def test_versioned_static_dev_no_cache(client, monkeypatch):
    from app.main import VERSIONED_PREFIX
    monkeypatch.setenv("DEV_NO_CACHE", "1")
    css = client.get(VERSIONED_PREFIX + "style.css")
    assert css.status_code == 200 and css.headers["cache-control"] == "no-cache"


def test_versioned_static(client):
    from app.main import VERSIONED_PREFIX
    page = client.get("/")
    assert page.headers["cache-control"] == "no-cache"
    assert f'href="{VERSIONED_PREFIX}style.css"' in page.text and 'href="/static/style.css"' not in page.text
    css = client.get(VERSIONED_PREFIX + "style.css")
    assert css.status_code == 200 and "immutable" in css.headers["cache-control"]


def test_qr(client):
    r = client.get("/api/qr.svg", params={"path": "/graj?stoisko=c13"})
    assert r.status_code == 200 and r.headers["content-type"] == "image/svg+xml" and b"<svg" in r.content
    assert client.get("/api/qr.svg", params={"path": "graj"}).status_code == 400
    assert client.get("/api/qr.svg", params={"path": "//evil.com"}).status_code == 400
    assert client.get("/api/qr.svg", params={"path": "/" + "a" * 200}).status_code == 400


def test_pages(client):
    from app.main import STATIC_DIR
    if not (STATIC_DIR / "stoisko.html").exists():
        pytest.skip("brak app/static")
    anon = client.get("/stoisko/c13", follow_redirects=False)
    assert anon.status_code == 303 and anon.headers["location"] == "/login?next=%2Fstoisko%2Fc13"
    assert client.get("/stoisko/Bad!").status_code == 404
    client.post("/api/auth/login", json={"login": "admin", "password": "test-admin-secret"})
    assert client.get("/stoisko/c13").status_code == 200
    for url in ("/", "/graj", "/potwierdz", "/statystyki", "/login", "/dokumenty", "/dokumenty/regulamin-konkursu"):
        assert client.get(url).status_code == 200, url
    for old in ("/bitwa", "/puchar"):  # Puchar odwołany: WZ wydziałów jest na /statystyki
        r = client.get(old, follow_redirects=False)
        assert r.status_code == 301 and r.headers["location"] == "/statystyki", old


def test_bootstrap_booths(client, monkeypatch):
    # stary format id:nazwa:pin (pin ignorowany), nowy id:nazwa, wpis bez nazwy pomijany
    monkeypatch.setenv("BOOTSTRAP_BOOTHS", "c13:Budynek C-13:123456, w4:Budynek W-4:654321,c14:Budynek C-14,zle")
    db.bootstrap_booths()
    db.bootstrap_booths()
    c = db.connect()
    assert [r["id"] for r in c.execute("SELECT id FROM booths ORDER BY id")] == ["c13", "c14", "w4", "zajecia"]
    assert c.execute("SELECT name FROM booths WHERE id='c14'").fetchone()[0] == "Budynek C-14"
    assert c.execute("SELECT name FROM booths WHERE id='c13'").fetchone()[0] == "Budynek C-13"
    c.close()


def test_admin_volunteer_me_without_booth(admin, booth):
    r = admin.get("/api/volunteer/me")
    assert r.status_code == 200 and r.json()["booth"] is None and r.json()["role"] == "admin"
    r = admin.get("/api/volunteer/me?booth_id=c13")
    assert r.json()["booth"]["id"] == "c13"


def test_admin_list_votes(admin, booth, other_clients):
    vote_new(booth, faculty="W4N")
    vote_new(booth, faculty="W13")
    r = admin.get("/api/admin/votes?limit=1").json()
    assert r["total"] == 2 and [v["faculty"] for v in r["votes"]] == ["W13"] and r["votes"][0]["booth_name"] == "Budynek C-13"
    assert volunteer(other_clients).get("/api/admin/votes").status_code == 403


def _first_vote(client, booth):
    assert vote(client, booth, "nowy", "W4N", "1").status_code == 200
    conn = db.connect()
    row = conn.execute("SELECT id FROM donors_stats").fetchone()
    conn.close()
    return row["id"]


def test_admin_patch_vote(admin, booth, client, other_clients):
    vid = _first_vote(client, booth)
    conn = db.connect()
    before = tuple(conn.execute("SELECT created_at, booth_id FROM donors_stats WHERE id=?", (vid,)).fetchone())
    bonus = conn.execute("SELECT bonus_attempts FROM game_sessions").fetchone()[0]
    conn.close()
    body = {"faculty": "W13", "category": "faktyczny", "study_year": "dr"}
    assert admin.patch(f"/api/admin/votes/{vid}", json=body, headers=JSON).json() == {"ok": True}
    conn = db.connect()
    row = conn.execute("SELECT faculty, category, study_year, created_at, booth_id FROM donors_stats WHERE id=?",
                       (vid,)).fetchone()
    assert tuple(row) == ("W13", "faktyczny", "dr") + before
    assert conn.execute("SELECT bonus_attempts FROM game_sessions").fetchone()[0] == bonus
    conn.close()
    v = admin.get("/api/admin/votes?limit=1").json()["votes"][0]
    assert (v["faculty"], v["category"], v["study_year"], v["status_label"]) == ("W13", "faktyczny", "dr", "Szkoła doktorska")


@pytest.mark.parametrize("field,value", [("faculty", "ZZZ"), ("study_year", "x"), ("category", "post")])
def test_admin_patch_vote_invalid(admin, booth, client, field, value):
    vid = _first_vote(client, booth)
    body = {"faculty": "W13", "category": "zarejestrowany", "study_year": "2"} | {field: value}
    assert admin.patch(f"/api/admin/votes/{vid}", json=body, headers=JSON).status_code == 422
    assert admin.patch(f"/api/admin/votes/{vid}", json={"faculty": "W13"}, headers=JSON).status_code == 422
    v = admin.get("/api/admin/votes?limit=1").json()["votes"][0]
    assert (v["faculty"], v["category"], v["study_year"]) == ("W4N", "nowy", "1")


def test_admin_patch_vote_404_and_roles(admin, booth, client, other_clients):
    vid = _first_vote(client, booth)
    body = {"faculty": "W13", "category": "nowy", "study_year": "1"}
    assert admin.patch("/api/admin/votes/999999", json=body, headers=JSON).status_code == 404
    assert volunteer(other_clients).patch(f"/api/admin/votes/{vid}", json=body, headers=JSON).status_code == 403
    assert other_clients().patch(f"/api/admin/votes/{vid}", json=body, headers=JSON).status_code == 401


def test_admin_add_vote(admin, booth, client, other_clients):
    conn = db.connect()
    booth_id = conn.execute("SELECT id FROM booths").fetchone()[0]
    conn.close()
    body = {"booth_id": booth_id, "category": "nowy"}
    assert admin.post("/api/admin/votes", json=body, headers=JSON).json() == {"ok": True}
    v = admin.get("/api/admin/votes").json()["votes"][0]
    assert (v["faculty"], v["study_year"], v["category"]) == ("INNE", "inny", "nowy")
    # edycja rodzaju przy niezmienionym statusie „inny”
    edit = {"faculty": "INNE", "category": "faktyczny", "study_year": "inny"}
    assert admin.patch(f"/api/admin/votes/{v['id']}", json=edit, headers=JSON).status_code == 200
    for bad in ({"booth_id": "nie-ma"}, {"category": "post"}):
        assert admin.post("/api/admin/votes", json=body | bad, headers=JSON).status_code == 422
    assert volunteer(other_clients).post("/api/admin/votes", json=body, headers=JSON).status_code == 403


def test_admin_summary_new_counts(admin, booth, client, other_clients):
    assert vote(client, booth, "nowy", "W4N", "1").status_code == 200
    assert vote_new(booth, "nowy", "W4N", "2").status_code == 200
    assert vote_new(booth, "zarejestrowany", "W4N", "1").status_code == 200
    s = admin.get(f"/api/admin/summary?date={config.today()}").json()
    assert (s["registered"], s["new"], s["new_total"], s["registered_total"]) == (3, 2, 2, 3)
    conn = db.connect()  # jeden „nowy” sprzed dnia: w dniu 1, w całej akcji nadal liczy się
    conn.execute("UPDATE donors_stats SET created_at='2020-01-01T10:00:00Z' WHERE id=(SELECT MIN(id) FROM donors_stats)")
    conn.close()
    s = admin.get(f"/api/admin/summary?date={config.today()}").json()
    assert (s["new"], s["new_total"]) == (1, 2)
    a = admin.get("/api/admin/summary?date=all").json()
    assert (a["new"], a["new_total"], a["registered"]) == (2, 2, 3)
