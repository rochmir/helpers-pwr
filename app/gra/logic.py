"""Logika genotypów — czysta, bez bazy; losowość wstrzykiwana (``rng``) na potrzeby testów."""
from __future__ import annotations

import random
import secrets
from typing import Callable

ALPHABET = "0123"
LENGTH = 10
# k zgodnych pozycji -> waga w procentach: 0..8 to krzywa Gaussa ze szczytem w 5, 9 osobno (10/10: WIN_ONE_IN)
MATCH_WEIGHTS = {0: 1, 1: 3, 2: 6, 3: 12, 4: 17, 5: 21, 6: 17, 7: 12, 8: 6, 9: 5}
WIN_ONE_IN = 300


def random_genotype(rng: random.Random) -> str:
    return "".join(rng.choice(ALPHABET) for _ in range(LENGTH))


def new_genotype(taken: Callable[[str], bool], rng: random.Random | None = None) -> str:
    """Losuje genotyp, którego ``taken`` nie zna (unikalny względem historii)."""
    rng = rng or random.SystemRandom()
    while True:
        g = random_genotype(rng)
        if not taken(g):
            return g


def pick_matches(rng: random.Random, weights: list[int] | None = None) -> int:
    """Liczba zgodnych pozycji; ``weights`` to 10 wag (indeks = k), domyślnie ``MATCH_WEIGHTS``."""
    if weights is None:
        weights = [MATCH_WEIGHTS[k] for k in range(LENGTH)]
    return rng.choices(range(len(weights)), weights=weights)[0]


def make_match(target: str, k: int, rng: random.Random) -> str:
    """Ciąg zgodny z ``target`` na dokładnie ``k`` losowych pozycjach (reszta: inny symbol)."""
    same = set(rng.sample(range(len(target)), k))
    out = []
    for i, ch in enumerate(target):
        if i in same:
            out.append(ch)
        else:
            out.append(rng.choice([c for c in ALPHABET if c != ch]))
    return "".join(out)


def is_win(one_in: int = WIN_ONE_IN, rng: random.Random | None = None) -> bool:
    """Szansa 1/``one_in`` (domyślnie 1/300) na trafienie całego genotypu."""
    if rng is not None:
        return rng.randrange(one_in) == 0
    return secrets.randbelow(one_in) == 0


def roll(target: str, rng: random.Random | None = None, weights: list[int] | None = None) -> tuple[int, str]:
    """Zwykły (nie-wygrywający) rzut: (liczba zgodnych pozycji, genotyp gracza)."""
    rng = rng or random.SystemRandom()
    k = pick_matches(rng, weights)
    return k, make_match(target, k, rng)
