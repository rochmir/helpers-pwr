"""Panel admina gry: liczniki i genotypy stanowisk, linki ekranów i gry Prezentacji, trafienia i weryfikacja Tokenu Losu,
parametry gry."""
from __future__ import annotations

import json
import re
import secrets
import sqlite3

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from ... import admin_settings, auth, config, db
from .. import db as gra_db, settings as gra_settings

router = APIRouter(prefix="/api/admin")


# --- stanowiska: liczniki, genotyp, ekrany ----------------------------------------
@router.post("/booths/reset-stats")
def reset_all_stats(_: dict = Depends(auth.require_admin), conn: sqlite3.Connection = Depends(db.get_db)):
    """Zeruje liczniki symulatora (próby, trafienia 10/10) wszystkich stanowisk, także Zajęć. Zgłoszenia do statystyk,
    historia genotypów, tokeny trafień i dzienne limity prób graczy zostają."""
    with db.tx(conn):
        n = conn.execute("UPDATE booths SET rolls_count=0, matches_count=0").rowcount
    return {"ok": True, "booths": n}


@router.post("/booths/{booth_id}/reset-stats")
def reset_stats(booth_id: str, _: dict = Depends(auth.require_coordinator), conn: sqlite3.Connection = Depends(db.get_db)):
    """Zeruje liczniki symulatora jednego stanowiska (jak ``/booths/reset-stats``)."""
    with db.tx(conn):
        if conn.execute("UPDATE booths SET rolls_count=0, matches_count=0 WHERE id=?", (booth_id,)).rowcount == 0:
            raise HTTPException(404, "Nie ma takiego stoiska.")
    return {"ok": True}


@router.post("/booths/{booth_id}/reset-genotype")
def reset_genotype(booth_id: str, _: dict = Depends(auth.require_coordinator), conn: sqlite3.Connection = Depends(db.get_db)):
    with db.tx(conn):
        if conn.execute("SELECT 1 FROM booths WHERE id=?", (booth_id,)).fetchone() is None:
            raise HTTPException(404, "Nie ma takiego stoiska.")
        ts = config.now_iso()
        g = db.fresh_genotype(conn)
        conn.execute("UPDATE booths SET current_genotype=?, genotype_updated_at=? WHERE id=?", (g, ts, booth_id))
        conn.execute("INSERT INTO genotype_history(genotype,booth_id,created_at) VALUES(?,?,?)", (g, booth_id, ts))
    return {"genotype": g}


def _screen_view(booth_id: str, token: str | None) -> dict:
    prefix = "prezentacja" if booth_id == db.LECTURE_BOOTH_ID else "ekran"
    return {"url": f"{config.public_url()}/{prefix}/{token}" if token else None}


@router.get("/booths/{booth_id}/screen")
def get_booth_screen(booth_id: str, _: dict = Depends(auth.require_coordinator), conn: sqlite3.Connection = Depends(db.get_db)):
    """Stały link do ekranu stoiska (albo null, gdy ekran wyłączony)."""
    row = conn.execute("SELECT screen_token FROM booths WHERE id=?", (booth_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "Nie ma takiego stoiska.")
    return _screen_view(booth_id, row["screen_token"])


@router.post("/booths/{booth_id}/screen")
def rotate_booth_screen(booth_id: str, _: dict = Depends(auth.require_coordinator), conn: sqlite3.Connection = Depends(db.get_db)):
    """Tworzy albo rotuje link do ekranu stoiska; poprzedni przestaje działać (poza Zajęciami: tam stare kody działają dalej)."""
    with db.tx(conn):
        if conn.execute("SELECT 1 FROM booths WHERE id=?", (booth_id,)).fetchone() is None:
            raise HTTPException(404, "Nie ma takiego stoiska.")
        # Zajęcia dostają łatwy do zapamiętania kod (wolontariusz wpisuje go ręcznie), reszta losowy token.
        if booth_id == db.LECTURE_BOOTH_ID:
            # Zajęcia: poprzedni kod dalej działa (trafia do lecture_old_codes), nowy nie może kolidować z żadnym istniejącym
            prev = conn.execute("SELECT screen_token FROM booths WHERE id=?", (booth_id,)).fetchone()["screen_token"]
            if prev:
                conn.execute("INSERT OR IGNORE INTO lecture_old_codes(code, created_at) VALUES(?,?)", (prev, config.now_iso()))
            while True:
                token = db.new_lecture_screen_code()
                if gra_db.booth_by_screen_token(conn, token) is None:
                    break
        else:
            token = secrets.token_urlsafe(16)
        conn.execute("UPDATE booths SET screen_token=? WHERE id=?", (token, booth_id))
    return _screen_view(booth_id, token)


def _play_link_view(key: str) -> dict:
    path = f"/graj?stoisko={db.LECTURE_BOOTH_ID}&k={key}" if key else None
    return {"url": config.public_url() + path if path else None, "path": path}


@router.get("/presentation-play-link")
def get_play_link(_: dict = Depends(auth.require_admin), conn: sqlite3.Connection = Depends(db.get_db)):
    """Stały link prosto do gry Prezentacji (bez kodu QR zmienianego co minutę), albo null."""
    return _play_link_view(db.get_setting(conn, gra_db.PLAY_KEY_SETTING))


@router.post("/presentation-play-link")
def rotate_play_link(_: dict = Depends(auth.require_admin), conn: sqlite3.Connection = Depends(db.get_db)):
    """Tworzy albo wymienia stały link do gry; poprzedni przestaje działać (linki ekranu zostają)."""
    key = secrets.token_urlsafe(16)
    db.set_setting(conn, gra_db.PLAY_KEY_SETTING, key)
    return _play_link_view(key)


# --- trafienia 10/10 i weryfikacja Tokenu Losu ----------------------------------
def normalize_token(raw: str) -> str:
    """Wielkie litery, bez spacji, różne myślniki jak „-”; HGXXXXXXXX dostaje myślniki HG-XXXX-XXXX."""
    t = re.sub(r"\s+", "", re.sub(r"[\u2010-\u2015\u2212]", "-", raw or "")).upper()
    m = re.fullmatch(r"HG-?([A-Z0-9]{4})-?([A-Z0-9]{4})", t)
    return f"HG-{m.group(1)}-{m.group(2)}" if m else t


def _win(conn: sqlite3.Connection, token: str) -> sqlite3.Row | None:
    """Prawdziwe trafienie o danym tokenie (testowe traktujemy jak nieistniejące)."""
    return conn.execute("SELECT w.token, w.genotype, w.won_at, w.submitted_at, b.name AS booth_name FROM wins w "
                        "LEFT JOIN booths b ON b.id=w.booth_id WHERE w.token=? AND w.is_test=0",
                        (normalize_token(token),)).fetchone()


@router.get("/wins")
def list_wins(_: dict = Depends(auth.require_admin), conn: sqlite3.Connection = Depends(db.get_db)):
    rows = conn.execute("SELECT w.seq, w.token, w.genotype, w.booth_id, b.name AS booth_name, w.won_at, w.submitted_at "
                        "FROM wins w LEFT JOIN booths b ON b.id=w.booth_id WHERE w.is_test=0 ORDER BY w.seq")
    wins = [dict(r) for r in rows]
    return {"count": len(wins), "wins": wins}


@router.get("/tokens/{token}")
def check_token(token: str, _: dict = Depends(auth.require_admin), conn: sqlite3.Connection = Depends(db.get_db)):
    """Warunki §6.2 regulaminu Konkursu: token istnieje, ma wzór i datę z rejestru, nie był wykorzystany."""
    w = _win(conn, token)
    if w is None:
        return {"exists": False, "token": normalize_token(token), "genotype": None, "won_at": None,
                "booth_name": None, "submitted_at": None}
    return {"exists": True, "token": w["token"], "genotype": w["genotype"], "won_at": w["won_at"],
            "booth_name": w["booth_name"], "submitted_at": w["submitted_at"]}


@router.post("/tokens/{token}/submit")
def submit_token(token: str, _: dict = Depends(auth.require_admin), conn: sqlite3.Connection = Depends(db.get_db)):
    """Oznacza token jako wykorzystany w zgłoszeniu (atomowo: drugi raz = 409)."""
    t = normalize_token(token)
    with db.tx(conn):
        if _win(conn, t) is None:
            raise HTTPException(404, "Nie ma takiego tokenu w rejestrze wygranych 10/10.")
        ts = config.now_iso()
        if conn.execute("UPDATE wins SET submitted_at=? WHERE token=? AND is_test=0 AND submitted_at IS NULL",
                        (ts, t)).rowcount == 0:
            raise HTTPException(409, "Ten token został już wykorzystany we wcześniejszym zgłoszeniu.")
    return {"ok": True, "token": t, "submitted_at": ts}


@router.post("/tokens/{token}/unsubmit")
def unsubmit_token(token: str, _: dict = Depends(auth.require_admin), conn: sqlite3.Connection = Depends(db.get_db)):
    """Cofnięcie pomyłkowego oznaczenia tokenu jako wykorzystanego."""
    t = normalize_token(token)
    with db.tx(conn):
        if _win(conn, t) is None:
            raise HTTPException(404, "Nie ma takiego tokenu w rejestrze wygranych 10/10.")
        if conn.execute("UPDATE wins SET submitted_at=NULL WHERE token=? AND is_test=0 AND submitted_at IS NOT NULL",
                        (t,)).rowcount == 0:
            raise HTTPException(409, "Ten token nie jest oznaczony jako wykorzystany.")
    return {"ok": True, "token": t}


# --- parametry gry (tylko admin) --------------------------------------------------
class GameSettingsIn(BaseModel):
    win_one_in: int
    match_weights: list[int]
    daily_attempts: int
    bonus: dict[str, int]
    contest_deadline: str | None = Field(..., max_length=40)
    facebook_url: str = Field(..., max_length=300)


def _check_int(value: int, lo: int, hi: int, label: str) -> None:
    if not lo <= value <= hi:
        raise HTTPException(422, f"{label}: liczba od {lo} do {hi}.")


def _validate_game_params(body: GameSettingsIn) -> dict:
    _check_int(body.win_one_in, 1, 1_000_000, "Szansa trafienia 10/10 (1 na N)")
    if len(body.match_weights) != 10:
        raise HTTPException(422, "Wagi zgodnych pozycji: potrzeba dokładnie 10 liczb (0–9 zgodnych).")
    for k, w in enumerate(body.match_weights):
        _check_int(w, 0, 100, f"Waga dla {k} zgodnych pozycji")
    if sum(body.match_weights) != 100:
        raise HTTPException(422, f"Wagi zgodnych pozycji muszą sumować się do 100 (teraz {sum(body.match_weights)}).")
    _check_int(body.daily_attempts, 1, 100, "Próby na stanowisku na dobę")
    keys = set(config.CATEGORY_BONUS)
    if set(body.bonus) != keys:
        raise HTTPException(422, "Dodatkowe próby: potrzeba dokładnie kategorii " + ", ".join(config.CATEGORY_BONUS) + ".")
    for k, v in body.bonus.items():
        _check_int(v, 0, 100, f"Dodatkowe próby za „{k}”")
    return {"win_one_in": body.win_one_in, "match_weights": list(body.match_weights),
            "daily_attempts": body.daily_attempts, "bonus": {k: body.bonus[k] for k in config.CATEGORY_BONUS}}


def _game_settings_view(conn: sqlite3.Connection) -> dict:
    rows = conn.execute("SELECT at, login, changes FROM game_settings_history ORDER BY id DESC LIMIT 20").fetchall()
    return {**gra_settings.params(conn),
            "contest_deadline": admin_settings.contest_deadline_view(conn),
            "facebook_url": db.get_setting(conn, "facebook_url"),
            "defaults": gra_settings.defaults(),
            "history": [{"at": r["at"], "login": r["login"], "changes": json.loads(r["changes"])} for r in rows]}


@router.get("/game-settings")
def get_game_settings(_: dict = Depends(auth.require_admin), conn: sqlite3.Connection = Depends(db.get_db)):
    return _game_settings_view(conn)


@router.put("/game-settings")
def put_game_settings(body: GameSettingsIn, staff: dict = Depends(auth.require_admin),
                      conn: sqlite3.Connection = Depends(db.get_db)):
    """Zapis parametrów gry, terminu konkursu i linku do Facebooka; każda zmiana trafia do historii (kto, kiedy, co)."""
    new = _validate_game_params(body)
    new["contest_deadline"] = admin_settings.normalize_deadline(body.contest_deadline, admin_settings.CONTEST_DEADLINE_LABEL)
    new["facebook_url"] = admin_settings.normalize_facebook_url(body.facebook_url)
    with db.tx(conn):
        # Historia porównuje wartości obowiązujące; termin konkursu jako zapisane nadpisanie („” = domyślny).
        old = {**gra_settings.params(conn), "contest_deadline": db.get_setting(conn, "contest_deadline"),
               "facebook_url": db.get_setting(conn, "facebook_url")}
        changes = {k: [old[k], v] for k, v in new.items() if old[k] != v}
        gra_settings.save(conn, new)
        db.set_setting(conn, "contest_deadline", new["contest_deadline"])
        db.set_setting(conn, "facebook_url", new["facebook_url"])
        if changes:
            conn.execute("INSERT INTO game_settings_history(at,login,changes) VALUES(?,?,?)",
                         (config.now_iso(), staff["login"], json.dumps(changes, ensure_ascii=False)))
    return _game_settings_view(conn)
