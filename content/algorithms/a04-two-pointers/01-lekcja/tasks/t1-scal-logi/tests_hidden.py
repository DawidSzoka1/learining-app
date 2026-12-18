"""Testy ukryte: losowe listy, wejście bez zmian, zakaz sortowania, wydajność O(n + m)."""
import random

import rozwiazanie
from rozwiazanie import scal_logi
from testhelpers import bez_wywolan, w_czasie


def test_losowe():
    rng = random.Random(30)
    for _ in range(500):
        a = sorted(rng.randint(0, 9) for _ in range(rng.randint(0, 8)))
        b = sorted(rng.randint(0, 9) for _ in range(rng.randint(0, 8)))
        kopia_a, kopia_b = list(a), list(b)
        assert scal_logi(a, b) == sorted(a + b)
        assert a == kopia_a and b == kopia_b, "listy wejściowe zostały zmienione"


def test_bez_sortowania():
    bez_wywolan(rozwiazanie, "sorted", "sort", "merge")


def test_wydajnosc():
    a = list(range(0, 1_000_000, 2))
    b = list(range(1, 1_000_000, 2))
    assert w_czasie(lambda: scal_logi(a, b), 2.0, "wymagane O(n + m)") == list(range(1_000_000))
