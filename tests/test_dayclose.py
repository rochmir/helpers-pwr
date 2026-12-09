"""Zakończenie dnia (wolontariusz + zatwierdzenie admina) i statystyki admina z filtrem stoisk i okresu."""
from test_api import volunteer


def add(admin, booth="c13", n=1, category="nowy"):
    for _ in range(n):
        assert admin.post("/api/admin/votes", json={"booth_id": booth, "category": category}).status_code == 200


def count(admin, booth="c13"):
    return admin.get("/api/admin/stats?booths=" + booth).json()["categories"]["nowy"]


def test_closure_publishes_only_after_approval(admin, booth, other_clients):
    add(admin, n=3)
    v = volunteer(other_clients)
    r = v.post("/api/volunteer/close-day", json={"count": 5}).json()
    assert (r["system"], r["reported"], r["status"]) == (3, 5, "pending")
    assert count(admin) == 3  # niezatwierdzone nie wchodzi do statystyk
    row = admin.get("/api/admin/closures").json()[0]
    assert (row["status"], row["system"], row["reported"]) == ("pending", 3, 5)
    ra = admin.post(f"/api/admin/closures/c13/{row['date']}/approve", json={}); assert ra.json().get("added") == 2, ra.text
    assert count(admin) == 5
    # admin poprawia liczbę na zatwierdzonym: przelicza od razu, nie dubluje
    admin.put(f"/api/admin/closures/c13/{row['date']}", json={"count": 4})
    assert count(admin) == 4
    admin.put(f"/api/admin/closures/c13/{row['date']}", json={"count": 2})  # mniej niż w systemie: nic nie ubywa
    assert count(admin) == 3
    # wolontariusz zamyka ponownie: zatwierdzenie cofnięte, dopisane znikają
    admin.put(f"/api/admin/closures/c13/{row['date']}", json={"count": 6})
    assert count(admin) == 6
    assert v.post("/api/volunteer/close-day", json={"count": 3}).json()["status"] == "pending"
    assert count(admin) == 3
    assert admin.request("DELETE", f"/api/admin/closures/c13/{row['date']}", json={}).status_code == 200
    assert admin.get("/api/admin/closures").json()[0]["status"] == "missing"


def test_missing_closure_and_permissions(admin, booth, other_clients):
    add(admin, n=1)
    assert admin.get("/api/admin/closures").json()[0]["status"] == "missing"
    v = volunteer(other_clients)
    assert v.get("/api/admin/closures").status_code == 403
    assert v.get("/api/admin/stats").status_code == 403
    assert v.post("/api/volunteer/close-day", json={"count": -1}).status_code == 422


def test_stats_filters(admin, booth):
    admin.post("/api/admin/booths", json={"id": "b2", "name": "B2"})
    add(admin, "c13", 2)
    add(admin, "b2", 1, "faktyczny")
    s = admin.get("/api/admin/stats").json()
    assert s["categories"]["total"] == 3 and sum(s["hours"]) == 3 and len(s["days"]) == 1
    s = admin.get("/api/admin/stats?booths=b2").json()
    assert s["categories"]["faktyczny"] == 1 and [b["id"] for b in s["booths"]] == ["b2"]
    assert admin.get("/api/admin/stats?date_from=2000-01-01&date_to=2000-01-02").json()["categories"]["total"] == 0
    assert admin.get("/api/admin/stats?date_from=2000-01-03&date_to=2000-01-02").status_code == 422
    assert admin.get("/api/admin/summary?date=all&booths=c13").json()["new"] == 2
    assert b"c13" in admin.get("/api/admin/export-csv?booths=c13").content
    assert b"b2" not in admin.get("/api/admin/export-csv?booths=c13").content


def test_coordinator_role(admin, booth, other_clients):
    r = admin.post("/api/admin/volunteers", json={"login": "koord", "password": "tajne-haslo2", "role": "coordinator"})
    assert r.status_code == 201
    c = other_clients()
    assert c.post("/api/auth/login", json={"login": "koord", "password": "tajne-haslo2"}).json()["role"] == "coordinator"
    add(admin, n=2)
    assert c.get("/api/admin/stats").status_code == 200
    assert c.get("/api/admin/closures").status_code == 200
    assert c.get("/api/admin/votes").status_code == 200
    # nie administruje stroną
    for path in ("/api/admin/dictionary", "/api/admin/settings", "/api/admin/students", "/api/admin/wins"):
        assert c.get(path).status_code == 403, path
    assert c.request("DELETE", "/api/admin/booths/c13", json={}).status_code == 403
    assert c.post("/api/admin/booths/reset-stats", json={}).status_code == 403
    # konta: tylko wolontariusze
    assert c.post("/api/admin/volunteers", json={"login": "wolo2", "role": "volunteer"}).status_code == 201
    assert c.post("/api/admin/volunteers", json={"login": "koord2", "role": "admin"}).status_code == 403
    assert c.patch("/api/admin/volunteers/wolo2", json={"role": "admin"}).status_code == 403
    assert c.post("/api/admin/volunteers/koord/reset-password", json={}).status_code == 403
    assert c.request("DELETE", "/api/admin/volunteers/koord", json={}).status_code == 403
    # widok stoiska jak admin: wybiera dowolne stoisko, zamyka dzień
    assert c.get("/api/volunteer/me?booth_id=c13").json()["booth"]["id"] == "c13"
    assert c.post("/api/volunteer/close-day", json={"count": 4, "booth_id": "c13"}).json()["status"] == "pending"
    d = c.get("/api/admin/closures").json()[0]["date"]
    assert c.post(f"/api/admin/closures/c13/{d}/approve", json={}).json()["added"] == 2


def test_migration_allows_coordinator_role(tmp_path, monkeypatch):
    import sqlite3
    from app import config, db
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    raw = sqlite3.connect(config.db_path())
    raw.execute("CREATE TABLE volunteers(login TEXT PRIMARY KEY, password_hash TEXT NOT NULL, created_at TEXT NOT NULL, "
                "role TEXT NOT NULL DEFAULT 'volunteer' CHECK(role IN ('volunteer','admin')))")
    raw.execute("INSERT INTO volunteers VALUES('stary','h','2026-01-01T00:00:00Z','admin')")
    raw.commit()
    raw.close()
    for _ in range(2):  # idempotentnie
        db.init_db()
    conn = db.connect()
    conn.execute("INSERT INTO volunteers(login,password_hash,created_at,role) VALUES('k','h','x','coordinator')")
    assert conn.execute("SELECT role FROM volunteers WHERE login='stary'").fetchone()[0] == "admin"
