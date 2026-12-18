"""Testy ukryte: porównanie z przeglądem wszystkich par, wydajność O(n log n)."""
import random

from rozwiazanie import ile_mniejszych_pozniej
from testhelpers import w_czasie


def wzor(czasy):
    return [sum(1 for y in czasy[i + 1 :] if y < x) for i, x in enumerate(czasy)]


def test_losowe():
    rng = random.Random(1611)
    for _ in range(500):
        czasy = [rng.randint(-5, 5) for _ in range(rng.randint(0, 25))]
        kopia = list(czasy)
        assert ile_mniejszych_pozniej(czasy) == wzor(czasy), czasy
        assert czasy == kopia, "lista wejściowa została zmieniona"


def test_duze_wartosci():
    rng = random.Random(1612)
    for _ in range(50):
        czasy = [rng.randint(-10**12, 10**12) for _ in range(200)]
        assert ile_mniejszych_pozniej(czasy) == wzor(czasy)


def test_wydajnosc():
    rng = random.Random(1613)
    srednie = [rng.randint(0, 10**9) for _ in range(12_000)]
    w_czasie(lambda: ile_mniejszych_pozniej(srednie), 0.5, "porównanie każdej pary jest za wolne")
    malejace = list(range(200_000, 0, -1))
    wynik = w_czasie(lambda: ile_mniejszych_pozniej(malejace), 4.0, "wymagane O(n log n)")
    assert wynik[0] == 199_999 and wynik[-1] == 0
    duze = [rng.randint(0, 10**9) for _ in range(200_000)]
    w_czasie(lambda: ile_mniejszych_pozniej(duze), 4.0, "wymagane O(n log n)")
