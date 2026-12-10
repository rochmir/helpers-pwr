"""Konta z listy e-maili, wymuszona zmiana hasła, wyjątki admina i stały link do gry."""
from datetime import timedelta

from fastapi.testclient import TestClient

from app import config
from app.main import app
from app.akcja.routes.accounts import parse_emails

DEFAULT, OWN = "Startowe-1234", "Wlasne-haslo-9"
A, B = "ala@student.pwr.edu.pl", "ola@student.pwr.edu.pl"


def sync(admin, text, apply=True):
    return admin.put("/api/admin/volunteer-emails", json={"text": text, "apply": apply})


def setup_list(admin, text=f"{A}\n{B}\n"):
    assert admin.put("/api/admin/default-password", json={"password": DEFAULT}).status_code == 200
    assert sync(admin, text).status_code == 200


def login(c, name, password):
    return c.post("/api/auth/login", json={"login": name, "password": password})


def test_parse_excel_paste():
    good, bad = parse_emails("﻿E-mail\r\n Ala@X.pl \r\n\r\nala@x.pl\r\nola@x.pl\tjan@x.pl\r\nzly@\r\na/b@x.pl")
    assert good == ["ala@x.pl", "ola@x.pl", "jan@x.pl"] and bad == ["zly@", "a/b@x.pl"]


def test_sync_preview_apply_and_remove(admin, client):
    assert sync(admin, A).status_code == 409  # bez hasła startowego
    setup_list(admin)
    preview = sync(admin, A, apply=False).json()
    assert preview["remove"] == [B] and any(v["login"] == B for v in admin.get("/api/admin/volunteers").json())
    assert sync(admin, "nic tu nie ma").status_code == 422  # pusta lista nie kasuje kont
    with TestClient(app) as v:
        assert login(v, B, DEFAULT).status_code == 200
        assert sync(admin, A).json()["remove"] == [B]
        assert v.get("/api/auth/me").status_code == 401


def test_forced_change_and_restore(admin, client):
    setup_list(admin)
    with TestClient(app) as v:
        assert login(v, "nie@ma.pl", DEFAULT).status_code == 401
        assert login(v, A.upper(), DEFAULT).json()["must_change"] is True
        assert v.get("/api/volunteer/me").status_code == 403  # blokada po stronie serwera
        assert v.post("/api/auth/booth", json={"booth_id": "c13"}).status_code == 403
        assert v.get("/api/infopack").status_code == 403
        assert v.post("/api/auth/password", json={"new": DEFAULT}).status_code == 422
        assert v.post("/api/auth/password", json={"new": OWN}).status_code == 200
        assert v.get("/api/auth/me").json()["must_change"] is False
        assert v.post("/api/auth/password", json={"current": "zle", "new": "Inne-haslo-77"}).status_code == 403
        # zmiana hasła startowego nie rusza kont z własnym hasłem
        assert admin.put("/api/admin/default-password", json={"password": "Nowe-startowe-5"}).json()["updated_accounts"] == 1
        assert v.get("/api/auth/me").status_code == 200
        assert admin.post(f"/api/admin/volunteers/{A}/default-password", json={}).status_code == 200
        assert v.get("/api/auth/me").status_code == 401
        assert login(v, A, "Nowe-startowe-5").json()["must_change"] is True


def test_admin_ignores_time_limits(admin, booth, client, monkeypatch):
    assert admin.patch(f"/api/admin/booths/{booth}", json={"date_to": "2020-01-01"}).status_code == 200
    monkeypatch.setattr(config, "cup_deadline", lambda: config.now() - timedelta(days=1))
    r = admin.post("/api/volunteer/cup-qr", json={"category": "nowy", "booth_id": booth})
    assert r.status_code == 200
    with TestClient(app) as student:
        assert student.post("/api/cup/claim", json={"t": r.json()["id"]}).status_code == 200
        assert student.get("/api/cup/me").json()["cup_closed"] is False
        faculty = student.get("/api/dictionary/faculties").json()
        vote = student.post("/api/cup/vote", json={"faculty": faculty["faculties"][0]["code"],
                                                   "study_year": faculty["study_years"][0]["code"]})
        assert vote.status_code == 200


def test_permanent_game_link(admin, booth, client):
    assert admin.get("/api/admin/presentation-play-link").json()["url"] is None
    key = admin.post("/api/admin/presentation-play-link", json={}).json()["url"].split("&k=")[1]
    with TestClient(app) as p:
        p.post("/api/game/session", json={})
        enter = lambda bid, k: p.post("/api/game/enter", json={"booth_id": bid, "k": k, "consent": True}).status_code
        assert enter("zajecia", key) == 200
        assert enter(booth, key) == 403  # tylko Prezentacja
        assert enter("zajecia", "zly") == 403
        admin.post("/api/admin/presentation-play-link", json={})
        assert enter("zajecia", key) == 403  # po wymianie stary nie działa


def test_old_and_new_presentation_urls(admin, client):
    url = admin.get("/api/admin/booths/zajecia/screen").json()["url"]
    code = url.rsplit("/", 1)[1]
    for prefix in ("ekran", "zajecia", "prezentacja"):
        r = client.get(f"/{prefix}/{code}")
        assert r.status_code == 200 and r.headers["referrer-policy"] == "no-referrer"


def test_start_password_never_opens_admin_and_typo_keeps_accounts(admin, client):
    setup_list(admin)
    assert admin.patch(f"/api/admin/volunteers/{A}", json={"role": "admin"}).status_code == 409
    assert sync(admin, f"{A}\nola.student.pwr.edu.pl").status_code == 422  # literówka nie kasuje konta
    with TestClient(app) as v:
        login(v, A, DEFAULT)
        v.post("/api/auth/password", json={"new": OWN})
    assert admin.patch(f"/api/admin/volunteers/{A}", json={"role": "admin"}).status_code == 200
    assert admin.post(f"/api/admin/volunteers/{A}/default-password", json={}).status_code == 409
