"""Infopack dla wolontariuszy: treść Markdown w settings oraz obrazy w DATA_DIR/infopack."""
from __future__ import annotations

import base64
import binascii
import re
import secrets
import sqlite3

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field

from ... import auth, config, db, legal

router = APIRouter()

KEY_MD = "infopack_md"
KEY_UPDATED = "infopack_updated_at"
MAX_BODY_CHARS = 200_000
MAX_IMAGE_BYTES = 3_000_000
FILE_RE = re.compile(r"^[0-9a-f]{32}\.(png|jpg|webp)$")
MEDIA_TYPES = {"png": "image/png", "jpg": "image/jpeg", "webp": "image/webp"}


class InfopackIn(BaseModel):
    body_md: str = Field(max_length=MAX_BODY_CHARS)


class ImageIn(BaseModel):
    data_base64: str = Field(max_length=4_200_000)
    filename: str | None = Field(default=None, max_length=120)


def infopack_dir():
    path = config.data_dir() / "infopack"
    path.mkdir(exist_ok=True)
    return path


def sniff(raw: bytes) -> str | None:
    """Rozszerzenie wg sygnatury pliku (PNG, JPEG, WebP; bez SVG)."""
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if raw.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
        return "webp"
    return None


@router.get("/api/infopack")
def get_infopack(_: dict = Depends(auth.require_volunteer), conn: sqlite3.Connection = Depends(db.get_db)):
    body_md = db.get_setting(conn, KEY_MD)
    updated_at = db.get_setting(conn, KEY_UPDATED) or None
    return {"html": legal.render_markdown(body_md), "updated_at": updated_at}


@router.get("/api/admin/infopack")
def admin_get_infopack(_: dict = Depends(auth.require_admin), conn: sqlite3.Connection = Depends(db.get_db)):
    return {
        "body_md": db.get_setting(conn, KEY_MD),
        "updated_at": db.get_setting(conn, KEY_UPDATED) or None,
    }


@router.put("/api/admin/infopack")
def admin_put_infopack(body: InfopackIn, _: dict = Depends(auth.require_admin),
                       conn: sqlite3.Connection = Depends(db.get_db)):
    new_md = body.body_md.replace("\r\n", "\n")
    with db.tx(conn):
        old_md = db.get_setting(conn, KEY_MD)
        updated_at = db.get_setting(conn, KEY_UPDATED) or None
        if new_md != old_md:
            updated_at = config.now_iso()
            db.set_setting(conn, KEY_MD, new_md)
            db.set_setting(conn, KEY_UPDATED, updated_at)
    return {"body_md": new_md, "updated_at": updated_at}


@router.post("/api/admin/infopack/preview")
def admin_preview_infopack(body: InfopackIn, _: dict = Depends(auth.require_admin)):
    return {"html": legal.render_markdown(body.body_md.replace("\r\n", "\n"))}


@router.post("/api/admin/infopack/images", status_code=201)
def admin_upload_image(body: ImageIn, _: dict = Depends(auth.require_admin)):
    try:
        raw = base64.b64decode(body.data_base64, validate=True)
    except (binascii.Error, ValueError):
        raise HTTPException(422, "Niepoprawny plik.")
    if not raw or len(raw) > MAX_IMAGE_BYTES:
        raise HTTPException(422, "Plik może mieć do 3 MB.")
    ext = sniff(raw)
    if ext is None:
        raise HTTPException(422, "Dozwolone pliki: PNG, JPG, WebP.")
    filename = f"{secrets.token_hex(16)}.{ext}"
    (infopack_dir() / filename).write_bytes(raw)
    url = f"/api/infopack/images/{filename}"
    return {"url": url, "markdown": f"![opis]({url})"}


@router.get("/api/infopack/images/{filename}", include_in_schema=False)
def infopack_image(filename: str, _: dict = Depends(auth.require_volunteer)):
    if not FILE_RE.match(filename):
        raise HTTPException(404, "Nie znaleziono pliku.")
    path = infopack_dir() / filename
    if not path.is_file():
        raise HTTPException(404, "Nie znaleziono pliku.")
    return Response(path.read_bytes(), media_type=MEDIA_TYPES[filename.rsplit(".", 1)[1]])
