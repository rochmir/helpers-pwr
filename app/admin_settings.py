"""Wspólne dla formularzy ustawień admina (akcja i gra): terminy z regulaminów i link do Facebooka."""
from __future__ import annotations

import sqlite3

from fastapi import HTTPException

from . import config, db

CONTEST_DEADLINE_LABEL = "Koniec przyjmowania zgłoszeń do konkursu"


def local_minute(dt) -> str:
    return dt.astimezone(config.TZ).strftime("%Y-%m-%dT%H:%M")


def deadline_view(conn: sqlite3.Connection, key: str, effective, default) -> dict:
    """Termin do panelu: obowiązujący (czas Warsaw, do ``datetime-local``), domyślny z env/kodu i czy jest nadpisany."""
    return {"value": local_minute(effective), "default": local_minute(default),
            "custom": bool(db.get_setting(conn, key))}


def contest_deadline_view(conn: sqlite3.Connection) -> dict:
    return deadline_view(conn, "contest_deadline", config.contest_deadline(),
                         config.env_deadline("CONTEST_DEADLINE", config.DEFAULT_CONTEST_DEADLINE))


def normalize_deadline(raw: str | None, label: str) -> str:
    """Pusty = powrót do wartości domyślnej (env); inaczej poprawna data i godzina, zapis w czasie Warsaw z dokładnością do minuty."""
    if raw is None or not raw.strip():
        return ""
    dt = config.parse_deadline(raw)
    if dt is None:
        raise HTTPException(422, f"{label}: niepoprawna data i godzina.")
    return local_minute(dt)


def normalize_facebook_url(raw: str) -> str:
    """Pusty albo adres https:// bez spacji."""
    url = raw.strip()
    if url and (not url.startswith("https://") or len(url) <= 8 or any(c.isspace() for c in url)):
        raise HTTPException(422, "Link do Facebooka musi zaczynać się od https://.")
    return url
