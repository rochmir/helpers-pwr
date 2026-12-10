"""Baza danych akcji: słownik wydziałów, liczby studentów, godziny stoisk, zgłoszenia do statystyk."""
from __future__ import annotations

import json
import sqlite3

from .. import config, db


def get_booth_hours(conn: sqlite3.Connection) -> str:
    row = conn.execute("SELECT value FROM settings WHERE key='booth_hours'").fetchone()
    return row[0] if row else ""


def get_students(conn: sqlite3.Connection) -> dict:
    """Liczby studentów wydziałów (LS) do Wskaźnika Zaangażowania: ``{source, counts:{kod:int}}``."""
    try:
        d = json.loads(db.get_setting(conn, "faculty_students", "{}"))
    except ValueError:
        d = {}
    return {"source": d.get("source", ""), "counts": d.get("counts", {})}


def get_dictionary(conn: sqlite3.Connection) -> dict:
    row = conn.execute("SELECT value FROM settings WHERE key='dictionary'").fetchone()
    return json.loads(row["value"]) if row else {"faculties": []}


def set_dictionary(conn: sqlite3.Connection, dictionary: dict) -> None:
    conn.execute("INSERT INTO settings(key,value) VALUES('dictionary',?) "
                 "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                 (json.dumps(dictionary, ensure_ascii=False),))


def category_counts(conn: sqlite3.Connection, booth_id: str | None = None, date: str | None = None) -> dict[str, int]:
    """Zgłoszenia do statystyk wg kategorii (wszystkie trzy klucze, domyślnie 0); ``date`` = doba Europe/Warsaw."""
    where, args = ["1=1"], []
    if booth_id:
        where.append("booth_id=?"); args.append(booth_id)
    if date:
        start, end = config.day_bounds(date)
        where.append("created_at>=? AND created_at<?"); args += [start, end]
    out = dict.fromkeys(config.CUP_CATEGORIES, 0)
    for r in conn.execute(f"SELECT category, COUNT(*) n FROM donors_stats WHERE {' AND '.join(where)} GROUP BY category", args):
        out[r["category"]] = r["n"]
    return out
