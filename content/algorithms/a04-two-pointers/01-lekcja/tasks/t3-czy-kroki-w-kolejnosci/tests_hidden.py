"""Testy ukryte: porównanie z wersją przez iterator, pamięć O(1)."""
import random

from rozwiazanie import czy_kroki_w_kolejnosci
from testhelpers import szczyt_pamieci, w_czasie


def wzor(kroki, log):
    it = iter(log)
    return all(any(z == k for z in it) for k in kroki)


def test_losowe():
    rng = random.Random(32)
    for _ in range(2000):
        kroki = [rng.choice("abc") for _ in range(rng.randint(0, 4))]
        log = [rng.choice("abcd") for _ in range(rng.randint(0, 8))]
        assert czy_kroki_w_kolejnosci(kroki, log) == wzor(kroki, log), (kroki, log)


def test_pamiec_i_czas():
    log = ["x"] * 500_000 + ["a", "b"]
    _, szczyt = szczyt_pamieci(lambda: czy_kroki_w_kolejnosci(["a", "b"], log))
    assert szczyt < 50_000, f"dodatkowa pamięć {szczyt} B: wymagane O(1)"
    assert w_czasie(lambda: czy_kroki_w_kolejnosci(["a", "b"], log), 1.5) is True
