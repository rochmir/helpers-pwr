"""Konta wolontariuszy z listy e-maili: wspólne hasło startowe, jego przywracanie i zmiana własnego hasła."""
from __future__ import annotations

import re
import sqlite3

from argon2.exceptions import InvalidHashError, VerifyMismatchError
from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field

from ... import auth, config, db

router = APIRouter()
# bez „/” i spacji: e-mail jest też fragmentem adresu w /api/admin/volunteers/{login}
EMAIL_RE = re.compile(r"^[a-z0-9._%+-]{1,64}@[a-z0-9-]+(\.[a-z0-9-]+)+$")
DEFAULT_KEY = "default_password_hash"
PASSWORD_MIN = 8
NO_DEFAULT = "Najpierw ustaw hasło startowe."


class EmailsIn(BaseModel):
    text: str = Field(max_length=100_000)
    apply: bool = False


class DefaultPasswordIn(BaseModel):
    password: str = Field(max_length=256)


class ChangePasswordIn(BaseModel):
    current: str = Field("", max_length=256)
    new: str = Field(max_length=256)


def parse_emails(text: str) -> tuple[list[str], list[str]]:
    """Wklejka z Excela (adres w wierszu; dopuszczamy też tabulatory, przecinki, średniki) -> (adresy, odrzucone).
    Bez powtórzeń, małymi literami; puste komórki i nagłówek bez „@” z pierwszego wiersza pomijamy po cichu."""
    good: dict[str, None] = {}
    bad: list[str] = []
    for n, line in enumerate(text.lstrip("﻿").splitlines()):
        for cell in re.split(r"[\t,;]", line):
            value = cell.strip().strip("<>\"'").lower()
            if not value or (n == 0 and "@" not in value and "." not in value):
                continue
            if EMAIL_RE.match(value) and len(value) <= 254:
                good[value] = None
            else:
                bad.append(cell.strip()[:80])
    return list(good), bad


def _default_hash(conn: sqlite3.Connection) -> str:
    return db.get_setting(conn, DEFAULT_KEY)


@router.get("/api/admin/default-password")
def default_password_state(_: dict = Depends(auth.require_admin), conn: sqlite3.Connection = Depends(db.get_db)):
    return {"set": bool(_default_hash(conn))}


@router.put("/api/admin/default-password")
def set_default_password(body: DefaultPasswordIn, _: dict = Depends(auth.require_admin),
                         conn: sqlite3.Connection = Depends(db.get_db)):
    """Nowe hasło startowe; trafia też na konta, które nie ustawiły jeszcze własnego (``must_change=1``)."""
    if len(body.password) < PASSWORD_MIN:
        raise HTTPException(422, f"Hasło musi mieć co najmniej {PASSWORD_MIN} znaków.")
    hashed = db.hasher.hash(body.password)
    with db.tx(conn):
        db.set_setting(conn, DEFAULT_KEY, hashed)
        n = conn.execute("UPDATE volunteers SET password_hash=? WHERE must_change=1", (hashed,)).rowcount
    return {"set": True, "updated_accounts": n}


@router.put("/api/admin/volunteer-emails")
def sync_emails(body: EmailsIn, _: dict = Depends(auth.require_admin), conn: sqlite3.Connection = Depends(db.get_db)):
    """Lista = stan kont e-mailowych: nowe adresy dostają konto z hasłem startowym, brakujące są usuwane.
    Konta spoza listy (pseudonimy, administratorzy) zostają. ``apply=false`` to tylko podgląd."""
    emails, invalid = parse_emails(body.text)
    if not emails:
        raise HTTPException(422, "Nie znaleziono żadnego poprawnego adresu e-mail.")
    with db.tx(conn):
        rows = conn.execute("SELECT login, role, from_list FROM volunteers").fetchall()
        existing = {r["login"] for r in rows}
        wanted = set(emails)
        add = [e for e in emails if e not in existing]
        remove = sorted(r["login"] for r in rows
                        if r["from_list"] and r["role"] == "volunteer" and r["login"] not in wanted)
        if body.apply:
            if invalid and remove:
                raise HTTPException(422, "Popraw odrzucone wpisy przed zapisem, bo lista usuwa konta: "
                                    + ", ".join(invalid[:10]))
            hashed = _default_hash(conn)
            if add and not hashed:
                raise HTTPException(409, NO_DEFAULT)
            ts = config.now_iso()
            conn.executemany("INSERT INTO volunteers(login,password_hash,created_at,role,must_change,from_list) "
                             "VALUES(?,?,?,'volunteer',1,1)", [(e, hashed, ts) for e in add])
            conn.executemany("DELETE FROM volunteers WHERE login=?", [(e,) for e in remove])
    return {"applied": body.apply, "add": add, "remove": remove, "keep": len(wanted & existing), "invalid": invalid}


@router.post("/api/admin/volunteers/{login}/default-password")
def restore_default(login: str, _: dict = Depends(auth.require_admin), conn: sqlite3.Connection = Depends(db.get_db)):
    login = login.strip().lower()
    with db.tx(conn):
        hashed = _default_hash(conn)
        if not hashed:
            raise HTTPException(409, NO_DEFAULT)
        if conn.execute("SELECT 1 FROM volunteers WHERE login=? AND role!='volunteer'", (login,)).fetchone():
            raise HTTPException(409, "Konto administratora ani koordynatora nie może mieć hasła startowego. Zmień najpierw rangę.")
        if conn.execute("UPDATE volunteers SET password_hash=?, must_change=1 WHERE login=?",
                        (hashed, login)).rowcount == 0:
            raise HTTPException(404, "Nie ma takiego konta.")
    auth.throttle.reset("vol:" + login)
    return {"ok": True}


def _matches(hashed: str, password: str) -> bool:
    try:
        return db.hasher.verify(hashed, password)
    except (VerifyMismatchError, InvalidHashError):
        return False


@router.post("/api/auth/password")
def change_password(body: ChangePasswordIn, response: Response, staff: dict = Depends(auth.any_staff),
                    conn: sqlite3.Connection = Depends(db.get_db)):
    """Zmiana własnego hasła. Przy wymuszonej (pierwsze logowanie) obecnego hasła nie pytamy drugi raz."""
    if staff["login"] == auth.ADMIN_LOGIN:
        raise HTTPException(409, "Hasło konta awaryjnego zmienia się w konfiguracji serwera.")
    if len(body.new) < PASSWORD_MIN:
        raise HTTPException(422, f"Hasło musi mieć co najmniej {PASSWORD_MIN} znaków.")
    current_hash = conn.execute("SELECT password_hash FROM volunteers WHERE login=?",
                                (staff["login"],)).fetchone()["password_hash"]
    if not staff["must_change"]:
        key = "pwd:" + staff["login"]
        auth.throttle.check(key)
        if not _matches(current_hash, body.current):
            auth.throttle.fail(key)
            raise HTTPException(403, "Obecne hasło jest błędne.")
    default = _default_hash(conn)
    if _matches(current_hash, body.new) or (default and _matches(default, body.new)):
        raise HTTPException(422, "Nowe hasło musi być inne niż obecne i startowe.")
    hashed = db.hasher.hash(body.new)
    conn.execute("UPDATE volunteers SET password_hash=?, must_change=0 WHERE login=?", (hashed, staff["login"]))
    auth.set_staff_cookie(response, staff["role"],
                          {"login": staff["login"], "ph": auth.hash_tag(hashed), "booth": staff["booth"]})
    return {"ok": True}
