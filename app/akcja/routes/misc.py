"""Konfiguracja publiczna, lista stoisk, kod QR, healthcheck."""
from __future__ import annotations

import io
import sqlite3

import segno
from fastapi import APIRouter, Depends, HTTPException, Response

from ... import config, db, legal
from ...gra import settings as gra_settings
from .. import db as akcja_db

router = APIRouter()


@router.get("/healthz")
def healthz():
    return {"ok": True}


@router.get("/api/config")
def get_config(conn: sqlite3.Connection = Depends(db.get_db)):
    p = gra_settings.params(conn)
    return {"public_url": config.public_url(), "facebook_url": db.get_setting(conn, "facebook_url") or None,
            "legal_updated_at": legal.consent_updated_at(conn),
            "cup_deadline": config.iso(config.cup_deadline()), "contest_deadline": config.iso(config.contest_deadline()),
            "game": {"win_one_in": p["win_one_in"], "daily_attempts": p["daily_attempts"], "bonus": p["bonus"]}}


@router.get("/api/qr.svg")
def qr_svg(path: str):
    if not path.startswith("/") or path.startswith("//") or len(path) > 200:
        raise HTTPException(400, "Niepoprawna ścieżka.")
    buf = io.BytesIO()
    segno.make(config.public_url() + path, error="m").save(buf, kind="svg", scale=8, border=2)
    return Response(buf.getvalue(), media_type="image/svg+xml")


@router.get("/api/booths")
def booth_list(conn: sqlite3.Connection = Depends(db.get_db)):
    """Publiczna lista stoisk (id i nazwa) do wyboru przy logowaniu wolontariusza; bez stanowiska „Zajęcia”."""
    return [{"id": r["id"], "name": r["name"]} for r in conn.execute("SELECT id, name FROM booths WHERE is_lecture=0 ORDER BY name, id")]


@router.get("/api/booths/public")
def booths_public(conn: sqlite3.Connection = Depends(db.get_db)):
    """Publiczne terminy stanowisk (bez genotypów i tokenów). Stoiska po ``date_to`` są ukryte. ``hours`` stoiska:
    jego własne godziny albo None (obowiązują wspólne ``hours``)."""
    today = config.today()
    rows = conn.execute(
        "SELECT building, name, date_from, date_to, hours FROM booths WHERE is_lecture=0 AND (date_to IS NULL OR date_to >= ?) "
        "ORDER BY date_from IS NULL, date_from, building, name", (today,))
    return {"booths": [{"building": r["building"], "name": r["name"], "date_from": r["date_from"],
                        "date_to": r["date_to"], "hours": r["hours"]} for r in rows], "hours": akcja_db.get_booth_hours(conn)}
