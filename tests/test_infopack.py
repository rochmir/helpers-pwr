"""Testy infopacka dla wolontariuszy (uprawnienia, renderowanie Markdowna, obrazy)."""
from __future__ import annotations

import base64
from datetime import timedelta

import pytest

PNG_BYTES = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde"
JPG_BYTES = b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00"
WEBP_BYTES = b"RIFF\x18\x00\x00\x00WEBPVP8 \x0c\x00\x00\x000\x01\x00\x9d\x01\x2a\x01\x00\x01\x00"


@pytest.fixture(scope="module", autouse=True)
def _ensure_infopack_router():
    from app.main import app
    from app.akcja.routes import infopack

    if not any(getattr(r, "path", None) == "/api/infopack" for r in app.routes):
        app.include_router(infopack.router)


def _b64(raw: bytes) -> str:
    return base64.b64encode(raw).decode("ascii")


def test_permissions_anonymous_and_volunteer(admin, booth, other_clients):
    anon = other_clients()
    for method, path, kwargs in [
        ("GET", "/api/infopack", {}),
        ("GET", "/api/admin/infopack", {}),
        ("PUT", "/api/admin/infopack", {"json": {"body_md": "test"}}),
        ("POST", "/api/admin/infopack/preview", {"json": {"body_md": "test"}}),
        ("POST", "/api/admin/infopack/images", {"json": {"data_base64": _b64(PNG_BYTES)}}),
        ("GET", "/api/infopack/images/" + "0" * 32 + ".png", {}),
    ]:
        r = anon.request(method, path, **kwargs)
        assert r.status_code == 401, (method, path, r.status_code)

    vol = other_clients()
    r = vol.post("/api/auth/login", json={"login": "tester", "password": "tajne-haslo1"})
    assert r.status_code == 200

    assert vol.get("/api/infopack").status_code == 200
    assert vol.get("/api/admin/infopack").status_code == 403
    assert vol.put("/api/admin/infopack", json={"body_md": "x"}).status_code == 403
    assert vol.post("/api/admin/infopack/preview", json={"body_md": "x"}).status_code == 403
    assert vol.post("/api/admin/infopack/images", json={"data_base64": _b64(PNG_BYTES)}).status_code == 403


def test_save_render_escaping_and_updated_at(admin, booth, other_clients, monkeypatch):
    from app import config

    base = config.now()
    t1 = base + timedelta(seconds=10)
    t2 = base + timedelta(seconds=70)
    current = [t1]
    monkeypatch.setattr(config, "now", lambda: current[0])

    vol = other_clients()
    assert vol.post("/api/auth/login", json={"login": "tester", "password": "tajne-haslo1"}).status_code == 200

    assert vol.get("/api/infopack").json() == {"html": "", "updated_at": None}
    assert admin.get("/api/admin/infopack").json() == {"body_md": "", "updated_at": None}

    md = "# Zasady stoiska\n\n**Ważne** <script>alert(1)</script> [link](https://example.com)"
    r1 = admin.put("/api/admin/infopack", json={"body_md": md})
    assert r1.status_code == 200
    d1 = r1.json()
    assert d1["body_md"] == md
    assert d1["updated_at"] == config.iso(t1)

    # Ponowny zapis identycznej treści nie zmienia updated_at (nawet gdy zegar poszedł do przodu).
    current[0] = t2
    r2 = admin.put("/api/admin/infopack", json={"body_md": md})
    assert r2.status_code == 200
    assert r2.json()["updated_at"] == config.iso(t1)

    # Zmiana treści aktualizuje updated_at.
    md2 = md + "\n\nNowy akapit"
    r3 = admin.put("/api/admin/infopack", json={"body_md": md2})
    assert r3.status_code == 200
    assert r3.json()["updated_at"] == config.iso(t2)

    # Wolontariusz widzi wyrenderowany HTML z escapowanym surowym HTML-em.
    view = vol.get("/api/infopack").json()
    assert view["updated_at"] == config.iso(t2)
    assert "<h1>Zasady stoiska</h1>" in view["html"]
    assert "<strong>Ważne</strong>" in view["html"]
    assert "<script>" not in view["html"]
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in view["html"]

    # Podgląd admina działa tak samo.
    prev = admin.post("/api/admin/infopack/preview", json={"body_md": "A <img src=x onerror=alert(1)>"})
    assert prev.status_code == 200
    assert "<img" not in prev.json()["html"]
    assert "&lt;img" in prev.json()["html"]

    # Limit długości treści.
    too_long = admin.put("/api/admin/infopack", json={"body_md": "a" * 200_001})
    assert too_long.status_code == 422


def test_image_upload_validation_and_fetch(admin, booth, other_clients, tmp_path):
    vol = other_clients()
    assert vol.post("/api/auth/login", json={"login": "tester", "password": "tajne-haslo1"}).status_code == 200

    # Poprawny PNG
    r = admin.post("/api/admin/infopack/images", json={"filename": "mapa.png", "data_base64": _b64(PNG_BYTES)})
    assert r.status_code == 201
    data = r.json()
    assert data["url"].startswith("/api/infopack/images/") and data["url"].endswith(".png")
    assert data["markdown"] == f"![opis]({data['url']})"

    fname = data["url"].rsplit("/", 1)[1]
    assert (tmp_path / "infopack" / fname).is_file()

    # Wolontariusz pobiera obrazek z poprawnym typem MIME
    img_r = vol.get(data["url"])
    assert img_r.status_code == 200
    assert img_r.headers["content-type"] == "image/png"
    assert img_r.content == PNG_BYTES

    # JPEG i WebP też są akceptowane
    r_jpg = admin.post("/api/admin/infopack/images", json={"data_base64": _b64(JPG_BYTES)})
    assert r_jpg.status_code == 201
    assert vol.get(r_jpg.json()["url"]).headers["content-type"] == "image/jpeg"

    r_webp = admin.post("/api/admin/infopack/images", json={"data_base64": _b64(WEBP_BYTES)})
    assert r_webp.status_code == 201
    assert vol.get(r_webp.json()["url"]).headers["content-type"] == "image/webp"

    # SVG i śmieci są odrzucane
    svg = b'<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"></svg>'
    assert admin.post("/api/admin/infopack/images", json={"data_base64": _b64(svg)}).status_code == 422
    assert admin.post("/api/admin/infopack/images", json={"data_base64": _b64(b"not an image")}).status_code == 422
    assert admin.post("/api/admin/infopack/images", json={"data_base64": "!!!not-base64!!!"}).status_code == 422
    assert admin.post("/api/admin/infopack/images", json={"data_base64": ""}).status_code == 422

    # Limit 3 MB
    oversized = PNG_BYTES + b"\x00" * 3_000_000
    assert admin.post("/api/admin/infopack/images", json={"data_base64": _b64(oversized)}).status_code == 422


def test_image_path_traversal_rejected(admin, booth, other_clients):
    vol = other_clients()
    assert vol.post("/api/auth/login", json={"login": "tester", "password": "tajne-haslo1"}).status_code == 200

    for bad in [
        "../dkms.db",
        "..%2Fdkms.db",
        "..\\dkms.db",
        "not-hex.png",
        "0" * 32 + ".svg",
        "0" * 32 + ".png",
    ]:
        assert vol.get(f"/api/infopack/images/{bad}").status_code == 404
        assert admin.get(f"/api/infopack/images/{bad}").status_code == 404
