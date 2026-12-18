"""Testy ukryte: kolejność pierwszego wystąpienia, nieznane słowa."""
import random

from rozwiazanie import zakoduj, zbuduj_slownik


def test_losowe():
    rng = random.Random(12)
    pula = ["a", "b", "c", "dd", "ee"]
    for _ in range(300):
        teksty = [" ".join(rng.choice(pula) for _ in range(rng.randint(0, 4))) for _ in range(rng.randint(0, 4))]
        oczekiwany = {}
        for t in teksty:
            for s in t.split():
                oczekiwany.setdefault(s, len(oczekiwany))
        slownik = zbuduj_slownik(teksty)
        assert slownik == oczekiwany and list(slownik) == list(oczekiwany)
        zapytanie = " ".join(rng.choice(pula + ["zz"]) for _ in range(rng.randint(0, 5)))
        assert zakoduj(zapytanie, slownik) == [oczekiwany.get(s, -1) for s in zapytanie.split()]
