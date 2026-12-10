import random
from collections import Counter

from app.gra import logic as game


def count_matches(a: str, b: str) -> int:
    return sum(1 for x, y in zip(a, b) if x == y)


def test_make_match_exact_positions():
    rng = random.Random(1)
    for _ in range(2000):
        target = game.random_genotype(rng)
        k = rng.choice(list(game.MATCH_WEIGHTS))
        out = game.make_match(target, k, rng)
        assert len(out) == game.LENGTH and set(out) <= set(game.ALPHABET)
        assert count_matches(target, out) == k


def test_weight_distribution():
    rng = random.Random(2)
    n = 20000
    c = Counter(game.pick_matches(rng) for _ in range(n))
    total = sum(game.MATCH_WEIGHTS.values())
    for k, w in game.MATCH_WEIGHTS.items():
        assert abs(c[k] / n - w / total) < 0.02, (k, c[k] / n)
    assert set(c) == set(game.MATCH_WEIGHTS)


def test_roll_never_full_match():
    rng = random.Random(3)
    for _ in range(500):
        k, g = game.roll("0123012301", rng)
        assert 0 <= k <= 9 and count_matches("0123012301", g) == k


def test_new_genotype_unique():
    rng = random.Random(4)
    taken = set()
    for _ in range(300):
        g = game.new_genotype(lambda x: x in taken, rng)
        assert g not in taken
        taken.add(g)


def test_new_genotype_retries_when_taken():
    rng = random.Random(5)
    first = game.random_genotype(random.Random(5))
    g = game.new_genotype(lambda x: x == first, rng)
    assert g != first
