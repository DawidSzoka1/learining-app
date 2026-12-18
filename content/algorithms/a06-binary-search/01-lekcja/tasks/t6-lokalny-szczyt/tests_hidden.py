"""Testy ukryte: losowe listy bez równych sąsiadów (sprawdzamy definicję szczytu), wydajność O(log n)."""
import random

from rozwiazanie import lokalny_szczyt
from testhelpers import w_czasie


def czy_szczyt(odczyty, i):
    if not (isinstance(i, int) and 0 <= i < len(odczyty)):
        return False
    lewy = odczyty[i - 1] if i > 0 else float("-inf")
    prawy = odczyty[i + 1] if i + 1 < len(odczyty) else float("-inf")
    return odczyty[i] > lewy and odczyty[i] > prawy


def losowe_odczyty(rng, n):
    odczyty = [rng.randint(-5, 5)]
    while len(odczyty) < n:
        x = rng.randint(-5, 5)
        if x != odczyty[-1]:
            odczyty.append(x)
    return odczyty


def test_losowe():
    rng = random.Random(68)
    for _ in range(3000):
        odczyty = losowe_odczyty(rng, rng.randint(1, 12))
        kopia = list(odczyty)
        i = lokalny_szczyt(odczyty)
        assert czy_szczyt(odczyty, i), (odczyty, i)
        assert odczyty == kopia, "lista wejściowa została zmieniona"


def test_wydajnosc():
    # Jeden szczyt w środku: przejście liniowe (także max() z index()) to O(n) na zapytanie.
    n = 1_000_000
    gora = list(range(n // 2)) + list(range(n // 2, 0, -1))
    wyniki = w_czasie(lambda: [lokalny_szczyt(gora) for _ in range(1000)], 1.0, "wymagane O(log n)")
    assert all(czy_szczyt(gora, i) for i in wyniki[:3])
    rosnaca = list(range(n))
    assert w_czasie(lambda: [lokalny_szczyt(rosnaca) for _ in range(1000)], 1.0, "wymagane O(log n)") == [n - 1] * 1000
