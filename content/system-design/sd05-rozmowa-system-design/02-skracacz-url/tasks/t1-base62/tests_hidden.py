"""Testy ukryte: porównanie z niezależną wersją rekurencyjną, losowe liczby, granice długości kodu."""
import random

import pytest

from rozwiazanie import dekoduj, koduj

ZNAKI = [str(c) for c in range(10)] + [chr(ord("a") + i) for i in range(26)] + [chr(ord("A") + i) for i in range(26)]


def wzor_koduj(n):
    """Niezależna wersja: rekurencja zamiast pętli."""
    return ZNAKI[n] if n < 62 else wzor_koduj(n // 62) + ZNAKI[n % 62]


def wzor_dekoduj(kod):
    return sum(ZNAKI.index(z) * 62 ** i for i, z in enumerate(reversed(kod)))


def test_male_liczby_po_kolei():
    for n in range(5000):
        k = koduj(n)
        assert k == wzor_koduj(n), n
        assert dekoduj(k) == n


def test_losowe_duze():
    rng = random.Random(501)
    for _ in range(2000):
        n = rng.randrange(10 ** rng.randint(1, 40))
        k = koduj(n)
        assert k == wzor_koduj(n), n
        assert dekoduj(k) == n
        assert set(k) <= set(ZNAKI)


def test_granice_dlugosci():
    for d in range(1, 9):
        assert koduj(62 ** d - 1) == "Z" * d
        assert koduj(62 ** d) == "1" + "0" * d
        assert dekoduj("Z" * d) == 62 ** d - 1


def test_losowe_dekodowanie_z_zerami_wiodacymi():
    rng = random.Random(502)
    for _ in range(1000):
        kod = "".join(rng.choice(ZNAKI) for _ in range(rng.randint(1, 12)))
        assert dekoduj(kod) == wzor_dekoduj(kod), kod


def test_bledy():
    with pytest.raises(ValueError):
        koduj(-5)
    for zly in ["", " ", "a b", "abc!", "ą", "12_3", "-1"]:
        with pytest.raises(ValueError):
            dekoduj(zly)
