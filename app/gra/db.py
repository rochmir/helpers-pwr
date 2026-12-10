"""Baza danych gry (Symulator HLA): ekrany stoisk, trafienia 10/10."""
from __future__ import annotations

import hmac
import sqlite3

from .. import config, db

PLAY_KEY_SETTING = "presentation_play_key"


def booth_by_screen_token(conn: sqlite3.Connection, token: str | None) -> sqlite3.Row | None:
    """Stoisko, którego ekran ma ten token. Pusty, za długi lub nie-ASCII token nie pasuje; porównanie stałoczasowe, bez wczesnego wyjścia."""
    if not token or len(token) > 64:
        return None
    try:
        given = token.encode("ascii")
    except UnicodeEncodeError:
        return None
    found = None
    for b in conn.execute("SELECT * FROM booths WHERE screen_token IS NOT NULL AND screen_token<>''"):
        if hmac.compare_digest(given, b["screen_token"].encode()):
            found = b
    if found is None:
        for r in conn.execute("SELECT code FROM lecture_old_codes"):
            if hmac.compare_digest(given, r["code"].encode()):
                found = conn.execute("SELECT * FROM booths WHERE id=?", (db.LECTURE_BOOTH_ID,)).fetchone()
    return found


def record_win(conn: sqlite3.Connection, booth_id: str, sid: str | None = None,
               is_test: bool = False) -> tuple[str, str, str]:
    """Trafienie genotypu stoiska: licznik, nowy unikalny genotyp, matched_at starego i wpis w ``wins``.
    Z ``sid`` zapisuje wzór, czas i token tylko w sesji gracza (do odtworzenia jego certyfikatu), tym samym znacznikiem czasu.
    ``is_test`` oznacza trafienie z narzędzi testowych (seq 0). Wołać w transakcji; zwraca (stary, nowy, token)."""
    old = conn.execute("SELECT current_genotype FROM booths WHERE id=?", (booth_id,)).fetchone()[0]
    ts = config.now_iso()
    new = db.fresh_genotype(conn)
    conn.execute("UPDATE booths SET matches_count=matches_count+1, current_genotype=?, "
                 "genotype_updated_at=? WHERE id=?", (new, ts, booth_id))
    conn.execute("INSERT INTO genotype_history(genotype,booth_id,created_at) VALUES(?,?,?)", (new, booth_id, ts))
    conn.execute("UPDATE genotype_history SET matched_at=?, is_test=? WHERE genotype=?", (ts, int(is_test), old))
    token = db._insert_win(conn, old, booth_id, ts, is_test)
    if sid is not None:
        conn.execute("UPDATE game_sessions SET won_genotype=?, won_at=?, won_token=? WHERE session_id=?",
                     (old, ts, token, sid))
    return old, new, token


def game_summary(conn: sqlite3.Connection, d_from: str | None, d_to: str | None, ids: list[str]) -> dict:
    """Część „gra” podsumowania admina: gracze, próby i trafienia (``d_from`` None = cała akcja; ``ids`` = stoiska)."""
    inb = f" AND id IN ({','.join('?' * len(ids))})" if ids else ""
    if d_from is None:
        players = conn.execute("SELECT COUNT(*) FROM game_sessions").fetchone()[0]
        g = conn.execute(f"SELECT COALESCE(SUM(rolls_count),0) r, COALESCE(SUM(matches_count),0) m FROM booths WHERE 1=1{inb}", ids).fetchone()
        rolls, matches = g["r"], g["m"]
    else:
        g = conn.execute("SELECT COUNT(*) p, COALESCE(SUM(attempts),0) r FROM game_attempts WHERE date>=? AND date<=?",
                         (d_from, d_to)).fetchone()
        players, rolls = g["p"], g["r"]
        matches = sum(1 for r in conn.execute("SELECT matched_at, booth_id FROM genotype_history WHERE matched_at IS NOT NULL")
                      if d_from <= config.warsaw_date(r["matched_at"]) <= d_to and (not ids or r["booth_id"] in ids))
    return {"players": players, "rolls": rolls, "matches": matches}
