"""Testy ukryte: losowe teksty z interpunkcją, wielkimi literami, polskimi znakami i cyframi."""
import random

from rozwiazanie import czy_palindrom


def wzor(t):
    z = [c.lower() for c in t if c.isalnum()]
    return z == z[::-1]


def test_losowe():
    rng = random.Random(20)
    for _ in range(2000):
        t = "".join(rng.choice("aAbł Ł1,.!") for _ in range(rng.randint(0, 8)))
        if rng.random() < 0.3:
            t = t + t[::-1]
        assert czy_palindrom(t) == wzor(t), t


def test_polskie_litery():
    assert czy_palindrom("Łoł") is True
    assert czy_palindrom("Ala ma kota") is False
