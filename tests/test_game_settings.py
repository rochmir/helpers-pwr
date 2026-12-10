"""Parametry gry edytowane przez admina: /api/admin/game-settings, historia zmian, wpływ na grę i bonusy."""
from app import config
from app.gra import logic as game

from test_api import claim, new_session, vote

URL = "/api/admin/game-settings"
DEFAULT_WEIGHTS = [1, 3, 6, 12, 17, 21, 17, 12, 6, 5]


def body(**over):
    out = {"win_one_in": 300, "match_weights": list(DEFAULT_WEIGHTS), "daily_attempts": 5,
           "bonus": dict(config.CATEGORY_BONUS), "contest_deadline": "", "facebook_url": "https://www.facebook.com/samorzadpwr"}
    out.update(over)
    return out


def roll(c, booth):
    return c.post("/api/game/roll", json={"booth_id": booth})


def test_defaults(admin):
    d = admin.get(URL).json()
    assert d["win_one_in"] == game.WIN_ONE_IN == 300
    assert d["match_weights"] == DEFAULT_WEIGHTS and d["daily_attempts"] == 5 and d["bonus"] == config.CATEGORY_BONUS
    assert d["defaults"] == {"win_one_in": 300, "match_weights": DEFAULT_WEIGHTS, "daily_attempts": 5,
                             "bonus": config.CATEGORY_BONUS}
    assert set(d["contest_deadline"]) == {"value", "default", "custom"} and d["contest_deadline"]["custom"] is False
    assert d["facebook_url"] == "https://www.facebook.com/samorzadpwr" and d["history"] == []


def test_put_round_trip_and_public_config(admin, client):
    w = [0, 0, 0, 0, 0, 50, 50, 0, 0, 0]
    bonus = {"nowy": 3, "zarejestrowany": 4, "faktyczny": 7, "post": 0}
    r = admin.put(URL, json=body(win_one_in=1000, match_weights=w, daily_attempts=8, bonus=bonus,
                                 contest_deadline="2026-12-20T18:00", facebook_url=" https://facebook.com/x "))
    assert r.status_code == 200, r.text
    d = r.json()
    assert (d["win_one_in"], d["match_weights"], d["daily_attempts"], d["bonus"]) == (1000, w, 8, bonus)
    assert d["contest_deadline"]["value"] == "2026-12-20T18:00" and d["contest_deadline"]["custom"] is True
    assert d["facebook_url"] == "https://facebook.com/x"
    assert admin.get(URL).json()["match_weights"] == w
    cfg = client.get("/api/config").json()
    assert cfg["game"] == {"win_one_in": 1000, "daily_attempts": 8, "bonus": bonus}
    assert cfg["facebook_url"] == "https://facebook.com/x" and cfg["contest_deadline"].startswith("2026-12-20T17:00")
    # constants in code stay untouched
    assert config.CATEGORY_BONUS == {"nowy": 10, "zarejestrowany": 10, "faktyczny": 20, "post": 5}
    assert config.DAILY_ATTEMPTS == 5 and game.WIN_ONE_IN == 300


def test_validation(admin):
    bad = [
        body(match_weights=[10] * 9 + [11]),                # suma 101
        body(match_weights=[10] * 9),                       # 9 wag
        body(match_weights=[10] * 11),                      # 11 wag
        body(match_weights=[-1, 5] + [12] * 8),               # ujemna waga (suma 100)
        body(win_one_in=0),
        body(win_one_in=1_000_001),
        body(daily_attempts=0),
        body(daily_attempts=101),
        body(bonus={"nowy": 1, "zarejestrowany": 1, "faktyczny": 1}),
        body(bonus={**config.CATEGORY_BONUS, "inne": 1}),
        body(bonus={**config.CATEGORY_BONUS, "post": 101}),
        body(contest_deadline="jutro"),
        body(facebook_url="http://fb.com/x"),
    ]
    for b in bad:
        r = admin.put(URL, json=b)
        assert r.status_code == 422, b
        assert r.json()["detail"]
    missing = body()
    del missing["facebook_url"]
    assert admin.put(URL, json=missing).status_code == 422
    assert admin.get(URL).json()["history"] == []


def test_access(admin, booth, other_clients):
    assert admin.post("/api/admin/volunteers", json={"login": "koord", "password": "tajne-haslo2",
                                                     "role": "coordinator"}).status_code == 201
    k = other_clients()
    assert k.post("/api/auth/login", json={"login": "koord", "password": "tajne-haslo2"}).status_code == 200
    assert k.get(URL).status_code == 403 and k.put(URL, json=body()).status_code == 403
    v = other_clients()
    assert v.post("/api/auth/login", json={"login": "tester", "password": "tajne-haslo1"}).status_code == 200
    assert v.get(URL).status_code == 403 and v.put(URL, json=body()).status_code == 403
    anon = other_clients()
    assert anon.get(URL).status_code == 401 and anon.put(URL, json=body()).status_code == 401


def test_history(admin):
    admin.put(URL, json=body())  # bez zmian: bez wpisu
    assert admin.get(URL).json()["history"] == []
    admin.put(URL, json=body(win_one_in=50))
    d = admin.put(URL, json=body(win_one_in=50, daily_attempts=7)).json()
    h = d["history"]
    assert len(h) == 2 and all(e["login"] == "admin" and e["at"] for e in h)
    assert h[0]["changes"] == {"daily_attempts": [5, 7]}   # najnowsze pierwsze, tylko zmienione pola
    assert h[1]["changes"] == {"win_one_in": [300, 50]}


def test_win_one_in_1_makes_real_roll_a_win(admin, booth, other_clients):
    admin.put(URL, json=body(win_one_in=1))
    p = other_clients()
    new_session(p, booth)
    d = roll(p, booth).json()
    assert d["win"] is True and d["matches"] == 10 and d["won_token"]


def test_daily_attempts_limit(admin, booth, other_clients):
    admin.put(URL, json=body(daily_attempts=2))
    p = other_clients()
    assert new_session(p, booth)["attempts_left"] == 2
    assert p.get("/api/game/me").json()["attempts_left"] == 2
    assert roll(p, booth).status_code == 200
    assert roll(p, booth).json()["attempts_left"] == 0
    assert roll(p, booth).status_code == 429


def test_bonus_change_affects_vote_and_post(admin, booth, other_clients):
    admin.put(URL, json=body(bonus={"nowy": 3, "zarejestrowany": 10, "faktyczny": 20, "post": 2}))
    p = other_clients()
    new_session(p)
    r = claim(p, booth, "nowy")
    assert r.json()["bonus"] == 3
    assert p.get("/api/cup/me").json()["claim"]["bonus"] == 3
    d = p.post("/api/cup/vote", json={"faculty": "W4N", "study_year": "1"}).json()
    assert d["bonus_attempts_granted"] == 3
    assert claim(p, booth, "post").json()["bonus_attempts_granted"] == 2
    assert p.get("/api/game/me").json()["bonus_attempts"] == 5
    assert vote(other_clients(), booth, "faktyczny").json()["bonus_attempts_granted"] == 20


def test_settings_put_keeps_fields_not_sent(admin):
    admin.put(URL, json=body(contest_deadline="2026-12-20T18:00", facebook_url="https://facebook.com/x"))
    s = admin.put("/api/admin/settings", json={"cup_deadline": "2026-12-11T15:00"}).json()
    assert s["cup_deadline"]["value"] == "2026-12-11T15:00"
    assert s["facebook_url"] == "https://facebook.com/x" and s["contest_deadline"]["value"] == "2026-12-20T18:00"
    # pola wysłane jawnie nadal się zapisują (także reset do domyślnego)
    s = admin.put("/api/admin/settings", json={"facebook_url": "", "contest_deadline": None}).json()
    assert s["facebook_url"] == "" and s["contest_deadline"]["custom"] is False
