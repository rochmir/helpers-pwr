"""Narzędzia testowe admina (/api/admin/test/*) dla akcji: sztuczne zgłoszenia do statystyk."""
from __future__ import annotations

import random
import sqlite3

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from ... import auth, config, db
from .. import db as akcja_db
from .admin import DATE_RE

router = APIRouter(prefix="/api/admin/test")


class FakeIn(BaseModel):
    count: int = Field(ge=1, le=500)
    booth_id: str | None = Field(None, max_length=40)
    date: str | None = Field(None, max_length=10)


@router.post("/fake-registrations")
def fake_registrations(body: FakeIn, _: dict = Depends(auth.require_admin),
                       conn: sqlite3.Connection = Depends(db.get_db)):
    if body.date is not None and not DATE_RE.match(body.date):
        raise HTTPException(422, "Data w formacie RRRR-MM-DD.")
    with db.tx(conn):
        booths = [r[0] for r in conn.execute("SELECT id FROM booths WHERE is_lecture=0")]  # na Zajęciach nie ma tokenów
        if not booths:
            raise HTTPException(409, "Brak stoisk. Najpierw utwórz stoisko.")
        if body.booth_id is not None and body.booth_id not in booths:
            raise HTTPException(404, "Nie ma takiego stoiska.")
        codes = [f["code"] for f in akcja_db.get_dictionary(conn)["faculties"]]
        years = [c for c, _ in config.STUDY_YEARS]
        # Głos (donors_stats) jak po prawdziwym głosowaniu: losowa kategoria (70/20/10), rok i stoisko; bez sesji.
        stamp = config.now_iso() if body.date is None else config.noon_iso(body.date)
        for _ in range(body.count):
            bid = body.booth_id or random.choice(booths)
            category = random.choices(config.CUP_CATEGORIES, weights=(70, 20, 10))[0]
            conn.execute("INSERT INTO donors_stats(faculty,created_at,category,study_year,booth_id) VALUES(?,?,?,?,?)",
                         (random.choice(codes), stamp, category, random.choice(years), bid))
    return {"created": body.count}
