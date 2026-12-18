"""Testy ukryte: porównanie z przeglądem wszystkich trójek i wydajność O(n²)."""
import random
from itertools import combinations

from rozwiazanie import trojki_zerowe
from testhelpers import w_czasie


def wzor(liczby):
    return sorted({tuple(sorted(t)) for t in combinations(liczby, 3) if sum(t) == 0})


def test_losowe():
    rng = random.Random(34)
    for _ in range(500):
        liczby = [rng.randint(-5, 5) for _ in range(rng.randint(0, 10))]
        assert trojki_zerowe(liczby) == wzor(liczby), liczby


def test_wydajnosc():
    # 1500 liczb: wszystkie trójki to ok. 5,6 mln kombinacji (O(n³) przekracza limit), O(n²) to ok. 1,1 mln kroków.
    rng = random.Random(35)
    liczby = [rng.randint(-10**6, 10**6) for _ in range(1500)]
    w_czasie(lambda: trojki_zerowe(liczby), 3.0, "wymagane O(n²)")
