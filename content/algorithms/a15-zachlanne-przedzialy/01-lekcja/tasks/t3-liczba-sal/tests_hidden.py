"""Testy ukryte: porównanie z liczeniem spotkań w każdej chwili, wydajność O(n log n)."""
import random

from rozwiazanie import ile_sal
from testhelpers import w_czasie


def wzor(spotkania):
    # Dla każdej całkowitej chwili t liczę spotkania z poczatek <= t < koniec.
    if not spotkania:
        return 0
    lo = min(p for p, _ in spotkania)
    hi = max(k for _, k in spotkania)
    return max(sum(1 for p, k in spotkania if p <= t < k) for t in range(lo, hi))


def test_losowe():
    rng = random.Random(1505)
    for _ in range(600):
        spotkania = []
        for _ in range(rng.randint(0, 12)):
            p = rng.randint(0, 20)
            spotkania.append((p, p + rng.randint(1, 8)))
        kopia = list(spotkania)
        assert ile_sal(spotkania) == wzor(spotkania), spotkania
        assert spotkania == kopia, "lista wejściowa została zmieniona"


def test_stykajace_i_zagniezdzone():
    assert ile_sal([(i, i + 1) for i in range(100)]) == 1
    assert ile_sal([(0, 100 - i) for i in range(50)]) == 50
    assert ile_sal([(10, 20), (0, 10), (20, 30), (5, 15)]) == 2


def test_wydajnosc():
    rng = random.Random(1506)
    srednie = []
    for _ in range(12_000):
        p = rng.randint(0, 10**6)
        srednie.append((p, p + rng.randint(1, 10**4)))
    w_czasie(lambda: ile_sal(srednie), 0.5, "liczenie nakładających się par jest za wolne")
    duze = []
    for _ in range(300_000):
        p = rng.randint(0, 10**8)
        duze.append((p, p + rng.randint(1, 10**5)))
    wynik = w_czasie(lambda: ile_sal(duze), 3.0, "wymagane O(n log n)")
    assert 100 < wynik < 1000
