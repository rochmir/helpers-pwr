"""Statystyki na żywo (publiczne): liczby osób, Wskaźnik Zaangażowania wydziałów i całej akcji; agregaty dla podsumowań admina."""
from __future__ import annotations

import sqlite3
from decimal import ROUND_HALF_UP, Decimal

from fastapi import APIRouter, Depends

from .. import config, db

router = APIRouter()


def _faculty_rows(conn: sqlite3.Connection, date: str | None) -> list[dict]:
    """Wszystkie wydziały ze słownika (w jego kolejności) z liczbą punktów (LD) i podziałem na kategorie.
    ``date`` = doba Europe/Warsaw."""
    where, args = "", ()
    if date:
        where, args = "WHERE created_at>=? AND created_at<?", config.day_bounds(date)
    per: dict[str, dict[str, int]] = {}
    for r in conn.execute(f"SELECT faculty, category, COUNT(*) n FROM donors_stats {where} GROUP BY faculty, category", args):
        per.setdefault(r["faculty"], {})[r["category"]] = r["n"]
    out = []
    for f in db.get_dictionary(conn)["faculties"]:
        cats = {k: per.get(f["code"], {}).get(k, 0) for k in config.CUP_CATEGORIES}
        out.append({"code": f["code"], "name": f["name"], "count": sum(cats.values()), **cats})
    return out


def _wz(ld: int, ls: int) -> float:
    """WZ = LD / LS * 100 zaokrąglone połówkami w górę do 3 miejsc (dziesiętnie, bez błędu float: 10/3200 -> 0.313)."""
    return float((Decimal(ld * 100) / Decimal(ls)).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP))


def engagement(conn: sqlite3.Connection, date: str | None = None) -> dict:
    """Wskaźnik Zaangażowania (WZ = LD / LS * 100, 3 miejsca po przecinku). ``faculties``: wszystkie wydziały, malejąco
    wg WZ, przy równym WZ wg LD; wydziały bez LS i „Inne” (``wz`` = None) na końcu w kolejności słownika.
    ``overall``: WZ całej akcji = suma LD / suma LS wydziałów z LS (bez „Inne”). LS zawsze całkowite, LD z doby ``date``."""
    students = db.get_students(conn)
    rows, ld_sum, ls_sum = [], 0, 0
    for f in _faculty_rows(conn, date):
        n = students["counts"].get(f["code"]) if f["code"] != db.OTHER_FACULTY["code"] else None
        rows.append({**f, "students": n, "wz": _wz(f["count"], n) if n else None})
        if n:
            ld_sum, ls_sum = ld_sum + f["count"], ls_sum + n
    rows.sort(key=lambda r: (r["wz"] is None, -(r["wz"] or 0), -r["count"] if r["wz"] is not None else 0))  # stabilny: bez WZ w kolejności słownika
    overall = {"registered": ld_sum, "students": ls_sum, "wz": _wz(ld_sum, ls_sum) if ls_sum else None}
    return {"faculties": rows, "overall": overall, "source": students["source"]}


@router.get("/api/stats/live")
def live(conn: sqlite3.Connection = Depends(db.get_db)):
    total = conn.execute("SELECT COUNT(*) FROM donors_stats").fetchone()[0]
    cats = db.category_counts(conn)
    # Stanowisko „Zajęcia” (is_lecture) nie jest na liście stoisk; jego próby i trafienia liczą się w sumach gry.
    per_booth: dict[str, dict[str, int]] = {}  # jeden GROUP BY zamiast zapytania na każde stoisko
    for r in conn.execute("SELECT booth_id, category, COUNT(*) n FROM donors_stats GROUP BY booth_id, category"):
        per_booth.setdefault(r["booth_id"], {})[r["category"]] = r["n"]
    booths = []
    for b in conn.execute("SELECT id, name, matches_count, rolls_count FROM booths WHERE is_lecture=0 ORDER BY id"):
        c = {**dict.fromkeys(config.CUP_CATEGORIES, 0), **per_booth.get(b["id"], {})}
        booths.append({"id": b["id"], "name": b["name"], "registered": sum(c.values()), **c,
                       "matches_count": b["matches_count"], "rolls_count": b["rolls_count"]})
    eng = engagement(conn)
    game = conn.execute("SELECT COALESCE(SUM(rolls_count),0) r, COALESCE(SUM(matches_count),0) m FROM booths").fetchone()
    players = conn.execute("SELECT COUNT(*) FROM game_sessions").fetchone()[0]
    return {"total": total, **{f"total_{k}": v for k, v in cats.items()}, "faculties": eng["faculties"],
            "overall": eng["overall"], "students_source": eng["source"], "booths": booths,
            "game": {"rolls": game["r"], "matches": game["m"], "players": players}}
