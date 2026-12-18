"""Testy ukryte: losowe wersje, zera na początku i na końcu."""
import random

from rozwiazanie import porownaj_wersje


def wzor(a, b):
    x = [int(p) for p in a.split(".")]
    y = [int(p) for p in b.split(".")]
    n = max(len(x), len(y))
    x += [0] * (n - len(x))
    y += [0] * (n - len(y))
    return (x > y) - (x < y)


def test_losowe():
    rng = random.Random(23)
    czesci = ["0", "00", "1", "01", "2", "9", "10", "100"]
    for _ in range(2000):
        a = ".".join(rng.choice(czesci) for _ in range(rng.randint(1, 4)))
        b = ".".join(rng.choice(czesci) for _ in range(rng.randint(1, 4)))
        assert porownaj_wersje(a, b) == wzor(a, b), (a, b)


def test_zera_na_koncu():
    assert porownaj_wersje("1.0.0.0", "1") == 0
    assert porownaj_wersje("1.0.0.1", "1") == 1
