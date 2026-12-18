"""Testy ukryte: losowe teksty, remisy, wielkie litery."""
import random

from rozwiazanie import najczestsze_tokeny


def wzor(tekst, k):
    licz = {}
    for s in tekst.lower().split():
        licz[s] = licz.get(s, 0) + 1
    return sorted(licz, key=lambda s: (-licz[s], s))[:k]


def test_losowe():
    rng = random.Random(11)
    slowa = ["kot", "Kot", "pies", "ala", "b", "a", "zebra", "ZEBRA"]
    for _ in range(400):
        tekst = " ".join(rng.choice(slowa) for _ in range(rng.randint(0, 12)))
        k = rng.randint(1, 6)
        assert najczestsze_tokeny(tekst, k) == wzor(tekst, k), (tekst, k)


def test_k_wieksze_niz_liczba_slow():
    assert najczestsze_tokeny("x y", 10) == ["x", "y"]
