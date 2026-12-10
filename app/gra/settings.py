"""Parametry gry edytowane przez admina (globalne): szansa trafienia, wagi rzutów, pula prób, bonusy za kategorie.

W ``settings.game_params`` (JSON) leżą tylko wartości różne od domyślnych z kodu; odczyt na bieżąco, bez cache'u."""
from __future__ import annotations

import json
import sqlite3

from .. import config, db
from . import logic

SETTING_KEY = "game_params"
FIELDS = ("win_one_in", "match_weights", "daily_attempts", "bonus")


def defaults() -> dict:
    """Wartości domyślne (zawsze świeże kopie, żeby nikt nie zmienił stałych z kodu)."""
    return {"win_one_in": logic.WIN_ONE_IN,
            "match_weights": [logic.MATCH_WEIGHTS[k] for k in range(logic.LENGTH)],
            "daily_attempts": config.DAILY_ATTEMPTS,
            "bonus": dict(config.CATEGORY_BONUS)}


def params(conn: sqlite3.Connection) -> dict:
    """Obowiązujące parametry: nadpisania z bazy na wartościach domyślnych (zły JSON = domyślne)."""
    out = defaults()
    try:
        saved = json.loads(db.get_setting(conn, SETTING_KEY) or "{}")
    except ValueError:
        saved = {}
    if not isinstance(saved, dict):
        saved = {}
    for key in ("win_one_in", "match_weights", "daily_attempts"):
        if key in saved:
            out[key] = saved[key]
    if isinstance(saved.get("bonus"), dict):
        out["bonus"].update({k: v for k, v in saved["bonus"].items() if k in out["bonus"]})
    return out


def save(conn: sqlite3.Connection, values: dict) -> None:
    """Zapisuje parametry (tylko pola różne od domyślnych). Wołać w transakcji."""
    base = defaults()
    stored = {k: values[k] for k in FIELDS if values[k] != base[k]}
    db.set_setting(conn, SETTING_KEY, json.dumps(stored))
