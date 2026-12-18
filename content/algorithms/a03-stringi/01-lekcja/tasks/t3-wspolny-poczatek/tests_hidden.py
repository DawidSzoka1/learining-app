"""Testy ukryte: porównanie z os.path.commonprefix (który też porównuje znak po znaku)."""
import os
import random

from rozwiazanie import wspolny_poczatek


def test_losowe():
    rng = random.Random(22)
    for _ in range(1000):
        sciezki = ["".join(rng.choice("/ab") for _ in range(rng.randint(0, 6))) for _ in range(rng.randint(0, 5))]
        assert wspolny_poczatek(sciezki) == os.path.commonprefix(sciezki), sciezki


def test_jedna_jest_poczatkiem_drugiej():
    assert wspolny_poczatek(["/api", "/api/v1"]) == "/api"
