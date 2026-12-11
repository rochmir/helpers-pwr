"""Symulator HLA: stan stoiska, sesja gracza, przepustka ze skanu QR, sprawdzanie parametrów (rzut genotypu)."""
from __future__ import annotations

import hmac
import sqlite3
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from ... import auth, config, db
from .. import db as gra_db, logic as game, qrtoken, settings as gra_settings, testing

router = APIRouter()
SCAN_AGAIN = "Zeskanuj ponownie kod QR ze stoiska."
BOOTH_LIMIT = "Limit prób na tym stanowisku na dziś wykorzystany. Zagraj na innym stanowisku albo wróć jutro."
WON_FIELDS = ("won_token", "won_seq", "won_booth_name", "won_genotype", "won_at")
CONSENT_REQUIRED = "Zaakceptuj regulamin i politykę prywatności."


class _LimitReached(Exception):
    pass


class SessionIn(BaseModel):
    """Puste ciało; nadmiarowe pola (np. dawne ``cf_turnstile`` ze starszego frontendu) są ignorowane."""


class RollIn(BaseModel):
    booth_id: str = Field(max_length=40)


class EnterIn(BaseModel):
    booth_id: str = Field(max_length=40)
    t: str = Field("", max_length=64)
    k: str = Field("", max_length=64)  # stały link do gry (tylko Prezentacja)
    consent: bool = False


def play_key_valid(conn: sqlite3.Connection, key: str) -> bool:
    expected = db.get_setting(conn, gra_db.PLAY_KEY_SETTING)
    return bool(expected and key) and hmac.compare_digest(key.encode(), expected.encode())


def booth_pool(conn: sqlite3.Connection, sid: str, booth_id: str, date: str) -> int:
    """Próby, które zostały sesji na stanowisku dziś (§4.2 regulaminu: domyślnie 5 na dobę na sesję na każdym stanowisku;
    liczba z parametrów gry)."""
    row = conn.execute("SELECT attempts FROM booth_plays WHERE session_id=? AND booth_id=? AND date=?",
                       (sid, booth_id, date)).fetchone()
    return max(0, gra_settings.params(conn)["daily_attempts"] - (row["attempts"] if row else 0))


def game_state(conn: sqlite3.Connection, sid: str) -> dict:
    """Stan gracza: próby (pula stanowiska przepustki + dodatkowe), najlepszy wynik dnia, ważna przepustka, ostatnie trafienie."""
    s = conn.execute("SELECT has_won, bonus_attempts, pass_booth, pass_until, won_genotype, won_at, won_token "
                     "FROM game_sessions WHERE session_id=?", (sid,)).fetchone()
    a = conn.execute("SELECT best FROM game_attempts WHERE session_id=? AND date=?", (sid, config.today())).fetchone()
    pass_ok = bool(s["pass_booth"] and s["pass_until"] and s["pass_until"] > config.now_iso())
    left = gra_settings.params(conn)["daily_attempts"]
    if pass_ok:
        left = booth_pool(conn, sid, s["pass_booth"], config.today())
    lecture = bool(pass_ok and conn.execute("SELECT is_lecture FROM booths WHERE id=?", (s["pass_booth"],)).fetchone()[0])
    win = conn.execute("SELECT w.seq, b.name FROM wins w LEFT JOIN booths b ON b.id=w.booth_id WHERE w.token=?",
                       (s["won_token"],)).fetchone() if s["won_token"] else None
    return {"attempts_left": left + s["bonus_attempts"], "booth_left": left,
            "bonus_attempts": s["bonus_attempts"], "has_won": bool(s["has_won"]),
            "best_today": a["best"] if a else 0, "pass_booth": s["pass_booth"] if pass_ok else None, "pass_is_lecture": lecture,
            "won_genotype": s["won_genotype"], "won_at": s["won_at"], "won_token": s["won_token"],
            "won_seq": win["seq"] if win else None, "won_booth_name": win["name"] if win else None}


def attempts_left(conn: sqlite3.Connection, sid: str) -> int:
    return game_state(conn, sid)["attempts_left"]


def _booth_state(b: sqlite3.Row, with_qr: bool) -> dict:
    """Wspólna odpowiedź o stanowisku; ``with_qr`` dodaje ważny link do gry (aktualny token QR)."""
    out = {"id": b["id"], "name": b["name"], "is_lecture": bool(b["is_lecture"]), "genotype": b["current_genotype"],
           "genotype_updated_at": b["genotype_updated_at"], "matches_count": b["matches_count"],
           "rolls_count": b["rolls_count"], "play_path": None, "qr_seconds_left": None}
    if with_qr:
        out["play_path"] = f"/graj?stoisko={b['id']}&t={qrtoken.current(b['id'])}"
        out["qr_seconds_left"] = qrtoken.seconds_to_change()
    return out


def booth_open(b: sqlite3.Row) -> bool:
    """Stanowisko działa dziś w oknie dat stanowiska; Zajęcia nie mają ograniczenia."""
    if b["is_lecture"]:
        return True
    today = config.today()
    return (b["date_from"] is None or b["date_from"] <= today) and (b["date_to"] is None or today <= b["date_to"])


@router.get("/api/booth/{booth_id}/state")
def booth_state(booth_id: str, staff: dict | None = Depends(auth.optional_staff),
                conn: sqlite3.Connection = Depends(db.get_db)):
    b = conn.execute("SELECT * FROM booths WHERE id=?", (booth_id,)).fetchone()
    if b is None:
        raise HTTPException(404, "Nie ma takiego stoiska.")
    # Ważny link do gry dostaje tylko personel tego stoiska (albo admin); publicznie go nie ma.
    return _booth_state(b, bool(staff and (staff["role"] != "volunteer" or staff.get("booth") == b["id"])))


@router.get("/api/screen/{token}/state")
def screen_state(token: str, conn: sqlite3.Connection = Depends(db.get_db)):
    """Stan stanowiska dla publicznego ekranu /ekran/{token}; bez logowania, zły token = 404."""
    b = gra_db.booth_by_screen_token(conn, token)
    if b is None:
        raise HTTPException(404, "Nie znaleziono ekranu.")
    is_open = booth_open(b)  # poza oknem dat ekran pokazuje „zamknięte” (bez linku do gry)
    return {**_booth_state(b, is_open), "closed": not is_open}


@router.post("/api/game/session")
def create_session(body: SessionIn, request: Request, response: Response,
                   sid: str | None = Depends(auth.optional_game_session),
                   conn: sqlite3.Connection = Depends(db.get_db)):
    if sid is not None:  # ważna sesja zostaje (odnawiamy tylko ciasteczko)
        auth.set_game_cookie(response, request.cookies.get(auth.GAME_COOKIE))
    else:
        sid, token = auth.new_game_token()
        conn.execute("INSERT INTO game_sessions(session_id,created_at) VALUES(?,?)", (sid, config.now_iso()))
        auth.set_game_cookie(response, token)
    return game_state(conn, sid)


@router.get("/api/game/me")
def me(sid: str = Depends(auth.game_session), conn: sqlite3.Connection = Depends(db.get_db)):
    return game_state(conn, sid)


@router.post("/api/game/enter")
def enter(body: EnterIn, sid: str = Depends(auth.game_session), conn: sqlite3.Connection = Depends(db.get_db)):
    """Przepustka na stoisko po zeskanowaniu aktualnego kodu QR; kolejne skanowanie ją odnawia.
    Zapisuje zgodę; limit prób liczymy po losowym identyfikatorze sesji w ciasteczku (bez odcisku urządzenia)."""
    if not body.consent:
        raise HTTPException(422, CONSENT_REQUIRED)
    booth = conn.execute("SELECT is_lecture FROM booths WHERE id=?", (body.booth_id,)).fetchone()
    if booth is None:
        raise HTTPException(404, "Nie ma takiego stoiska.")
    permanent = bool(booth["is_lecture"]) and play_key_valid(conn, body.k)
    if not permanent and not qrtoken.valid(body.booth_id, body.t):
        raise HTTPException(403, "Ten kod QR wygasł. " + SCAN_AGAIN)
    until = config.iso(config.now() + timedelta(minutes=config.PASS_MINUTES))
    conn.execute("UPDATE game_sessions SET pass_booth=?, pass_until=?, consent_at=? WHERE session_id=?",
                 (body.booth_id, until, config.now_iso(), sid))
    return {"ok": True, "pass_until": until}


@router.post("/api/game/roll")
def roll(body: RollIn, sid: str = Depends(auth.game_session), conn: sqlite3.Connection = Depends(db.get_db)):
    try:
        return _roll(conn, sid, body.booth_id)
    except _LimitReached:
        st = game_state(conn, sid)
        return JSONResponse({"detail": BOOTH_LIMIT, "attempts_left": 0, "booth_left": 0, "bonus_attempts": 0,
                             "best_today": st["best_today"]},
                            status_code=429)


def _roll(conn: sqlite3.Connection, sid: str, booth_id: str) -> dict:
    today = config.today()
    with db.tx(conn):
        booth = conn.execute("SELECT * FROM booths WHERE id=?", (booth_id,)).fetchone()
        if booth is None:
            raise HTTPException(404, "Nie ma takiego stoiska.")
        sess = conn.execute("SELECT * FROM game_sessions WHERE session_id=?", (sid,)).fetchone()
        if sess["pass_booth"] != booth["id"] or not sess["pass_until"] or sess["pass_until"] <= config.now_iso():
            raise HTTPException(403, SCAN_AGAIN)
        row = conn.execute("SELECT best FROM game_attempts WHERE session_id=? AND date=?", (sid, today)).fetchone()
        prev_best = row["best"] if row else 0
        pool = booth_pool(conn, sid, booth["id"], today)
        bonus = sess["bonus_attempts"]
        if pool <= 0 and bonus <= 0:
            raise _LimitReached
        # Najpierw dodatkowe próby (bonus), dopiero potem pula stanowiska (5 na dobę). Wiersz dnia zawsze
        # istnieje (do best); licznik puli idzie do booth_plays. Z puli schodzimy tylko gdy bonus = 0.
        from_pool = 1 if bonus <= 0 else 0
        # Każdy rzut (także z puli dodatkowej) liczy się do rolls dnia w podsumowaniu; limit puli to booth_plays.
        conn.execute("INSERT INTO game_attempts(session_id,date,attempts) VALUES(?,?,1) "
                     "ON CONFLICT(session_id,date) DO UPDATE SET attempts=attempts+1", (sid, today))
        if from_pool:
            conn.execute("INSERT INTO booth_plays(session_id,booth_id,date,attempts) VALUES(?,?,?,1) "
                         "ON CONFLICT(session_id,booth_id,date) DO UPDATE SET attempts=attempts+1",
                         (sid, booth["id"], today))
            pool -= 1
        else:
            conn.execute("UPDATE game_sessions SET bonus_attempts=bonus_attempts-1 WHERE session_id=?", (sid,))
            bonus -= 1
        conn.execute("UPDATE booths SET rolls_count=rolls_count+1 WHERE id=?", (booth["id"],))
        has_won = bool(sess["has_won"])
        old = booth["current_genotype"]
        armed = testing.consume_arm(sid)  # trafienie z narzędzi testowych ma seq 0 i nie liczy się do numeracji
        won = dict.fromkeys(WON_FIELDS)
        p = gra_settings.params(conn)
        if armed or (not has_won and game.is_win(one_in=p["win_one_in"])):
            gra_db.record_win(conn, booth["id"], sid=sid, is_test=armed)
            conn.execute("UPDATE game_sessions SET has_won=1 WHERE session_id=?", (sid,))
            st = game_state(conn, sid)
            won = {k: st[k] for k in WON_FIELDS}
            matches, player, has_won, win = len(old), old, True, True
        else:
            matches, player = game.roll(old, weights=p["match_weights"])
            win = False
        best = max(prev_best, matches)
        conn.execute("UPDATE game_attempts SET best=? WHERE session_id=? AND date=?", (best, sid, today))
        # Anonimowy dziennik do statystyk godzinowych (bez sesji); nie wpływa na limity ani przebieg gry.
        conn.execute("INSERT INTO game_events(ts,booth_id,score,is_test) VALUES(?,?,?,?)",
                     (config.now_iso(), booth["id"], matches, int(armed)))
    return {"matches": matches, "win": win, "player_genotype": player, "booth_genotype": old,
            "attempts_left": pool + bonus, "booth_left": pool, "bonus_attempts": bonus, "has_won": has_won, "best_today": best,
            **won}
