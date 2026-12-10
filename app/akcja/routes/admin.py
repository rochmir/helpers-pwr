"""Panel admina akcji: stoiska, konta, słownik, ustawienia, liczby studentów, zgłoszenia, podsumowania, eksport CSV."""
from __future__ import annotations

import csv
import io
import json
import re
import secrets
import sqlite3
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field

from ... import auth, config, db
from ...gra import db as gra_db
from .. import db as akcja_db
from . import stats

router = APIRouter(prefix="/api/admin")
BOOTH_ID_RE = re.compile(r"^[a-z0-9]{1,20}$")
LOGIN_RE = re.compile(r"^[a-z0-9._-]{3,32}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
FACULTY_CODE_RE = re.compile(r"^[A-Za-z0-9]{1,10}$")
PASSWORD_MIN = 8
# Alfabet bez znaków łatwych do pomylenia (0/O/1/l/I).
PASSWORD_ALPHABET = "abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"


class BoothIn(BaseModel):
    id: str = Field(max_length=40)
    name: str = Field(max_length=80)
    building: str = Field("", max_length=40)
    date_from: str | None = Field(None, max_length=10)
    date_to: str | None = Field(None, max_length=10)


class BoothPatch(BaseModel):
    name: str | None = Field(None, max_length=80)
    building: str | None = Field(None, max_length=40)
    date_from: str | None = Field(None, max_length=10)  # pusty napis czyści datę
    date_to: str | None = Field(None, max_length=10)
    hours: str | None = Field(None, max_length=60)  # pusty napis = wspólne godziny


class HoursIn(BaseModel):
    hours: str = Field("", max_length=60)


def _iso_date(value: str | None) -> str | None:
    """Pusta wartość = brak daty; inaczej poprawna data ISO."""
    if value is None or not value.strip():
        return None
    try:
        return date.fromisoformat(value.strip()).isoformat()
    except ValueError:
        raise HTTPException(422, "Data w formacie RRRR-MM-DD.")


def _check_range(date_from: str | None, date_to: str | None) -> None:
    if date_from and date_to and date_to < date_from:
        raise HTTPException(422, "Data „do” nie może być wcześniejsza niż „od”.")


class VolunteerIn(BaseModel):
    login: str = Field(max_length=64)
    password: str | None = Field(None, max_length=256)
    role: str = Field("volunteer", max_length=16)


class RoleIn(BaseModel):
    role: str = Field(max_length=16)


class SettingsIn(BaseModel):
    cup_deadline: str | None = Field(None, max_length=40)
    contest_deadline: str | None = Field(None, max_length=40)
    facebook_url: str = Field("", max_length=300)


class StudentsIn(BaseModel):
    source: str = Field("", max_length=500)
    counts: dict[str, int | None] = Field(max_length=100)


class PasswordIn(BaseModel):
    password: str | None = Field(None, max_length=256)


class Faculty(BaseModel):
    code: str = Field(max_length=32)
    name: str = Field(max_length=200)


class DictionaryIn(BaseModel):
    faculties: list[Faculty] = Field(max_length=100)


# --- stoiska --------------------------------------------------------------------
@router.get("/booths")
def list_booths(_: dict = Depends(auth.require_coordinator), conn: sqlite3.Connection = Depends(db.get_db)):
    rows = conn.execute(
        "SELECT b.*, (SELECT COUNT(*) FROM donors_stats d WHERE d.booth_id=b.id) AS registered "
        "FROM booths b ORDER BY b.id")
    return [{k: r[k] for k in ("id", "name", "current_genotype", "genotype_updated_at", "matches_count",
                               "rolls_count", "registered", "building", "date_from", "date_to", "hours")}
            | {"is_lecture": bool(r["is_lecture"]), "has_screen": bool(r["screen_token"])} for r in rows]


@router.post("/booths", status_code=201)
def create_booth(body: BoothIn, _: dict = Depends(auth.require_coordinator), conn: sqlite3.Connection = Depends(db.get_db)):
    bid, name = body.id.strip().lower(), body.name.strip()
    if not BOOTH_ID_RE.match(bid):
        raise HTTPException(422, "Id stoiska: 1-20 znaków, małe litery i cyfry.")
    if not name:
        raise HTTPException(422, "Nazwa stoiska nie może być pusta.")
    if bid in db.RESERVED_BOOTH_IDS:
        raise HTTPException(422, "Ten identyfikator jest zarezerwowany.")
    d_from, d_to = _iso_date(body.date_from), _iso_date(body.date_to)
    _check_range(d_from, d_to)
    with db.tx(conn):
        if conn.execute("SELECT 1 FROM booths WHERE id=?", (bid,)).fetchone():
            raise HTTPException(409, "Stoisko o tym id już istnieje.")
        db.create_booth(conn, bid, name, body.building.strip(), d_from, d_to)
    return {"id": bid, "name": name}


@router.patch("/booths/{booth_id}")
def patch_booth(booth_id: str, body: BoothPatch, _: dict = Depends(auth.require_coordinator),
                conn: sqlite3.Connection = Depends(db.get_db)):
    if body.name is not None and not body.name.strip():
        raise HTTPException(422, "Nazwa stoiska nie może być pusta.")
    with db.tx(conn):
        if conn.execute("SELECT 1 FROM booths WHERE id=?", (booth_id,)).fetchone() is None:
            raise HTTPException(404, "Nie ma takiego stoiska.")
        if body.name is not None:
            conn.execute("UPDATE booths SET name=? WHERE id=?", (body.name.strip(), booth_id))
        if body.building is not None:
            conn.execute("UPDATE booths SET building=? WHERE id=?", (body.building.strip(), booth_id))
        if body.hours is not None:
            conn.execute("UPDATE booths SET hours=? WHERE id=?", (body.hours.strip() or None, booth_id))
        cur = conn.execute("SELECT date_from, date_to FROM booths WHERE id=?", (booth_id,)).fetchone()
        d_from = _iso_date(body.date_from) if body.date_from is not None else cur["date_from"]
        d_to = _iso_date(body.date_to) if body.date_to is not None else cur["date_to"]
        _check_range(d_from, d_to)
        conn.execute("UPDATE booths SET date_from=?, date_to=? WHERE id=?", (d_from, d_to, booth_id))
    return {"ok": True}


@router.delete("/booths/{booth_id}")
def delete_booth(booth_id: str, _: dict = Depends(auth.require_admin), conn: sqlite3.Connection = Depends(db.get_db)):
    with db.tx(conn):
        booth = conn.execute("SELECT is_lecture FROM booths WHERE id=?", (booth_id,)).fetchone()
        if booth is None:
            raise HTTPException(404, "Nie ma takiego stoiska.")
        if booth["is_lecture"]:
            raise HTTPException(409, "Stanowiska Prezentacja nie można usunąć.")
        used = conn.execute("SELECT (SELECT COUNT(*) FROM donors_stats WHERE booth_id=?) + "
                            "(SELECT COUNT(*) FROM registration_codes WHERE booth_id=?) + "
                            "(SELECT COUNT(*) FROM promo_codes WHERE booth_id=?)", (booth_id, booth_id, booth_id)).fetchone()[0]
        if used:
            raise HTTPException(409, "Stoisko ma zapisane zgłoszenia do statystyk, więc nie można go usunąć.")
        conn.execute("DELETE FROM genotype_history WHERE booth_id=?", (booth_id,))
        conn.execute("DELETE FROM cup_qr_codes WHERE booth_id=?", (booth_id,))
        conn.execute("DELETE FROM booths WHERE id=?", (booth_id,))
    return {"ok": True}


@router.get("/booth-hours")
def get_booth_hours(_: dict = Depends(auth.require_coordinator), conn: sqlite3.Connection = Depends(db.get_db)):
    return {"hours": akcja_db.get_booth_hours(conn)}


@router.put("/booth-hours")
def put_booth_hours(body: HoursIn, _: dict = Depends(auth.require_coordinator), conn: sqlite3.Connection = Depends(db.get_db)):
    conn.execute("INSERT INTO settings(key,value) VALUES('booth_hours',?) "
                 "ON CONFLICT(key) DO UPDATE SET value=excluded.value", (body.hours.strip(),))
    return {"hours": body.hours.strip()}


# --- konta wolontariuszy --------------------------------------------------------
def _password(given: str | None) -> str:
    """Hasło podane przez admina (min. 8 znaków) albo wygenerowane losowe 12 znaków."""
    if given is None or given == "":
        return "".join(secrets.choice(PASSWORD_ALPHABET) for _ in range(12))
    if len(given) < PASSWORD_MIN:
        raise HTTPException(422, f"Hasło musi mieć co najmniej {PASSWORD_MIN} znaków.")
    return given


def _check_role(role: str) -> None:
    if role not in ("volunteer", "coordinator", "admin"):
        raise HTTPException(422, "Ranga konta: wolontariusz, koordynator albo admin.")


def _only_volunteers(staff: dict, conn: sqlite3.Connection, login: str) -> None:
    """Koordynator zarządza tylko kontami wolontariuszy (admin: wszystkimi)."""
    if staff["role"] != "admin":
        row = conn.execute("SELECT role FROM volunteers WHERE login=?", (login,)).fetchone()
        if row is not None and row["role"] != "volunteer":
            raise HTTPException(403, "Koordynator może zarządzać tylko kontami wolontariuszy.")


@router.get("/volunteers")
def list_volunteers(_: dict = Depends(auth.require_coordinator), conn: sqlite3.Connection = Depends(db.get_db)):
    return [{"login": r["login"], "role": r["role"], "created_at": r["created_at"], "from_list": bool(r["from_list"]),
             "must_change": bool(r["must_change"]), "last_login": r["last_login"]}
            for r in conn.execute("SELECT * FROM volunteers ORDER BY login")]


@router.post("/volunteers", status_code=201)
def create_volunteer(body: VolunteerIn, staff: dict = Depends(auth.require_coordinator),
                     conn: sqlite3.Connection = Depends(db.get_db)):
    login = body.login.strip().lower()
    if not LOGIN_RE.match(login):
        raise HTTPException(422, "Login: 3-32 znaków, małe litery, cyfry oraz . _ -")
    if login == auth.ADMIN_LOGIN:
        raise HTTPException(422, "Login „admin” jest zarezerwowany.")
    _check_role(body.role)
    if staff["role"] != "admin" and body.role != "volunteer":
        raise HTTPException(403, "Koordynator może zakładać tylko konta wolontariuszy.")
    password = _password(body.password)
    with db.tx(conn):
        if conn.execute("SELECT 1 FROM volunteers WHERE login=?", (login,)).fetchone():
            raise HTTPException(409, "Konto o tym loginie już istnieje.")
        conn.execute("INSERT INTO volunteers(login,password_hash,created_at,role) VALUES(?,?,?,?)",
                     (login, db.hasher.hash(password), config.now_iso(), body.role))
    return {"login": login, "role": body.role, "password": password}  # jedyny moment, w którym hasło jest widoczne


@router.patch("/volunteers/{login}")
def set_volunteer_role(login: str, body: RoleIn, _: dict = Depends(auth.require_admin),
                       conn: sqlite3.Connection = Depends(db.get_db)):
    _check_role(body.role)
    login = login.strip().lower()
    with db.tx(conn):
        # hasło startowe znają wszyscy wolontariusze, więc nie może otwierać konta administratora
        if body.role != "volunteer" and conn.execute("SELECT 1 FROM volunteers WHERE login=? AND must_change=1",
                                                 (login,)).fetchone():
            raise HTTPException(409, "To konto ma jeszcze hasło startowe. Rangę nadaj po pierwszym logowaniu.")
        if conn.execute("UPDATE volunteers SET role=? WHERE login=?", (body.role, login)).rowcount == 0:
            raise HTTPException(404, "Nie ma takiego konta.")
    return {"login": login, "role": body.role}


@router.post("/volunteers/{login}/reset-password")
def reset_volunteer_password(login: str, body: PasswordIn, staff: dict = Depends(auth.require_coordinator),
                             conn: sqlite3.Connection = Depends(db.get_db)):
    login = login.strip().lower()
    password = _password(body.password)
    with db.tx(conn):
        _only_volunteers(staff, conn, login)
        if conn.execute("SELECT 1 FROM volunteers WHERE login=?", (login,)).fetchone() is None:
            raise HTTPException(404, "Nie ma takiego konta.")
        conn.execute("UPDATE volunteers SET password_hash=?, must_change=0 WHERE login=?", (db.hasher.hash(password), login))
    return {"login": login, "password": password}


@router.delete("/volunteers/{login}")
def delete_volunteer(login: str, staff: dict = Depends(auth.require_coordinator), conn: sqlite3.Connection = Depends(db.get_db)):
    with db.tx(conn):
        _only_volunteers(staff, conn, login.strip().lower())
        if conn.execute("DELETE FROM volunteers WHERE login=?", (login.strip().lower(),)).rowcount == 0:
            raise HTTPException(404, "Nie ma takiego konta.")
    return {"ok": True}


# --- słownik --------------------------------------------------------------------
@router.get("/dictionary")
def get_dictionary(_: dict = Depends(auth.require_admin), conn: sqlite3.Connection = Depends(db.get_db)):
    return akcja_db.get_dictionary(conn)


@router.put("/dictionary")
def put_dictionary(body: DictionaryIn, _: dict = Depends(auth.require_admin),
                   conn: sqlite3.Connection = Depends(db.get_db)):
    if not body.faculties:
        raise HTTPException(422, "Słownik musi zawierać co najmniej jeden wydział.")
    faculties, seen = [], set()
    for f in body.faculties:
        code, name = f.code.strip(), f.name.strip()
        if not FACULTY_CODE_RE.match(code):
            raise HTTPException(422, f"Niepoprawny kod wydziału: {code!r} (litery i cyfry, do 10 znaków).")
        if code in seen:
            raise HTTPException(422, f"Powtórzony kod wydziału: {code}.")
        if not name:
            raise HTTPException(422, f"Wydział {code} nie ma nazwy.")
        seen.add(code)
        faculties.append({"code": code, "name": name})
    with db.tx(conn):
        used = {r[0] for r in conn.execute("SELECT DISTINCT faculty FROM donors_stats")}
        missing = sorted(used - seen)
        if missing:
            raise HTTPException(409, "Nie można usunąć wydziałów, które mają zgłoszenia: " + ", ".join(missing) + ".")
        old = akcja_db.get_dictionary(conn)
        # „Inne” zawsze na końcu (nie da się go zgubić ani przesunąć).
        akcja_db.set_dictionary(conn, {"_note": old.get("_note", ""), "faculties": db.with_other_last(faculties)})
    return {"ok": True}


# --- ustawienia i liczby studentów ----------------------------------------------
def _local_minute(dt) -> str:
    return dt.astimezone(config.TZ).strftime("%Y-%m-%dT%H:%M")


def _deadline_view(conn: sqlite3.Connection, key: str, effective, default) -> dict:
    """Termin do panelu: obowiązujący (czas Warsaw, do ``datetime-local``), domyślny z env/kodu i czy jest nadpisany."""
    return {"value": _local_minute(effective), "default": _local_minute(default),
            "custom": bool(db.get_setting(conn, key))}


def _settings_view(conn: sqlite3.Connection) -> dict:
    return {"facebook_url": db.get_setting(conn, "facebook_url"),
            "cup_deadline": _deadline_view(conn, "cup_deadline", config.cup_deadline(),
                                           config.env_deadline("CUP_DEADLINE", config.DEFAULT_CUP_DEADLINE)),
            "contest_deadline": _deadline_view(conn, "contest_deadline", config.contest_deadline(),
                                               config.env_deadline("CONTEST_DEADLINE", config.DEFAULT_CONTEST_DEADLINE))}


@router.get("/settings")
def get_settings(_: dict = Depends(auth.require_admin), conn: sqlite3.Connection = Depends(db.get_db)):
    return _settings_view(conn)


def _normalize_deadline(raw: str | None, label: str) -> str:
    """Pusty = powrót do wartości domyślnej (env); inaczej poprawna data i godzina, zapis w czasie Warsaw z dokładnością do minuty."""
    if raw is None or not raw.strip():
        return ""
    dt = config.parse_deadline(raw)
    if dt is None:
        raise HTTPException(422, f"{label}: niepoprawna data i godzina.")
    return _local_minute(dt)


@router.put("/settings")
def put_settings(body: SettingsIn, _: dict = Depends(auth.require_admin), conn: sqlite3.Connection = Depends(db.get_db)):
    url = body.facebook_url.strip()
    if url and (not url.startswith("https://") or len(url) <= 8 or any(c.isspace() for c in url)):
        raise HTTPException(422, "Link do Facebooka musi zaczynać się od https://.")
    cup = _normalize_deadline(body.cup_deadline, "Koniec zbierania zgłoszeń do statystyk")
    contest = _normalize_deadline(body.contest_deadline, "Koniec przyjmowania zgłoszeń do konkursu")
    with db.tx(conn):
        db.set_setting(conn, "facebook_url", url)
        # pole pominięte (None) też resetuje do domyślnego: panel zawsze wysyła oba pola
        db.set_setting(conn, "cup_deadline", cup)
        db.set_setting(conn, "contest_deadline", contest)
    return _settings_view(conn)


@router.get("/students")
def get_students(_: dict = Depends(auth.require_admin), conn: sqlite3.Connection = Depends(db.get_db)):
    return akcja_db.get_students(conn)


@router.put("/students")
def put_students(body: StudentsIn, _: dict = Depends(auth.require_admin), conn: sqlite3.Connection = Depends(db.get_db)):
    known = {f["code"] for f in akcja_db.get_dictionary(conn)["faculties"]}
    counts = {}
    for code, n in body.counts.items():
        if code not in known:
            raise HTTPException(422, f"Nieznany wydział: {code}.")
        if n is None:
            continue
        if not 1 <= n <= 100000:
            raise HTTPException(422, f"Liczba studentów wydziału {code}: od 1 do 100000.")
        counts[code] = n
    out = {"source": body.source.strip(), "counts": counts}
    db.set_setting(conn, "faculty_students", json.dumps(out, ensure_ascii=False))
    return out


# --- zgłoszenia do statystyk ---------------------------------------------------
@router.get("/votes")
def list_votes(limit: int = 50, _: dict = Depends(auth.require_coordinator), conn: sqlite3.Connection = Depends(db.get_db)):
    """Najnowsze zgłoszenia do statystyk (do usuwania pomyłek) i łączna liczba."""
    rows = conn.execute("SELECT d.id, d.faculty, d.category, d.study_year, d.created_at, b.name AS booth_name "
                        "FROM donors_stats d LEFT JOIN booths b ON b.id=d.booth_id ORDER BY d.id DESC LIMIT ?",
                        (max(1, min(limit, 5000)),))
    labels = dict(config.STUDY_YEARS) | {"inny": "Inne"}
    return {"total": conn.execute("SELECT COUNT(*) FROM donors_stats").fetchone()[0],
            "votes": [dict(r) | {"status_label": labels.get(r["study_year"], r["study_year"])} for r in rows]}


class VoteAddIn(BaseModel):
    booth_id: str = Field(max_length=64)
    category: str = Field(max_length=16)


@router.post("/votes")
def add_vote(body: VoteAddIn, _: dict = Depends(auth.require_coordinator), conn: sqlite3.Connection = Depends(db.get_db)):
    """Zgłoszenie dopisane ręcznie przez admina: stoisko i kategoria; wydział i status zawsze „Inne”."""
    with db.tx(conn):
        if conn.execute("SELECT 1 FROM booths WHERE id=?", (body.booth_id,)).fetchone() is None:
            raise HTTPException(422, "Nieznane stoisko.")
        if body.category not in config.CUP_CATEGORIES:
            raise HTTPException(422, "Nieznana kategoria.")
        conn.execute("INSERT INTO donors_stats(faculty,created_at,category,study_year,booth_id) VALUES(?,?,?,?,?)",
                     (db.OTHER_FACULTY["code"], config.now_iso(), body.category, "inny", body.booth_id))
    return {"ok": True}


class VoteEditIn(BaseModel):
    faculty: str = Field(max_length=32)
    category: str = Field(max_length=16)
    study_year: str = Field(max_length=16)


@router.patch("/votes/{vote_id}")
def patch_vote(vote_id: int, body: VoteEditIn, _: dict = Depends(auth.require_coordinator),
               conn: sqlite3.Connection = Depends(db.get_db)):
    """Poprawia wydział, kategorię i status zgłoszenia (te same reguły co ``/api/cup/vote``). Czas, stoisko i dodatkowe
    próby gracza zostają bez zmian."""
    with db.tx(conn):
        row = conn.execute("SELECT study_year FROM donors_stats WHERE id=?", (vote_id,)).fetchone()
        if row is None:
            raise HTTPException(404, "Nie ma takiego zgłoszenia.")
        if not any(f["code"] == body.faculty for f in akcja_db.get_dictionary(conn)["faculties"]):
            raise HTTPException(422, "Nieznany wydział.")
        if body.study_year != row["study_year"] and body.study_year not in dict(config.STUDY_YEARS):
            raise HTTPException(422, "Nieznany status.")
        if body.category not in config.CUP_CATEGORIES:
            raise HTTPException(422, "Nieznana kategoria.")
        conn.execute("UPDATE donors_stats SET faculty=?, category=?, study_year=? WHERE id=?",
                     (body.faculty, body.category, body.study_year, vote_id))
    return {"ok": True}


@router.delete("/votes/{vote_id}")
def delete_vote(vote_id: int, _: dict = Depends(auth.require_coordinator), conn: sqlite3.Connection = Depends(db.get_db)):
    """Usuwa pomyłkowe zgłoszenie do statystyk (wiersz donors_stats)."""
    with db.tx(conn):
        if conn.execute("DELETE FROM donors_stats WHERE id=?", (vote_id,)).rowcount == 0:
            raise HTTPException(404, "Nie ma takiego zgłoszenia.")
    return {"ok": True}


# --- podsumowania ---------------------------------------------------------------
@router.get("/summary")
def summary(date: str | None = None, date_to: str | None = None, booths: str = "",
            _: dict = Depends(auth.require_coordinator), conn: sqlite3.Connection = Depends(db.get_db)):
    """Podsumowanie do grafik: ``date`` = doba, „all” albo początek zakresu do ``date_to``; ``booths`` = stoiska po przecinku."""
    date = date or config.today()
    d_from = None if date == "all" else date
    d_to = (date_to or d_from) if d_from else None
    where, args, ids = stats.donor_filter(d_from, d_to, booths)
    registered = conn.execute(f"SELECT COUNT(*) FROM donors_stats {where}", args).fetchone()[0]
    new = conn.execute(f"SELECT COUNT(*) FROM donors_stats {where}{' AND' if where else ' WHERE'} category='nowy'", args).fetchone()[0]
    total = conn.execute("SELECT COUNT(*) FROM donors_stats").fetchone()[0]
    new_total = conn.execute("SELECT COUNT(*) FROM donors_stats WHERE category='nowy'").fetchone()[0]
    eng = stats.engagement(conn, flt=(where, args))
    # Bez liczb studentów (LS) nie ma WZ: wtedy 3 wydziały z największą liczbą osób (``wz`` = None).
    top = [f for f in eng["faculties"] if f["wz"] is not None and f["count"] > 0][:3]         or sorted((f for f in eng["faculties"] if f["count"] > 0), key=lambda f: -f["count"])[:3]
    single = d_from is not None and d_from == d_to and not ids
    return {"scope": "day" if single else "all", "date": date, "date_from": d_from, "date_to": d_to, "partial": bool(ids) or (d_from is not None and not single),
            "registered": registered, "registered_total": total, "new": new, "new_total": new_total, "top": top,
            "wz": eng["overall"]["wz"], "wz_total": stats.engagement(conn)["overall"]["wz"],
            "game": gra_db.game_summary(conn, d_from, d_to, ids)}


@router.get("/days")
def days(_: dict = Depends(auth.require_coordinator), conn: sqlite3.Connection = Depends(db.get_db)):
    found = {config.warsaw_date(r[0]) for r in conn.execute("SELECT created_at FROM donors_stats")}
    found |= {r[0] for r in conn.execute("SELECT date FROM game_attempts")}
    found |= {config.warsaw_date(r[0]) for r in conn.execute(
        "SELECT matched_at FROM genotype_history WHERE matched_at IS NOT NULL")}
    return sorted(found, reverse=True)


def _csv(rows: list[list], header: list[str], filename: str) -> Response:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\r\n")
    w.writerow(header)
    w.writerows(rows)
    return Response("﻿" + buf.getvalue(), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="{filename}"'})


@router.get("/export-csv")
def export_csv(set: str = "punkty", date_from: str | None = None, date_to: str | None = None, booths: str = "", _: dict = Depends(auth.require_coordinator), conn: sqlite3.Connection = Depends(db.get_db)):
    """``punkty``: zgłoszenia do statystyk (id, wydział, kategoria, status, stoisko, data i godzina UTC). ``stoiska``:
    liczba zgłoszeń wg stoiska, kategorii i doby. ``zestawienie``: liczba zgłoszeń wg wydziału, kategorii i statusu
    (długi format; nieznany kod statusu = sam kod)."""
    where, args, _ids = stats.donor_filter(date_from, date_to, booths)
    if set == "zestawienie":
        names = {f["code"]: f["name"] for f in akcja_db.get_dictionary(conn)["faculties"]}
        labels = dict(config.STUDY_YEARS) | {"inny": "Inne"}
        rows = conn.execute(f"SELECT faculty, category, study_year, COUNT(*) n FROM donors_stats {where} "
                            "GROUP BY faculty, category, study_year ORDER BY faculty, category, study_year", args).fetchall()
        return _csv([[r["faculty"], names.get(r["faculty"], r["faculty"]), r["category"], r["study_year"],
                      labels.get(r["study_year"], r["study_year"]), r["n"]] for r in rows],
                    ["faculty", "faculty_name", "category", "study_year", "status_label", "count"], "statystyki-zestawienie.csv")
    if set == "stoiska":
        counts: dict[tuple[str, str, str], int] = {}
        for r in conn.execute(f"SELECT booth_id, category, created_at FROM donors_stats {where}", args):
            key = (r["booth_id"] or "", r["category"], config.warsaw_date(r["created_at"]))
            counts[key] = counts.get(key, 0) + 1
        return _csv([[*k, n] for k, n in sorted(counts.items())], ["booth_id", "category", "date", "count"],
                    "zgloszenia-wg-stoisk.csv")
    return _csv([list(r) for r in conn.execute(
        f"SELECT id,faculty,category,study_year,booth_id,created_at FROM donors_stats {where} ORDER BY id", args)],
        ["id", "faculty", "category", "study_year", "booth_id", "created_at"], "zgloszenia.csv")
