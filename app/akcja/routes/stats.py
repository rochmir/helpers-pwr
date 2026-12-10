"""Statystyki na żywo (publiczne): liczby osób, Wskaźnik Zaangażowania wydziałów i całej akcji; agregaty dla podsumowań admina."""
from __future__ import annotations

import re
import sqlite3
from datetime import datetime, timezone
from decimal import ROUND_HALF_UP, Decimal

from fastapi import APIRouter, Depends, HTTPException

from ... import auth, config, db
from .. import db as akcja_db

router = APIRouter()


DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def donor_filter(date_from: str | None, date_to: str | None, booths: str | None) -> tuple[str, tuple, list[str]]:
    """Filtr zgłoszeń (``donors_stats``): doby Europe/Warsaw ``od``-``do`` włącznie i lista stoisk po przecinku (puste = bez
    ograniczenia). Zwraca (klauzula WHERE, argumenty, lista stoisk)."""
    for d in (date_from, date_to):
        if d and not DATE_RE.match(d):
            raise HTTPException(422, "Data w formacie RRRR-MM-DD.")
    if date_from and date_to and date_to < date_from:
        raise HTTPException(422, "Data „do” nie może być wcześniejsza niż „od”.")
    ids = [b for b in (booths or "").split(",") if b]
    w, a = [], []
    if date_from:
        w.append("created_at>=?"); a.append(config.day_bounds(date_from)[0])
    if date_to:
        w.append("created_at<?"); a.append(config.day_bounds(date_to)[1])
    if ids:
        w.append(f"booth_id IN ({','.join('?' * len(ids))})"); a += ids
    return ("WHERE " + " AND ".join(w) if w else ""), tuple(a), ids


def _faculty_rows(conn: sqlite3.Connection, date: str | None, flt: tuple[str, tuple] | None = None) -> list[dict]:
    """Wszystkie wydziały ze słownika (w jego kolejności) z liczbą punktów (LD) i podziałem na kategorie.
    ``date`` = doba Europe/Warsaw; ``flt`` = (WHERE, argumenty) z ``donor_filter`` (ma pierwszeństwo)."""
    where, args = "", ()
    if flt:
        where, args = flt
    elif date:
        where, args = "WHERE created_at>=? AND created_at<?", config.day_bounds(date)
    per: dict[str, dict[str, int]] = {}
    for r in conn.execute(f"SELECT faculty, category, COUNT(*) n FROM donors_stats {where} GROUP BY faculty, category", args):
        per.setdefault(r["faculty"], {})[r["category"]] = r["n"]
    out = []
    for f in akcja_db.get_dictionary(conn)["faculties"]:
        cats = {k: per.get(f["code"], {}).get(k, 0) for k in config.CUP_CATEGORIES}
        out.append({"code": f["code"], "name": f["name"], "count": sum(cats.values()), **cats})
    return out


def _wz(ld: int, ls: int) -> float:
    """WZ = LD / LS * 100 zaokrąglone połówkami w górę do 3 miejsc (dziesiętnie, bez błędu float: 10/3200 -> 0.313)."""
    return float((Decimal(ld * 100) / Decimal(ls)).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP))


def engagement(conn: sqlite3.Connection, date: str | None = None, flt: tuple[str, tuple] | None = None) -> dict:
    """Wskaźnik Zaangażowania (WZ = LD / LS * 100, 3 miejsca po przecinku). ``faculties``: wszystkie wydziały, malejąco
    wg WZ, przy równym WZ wg LD; wydziały bez LS i „Inne” (``wz`` = None) na końcu w kolejności słownika.
    ``overall``: WZ całej akcji = suma LD / suma LS wydziałów z LS (bez „Inne”). LS zawsze całkowite, LD z doby ``date``."""
    students = akcja_db.get_students(conn)
    rows, ld_sum, ls_sum = [], 0, 0
    for f in _faculty_rows(conn, date, flt):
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
    cats = akcja_db.category_counts(conn)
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


@router.get("/api/admin/stats")
def admin_stats(date_from: str | None = None, date_to: str | None = None, booths: str = "",
                _: dict = Depends(auth.require_coordinator), conn: sqlite3.Connection = Depends(db.get_db)):
    """Statystyki admina dla wybranych stoisk i okresu: kategorie, stoiska, doby, godziny, wydziały z WZ, gra."""
    where, args, ids = donor_filter(date_from, date_to, booths)
    cats = config.CUP_CATEGORIES
    total = dict.fromkeys(cats, 0)
    per_booth: dict[str, dict[str, int]] = {}
    per_day: dict[str, dict[str, int]] = {}
    hours = [0] * 24
    for r in conn.execute(f"SELECT booth_id, category, created_at FROM donors_stats {where}", args):
        dt = datetime.strptime(r["created_at"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).astimezone(config.TZ)
        c = r["category"]
        total[c] += 1
        per_booth.setdefault(r["booth_id"] or "", dict.fromkeys(cats, 0))[c] += 1
        per_day.setdefault(dt.date().isoformat(), dict.fromkeys(cats, 0))[c] += 1
        hours[dt.hour] += 1
    rows = conn.execute("SELECT id, name FROM booths WHERE is_lecture=0 ORDER BY id").fetchall()
    names = {b["id"]: b["name"] for b in rows} | {"": "Bez stoiska"}
    shown = [b["id"] for b in rows if not ids or b["id"] in ids] + ([""] if "" in per_booth else [])
    booth_rows = [{"id": i, "name": names[i], **(per_booth.get(i) or dict.fromkeys(cats, 0)),
                   "total": sum((per_booth.get(i) or {}).values())} for i in shown]
    # Gra: trafienia mają stoisko; próby i gracze są liczone na dobę (bez stoiska), więc przy wyborze stoisk to wartości łączne.
    matches = sum(1 for m in conn.execute("SELECT matched_at, booth_id FROM genotype_history WHERE matched_at IS NOT NULL")
                  if (not ids or m["booth_id"] in ids) and (not date_from or config.warsaw_date(m["matched_at"]) >= date_from)
                  and (not date_to or config.warsaw_date(m["matched_at"]) <= date_to))
    q, qa = "FROM game_attempts WHERE date>=? AND date<=?", (date_from or "0000-00-00", date_to or "9999-99-99")
    g = conn.execute(f"SELECT COUNT(*) p, COALESCE(SUM(attempts),0) r {q}", qa).fetchone()
    eng = engagement(conn, flt=(where, args))
    return {"categories": {**total, "total": sum(total.values())}, "booths": booth_rows,
            "days": [{"date": d, **v, "total": sum(v.values())} for d, v in sorted(per_day.items())],
            "hours": hours, "faculties": eng["faculties"], "overall": eng["overall"],
            "game": {"players": g["p"], "rolls": g["r"], "matches": matches, "rolls_by_booth": False}}
