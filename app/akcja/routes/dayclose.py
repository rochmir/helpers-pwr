"""Zakończenie dnia: wolontariusz podaje, ilu nowych dawców zebrał na stoisku. Dopiero po zatwierdzeniu przez admina
brakujące zgłoszenia (wpisana liczba minus zgłoszenia z kodów QR) trafiają do statystyk jako „Inne”."""
from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from ... import auth, config, db
from .stats import DATE_RE

router = APIRouter()


def _system(conn: sqlite3.Connection, booth: str, date: str) -> int:
    """Nowi dawcy ze stoiska w dobie, bez wierszy dopisanych przy zamknięciu dnia."""
    start, end = config.day_bounds(date)
    return conn.execute("SELECT COUNT(*) FROM donors_stats WHERE booth_id=? AND category='nowy' AND closure IS NULL "
                        "AND created_at>=? AND created_at<?", (booth, start, end)).fetchone()[0]


def _apply(conn: sqlite3.Connection, booth: str, date: str, reported: int) -> int:
    """Przelicza dopisane zgłoszenia „Inne” tego zamknięcia (kasuje stare, dodaje nadwyżkę); zwraca ich liczbę."""
    key = f"{booth}|{date}"
    conn.execute("DELETE FROM donors_stats WHERE closure=?", (key,))
    extra = max(0, reported - _system(conn, booth, date))
    ts = config.now_iso() if date == config.today() else config.noon_iso(date)
    conn.executemany("INSERT INTO donors_stats(faculty,created_at,category,study_year,booth_id,closure) VALUES(?,?,?,?,?,?)",
                     [(db.OTHER_FACULTY["code"], ts, "nowy", "inny", booth, key)] * extra)
    return extra


def _status(row: sqlite3.Row | None) -> str:
    return "missing" if row is None else ("approved" if row["approved_at"] else "pending")


class CountIn(BaseModel):
    count: int = Field(ge=0, le=10000)
    booth_id: str | None = Field(None, max_length=40)


# --- wolontariusz ---------------------------------------------------------------
def _vol_view(conn: sqlite3.Connection, booth: str) -> dict:
    date = config.today()
    row = conn.execute("SELECT * FROM day_closures WHERE booth_id=? AND date=?", (booth, date)).fetchone()
    return {"date": date, "system": _system(conn, booth, date), "reported": row["reported"] if row else None,
            "status": _status(row)}


@router.get("/api/volunteer/close-day")
def close_day_status(booth_id: str | None = None, staff: dict = Depends(auth.require_volunteer),
                     conn: sqlite3.Connection = Depends(db.get_db)):
    return _vol_view(conn, auth.resolve_booth(staff, booth_id))


@router.post("/api/volunteer/close-day")
def close_day(body: CountIn, staff: dict = Depends(auth.require_volunteer), conn: sqlite3.Connection = Depends(db.get_db)):
    """Zapisuje liczbę z dzisiejszego dnia (ponowne zamknięcie nadpisuje i cofa zatwierdzenie)."""
    booth = auth.resolve_booth(staff, body.booth_id)
    date = config.today()
    with db.tx(conn):
        if conn.execute("SELECT 1 FROM booths WHERE id=?", (booth,)).fetchone() is None:
            raise HTTPException(404, "Nie ma takiego stoiska.")
        conn.execute("DELETE FROM donors_stats WHERE closure=?", (f"{booth}|{date}",))
        conn.execute("INSERT INTO day_closures(booth_id,date,reported,submitted_by,submitted_at) VALUES(?,?,?,?,?) "
                     "ON CONFLICT(booth_id,date) DO UPDATE SET reported=excluded.reported, submitted_by=excluded.submitted_by, "
                     "submitted_at=excluded.submitted_at, approved_at=NULL, added=0",
                     (booth, date, body.count, staff["login"], config.now_iso()))
    return _vol_view(conn, booth)


# --- admin ----------------------------------------------------------------------
def _key(booth_id: str, date: str) -> None:
    if not DATE_RE.match(date):
        raise HTTPException(422, "Data w formacie RRRR-MM-DD.")


def _get(conn: sqlite3.Connection, booth_id: str, date: str) -> sqlite3.Row:
    _key(booth_id, date)
    row = conn.execute("SELECT * FROM day_closures WHERE booth_id=? AND date=?", (booth_id, date)).fetchone()
    if row is None:
        raise HTTPException(404, "Stoisko nie zamknęło tego dnia.")
    return row


@router.get("/api/admin/closures")
def list_closures(date_from: str | None = None, date_to: str | None = None, _: dict = Depends(auth.require_coordinator),
                  conn: sqlite3.Connection = Depends(db.get_db)):
    """Stoisko × doba: w systemie, wpisane przez wolontariusza, status. „missing” = była aktywność, brak zamknięcia."""
    for d in (date_from, date_to):
        if d and not DATE_RE.match(d):
            raise HTTPException(422, "Data w formacie RRRR-MM-DD.")
    names = {b["id"]: b["name"] for b in conn.execute("SELECT id, name FROM booths WHERE is_lecture=0")}
    closures = {(r["booth_id"], r["date"]): r for r in conn.execute("SELECT * FROM day_closures")}
    active = {(r["booth_id"], config.warsaw_date(r["created_at"]))
              for r in conn.execute("SELECT booth_id, created_at FROM donors_stats WHERE booth_id IS NOT NULL")}
    out = []
    for booth, date in sorted(set(closures) | active, key=lambda k: (k[1], k[0]), reverse=True):
        if booth not in names or (date_from and date < date_from) or (date_to and date > date_to):
            continue
        r = closures.get((booth, date))
        system = _system(conn, booth, date)
        out.append({"booth_id": booth, "booth_name": names[booth], "date": date, "system": system, "status": _status(r),
                    "reported": r["reported"] if r else None, "added": r["added"] if r else 0,
                    "submitted_by": r["submitted_by"] if r else None, "submitted_at": r["submitted_at"] if r else None,
                    "approved_at": r["approved_at"] if r else None})
    return out


@router.put("/api/admin/closures/{booth_id}/{date}")
def set_closure(booth_id: str, date: str, body: CountIn, staff: dict = Depends(auth.require_coordinator),
                conn: sqlite3.Connection = Depends(db.get_db)):
    """Admin poprawia (albo wpisuje za wolontariusza) liczbę. Zatwierdzone zamknięcie przelicza się od razu."""
    _key(booth_id, date)
    with db.tx(conn):
        if conn.execute("SELECT 1 FROM booths WHERE id=? AND is_lecture=0", (booth_id,)).fetchone() is None:
            raise HTTPException(404, "Nie ma takiego stoiska.")
        conn.execute("INSERT INTO day_closures(booth_id,date,reported,submitted_by,submitted_at) VALUES(?,?,?,?,?) "
                     "ON CONFLICT(booth_id,date) DO UPDATE SET reported=excluded.reported", 
                     (booth_id, date, body.count, staff["login"], config.now_iso()))
        row = conn.execute("SELECT * FROM day_closures WHERE booth_id=? AND date=?", (booth_id, date)).fetchone()
        if row["approved_at"]:
            conn.execute("UPDATE day_closures SET added=? WHERE booth_id=? AND date=?",
                         (_apply(conn, booth_id, date, body.count), booth_id, date))
    return {"ok": True}


@router.post("/api/admin/closures/{booth_id}/{date}/approve")
def approve_closure(booth_id: str, date: str, _: dict = Depends(auth.require_coordinator),
                    conn: sqlite3.Connection = Depends(db.get_db)):
    with db.tx(conn):
        row = _get(conn, booth_id, date)
        added = _apply(conn, booth_id, date, row["reported"])
        conn.execute("UPDATE day_closures SET approved_at=?, added=? WHERE booth_id=? AND date=?",
                     (config.now_iso(), added, booth_id, date))
    return {"ok": True, "added": added}


@router.delete("/api/admin/closures/{booth_id}/{date}")
def delete_closure(booth_id: str, date: str, _: dict = Depends(auth.require_coordinator),
                   conn: sqlite3.Connection = Depends(db.get_db)):
    """Cofa zamknięcie: usuwa wpis i dopisane z niego zgłoszenia; wolontariusz może zamknąć dzień ponownie."""
    with db.tx(conn):
        _get(conn, booth_id, date)
        conn.execute("DELETE FROM donors_stats WHERE closure=?", (f"{booth_id}|{date}",))
        conn.execute("DELETE FROM day_closures WHERE booth_id=? AND date=?", (booth_id, date))
    return {"ok": True}
