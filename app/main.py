"""Aplikacja FastAPI: routery, nagłówki bezpieczeństwa, strony statyczne."""
from __future__ import annotations

import logging
import os
import re
from contextlib import asynccontextmanager

from urllib.parse import quote

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from . import auth, config, db, pages
from .pages import STATIC_DIR, VERSIONED_PREFIX
from .akcja.routes import accounts, admin, cup, dayclose, infopack, legal, login, misc, partners, stats, volunteer
from .akcja.routes import test as akcja_test
from .gra import db as gra_db
from .gra.routes import admin as gra_admin, game
from .gra.routes import test as gra_test

log = logging.getLogger("helpersi")

CSP = ("default-src 'self'; script-src 'self'; "
       "frame-src 'none'; img-src 'self' data: blob:; "
       "style-src 'self' 'unsafe-inline'; connect-src 'self'; font-src 'self'; "
       "frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
MUTATING = {"POST", "PUT", "PATCH", "DELETE"}
SCREEN_PATHS = ("/ekran/", "/zajecia/", "/prezentacja/")


@asynccontextmanager
async def lifespan(_: FastAPI):
    db.init_db()
    if not config.admin_secret():
        log.warning("Brak ADMIN_SECRET — konto awaryjne admin jest niedostępne.")
    if not config.legal_contact():
        log.warning("Brak LEGAL_CONTACT, dokumenty prawne pokażą „[do uzupełnienia]” w miejscu kontaktu.")
    yield


app = FastAPI(title="helpersi-pwr", lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    is_api = request.url.path.startswith("/api/")
    if is_api and request.method in MUTATING and \
            not request.headers.get("content-type", "").lower().startswith("application/json"):
        response = JSONResponse({"detail": "Wymagany nagłówek Content-Type: application/json."}, status_code=415)
    else:
        response = await call_next(request)
    if is_api:
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
        response.headers["Pragma"] = "no-cache"
    elif request.url.path.startswith(VERSIONED_PREFIX) and not config.dev_no_cache():
        # Adres zawiera hash zawartości statyk — można cache'ować na stałe.
        response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
    else:
        # Strony i statyki: zawsze rewalidacja (ETag), żeby Cloudflare/przeglądarka nie trzymały starych wersji.
        response.headers["Cache-Control"] = "no-cache"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "same-origin"
    if request.url.path.startswith(SCREEN_PATHS):
        # token w adresie ekranu: bez cache, bez Referer, bez indeksowania
        response.headers["Cache-Control"] = "no-store"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Robots-Tag"] = "noindex"
    response.headers["Content-Security-Policy"] = CSP
    return response


@app.exception_handler(RequestValidationError)
async def validation_error(_: Request, exc: RequestValidationError):
    loc = [str(p) for p in exc.errors()[0]["loc"] if p not in ("body", "query")] if exc.errors() else []
    field = f" w polu „{'.'.join(loc)}”" if loc else ""
    return JSONResponse({"detail": f"Niepoprawne dane{field}."}, status_code=422)


for module in (misc, game, login, volunteer, cup, stats, partners, admin, gra_admin, legal, accounts, infopack, dayclose):
    app.include_router(module.router)
app.include_router(legal.admin_router)
if os.environ.get("TEST_TOOLS") == "1":  # narzędzia testowe tylko lokalnie/w testach (domyślnie wyłączone)
    app.include_router(gra_test.router)
    app.include_router(akcja_test.router)

# --- strony ---------------------------------------------------------------------
PAGES = {"/": "index.html", "/graj": "graj.html", "/login": "login.html", "/potwierdz": "potwierdz.html",
         "/statystyki": "statystyki.html"}


def _page(filename: str):
    def handler():
        return pages.render(filename)
    return handler


for url, filename in PAGES.items():
    app.add_api_route(url, _page(filename), methods=["GET"], include_in_schema=False)


@app.get("/bitwa", include_in_schema=False)
@app.get("/puchar", include_in_schema=False)
def old_cup():
    """Puchar Dawcy PWr odwołany: Wskaźnik Zaangażowania wydziałów jest na /statystyki."""
    return RedirectResponse("/statystyki", status_code=301)


@app.get("/admin", include_in_schema=False)
@app.get("/wolontariusz", include_in_schema=False)
def old_panels():
    return RedirectResponse("/login", status_code=302)


_stoisko = _page("stoisko.html")


# Przeglądarki i systemy często pytają o /favicon.ico wprost.
@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return FileResponse(STATIC_DIR / "brand" / "favicon-32.png", media_type="image/png")


@app.get("/stoisko/{booth_id}", include_in_schema=False)
def stoisko(booth_id: str, staff: dict | None = Depends(auth.optional_staff)):
    """Ekran stoiska z kodem QR do gry: tylko dla zalogowanego personelu (wolontariusz / admin)."""
    if not re.fullmatch(r"[a-z0-9]{1,20}", booth_id):
        raise HTTPException(404, "Nie znaleziono strony.")
    if staff is None:
        return RedirectResponse("/login?next=" + quote(f"/stoisko/{booth_id}", safe=""), status_code=303)
    return _stoisko()


def _screen_booth(screen_token: str) -> bool:
    conn = db.connect()
    try:
        return gra_db.booth_by_screen_token(conn, screen_token) is not None
    finally:
        conn.close()


@app.get("/ekran/{screen_token}", include_in_schema=False)
def ekran(screen_token: str):
    """Publiczny ekran stoiska pod stałym linkiem (bez logowania). Zły token = 404."""
    if not _screen_booth(screen_token):
        raise HTTPException(404, "Nie znaleziono strony.")
    return _stoisko()


@app.get("/prezentacja/{screen_token}", include_in_schema=False)
@app.get("/zajecia/{screen_token}", include_in_schema=False)
def zajecia(screen_token: str):
    """Ekran Prezentacji (dawniej Zajęcia; /zajecia/ to stare linki) pod łatwym kodem (bez logowania) dla wolontariusza, który wpisuje go na komputerze wykładowcy.
    Ten sam ekran co /ekran/{kod}; kod innego stanowiska albo zły kod = 404."""
    conn = db.connect()
    try:
        booth = gra_db.booth_by_screen_token(conn, screen_token)
    finally:
        conn.close()
    if booth is None or not booth["is_lecture"]:
        raise HTTPException(404, "Nie znaleziono strony.")
    return _stoisko()


# Statyki z wersją w ścieżce (strony HTML odwołują się tylko do nich); stary hash też działa,
# ale dostaje bieżące pliki — po przebudowie nowe strony i tak wskazują nowy hash.
app.mount("/static/v/{version}", StaticFiles(directory=STATIC_DIR, check_dir=False), name="static_v")
app.mount("/static", StaticFiles(directory=STATIC_DIR, check_dir=False), name="static")
