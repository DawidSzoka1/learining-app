"""Testy ukryte: porównanie z liczeniem zadań trwających w każdej chwili startu, wydajność O(n log n)."""
import random

from rozwiazanie import ilu_workerow
from testhelpers import w_czasie


def wzor(zadania):
    # Potrzeba tylu workerów, ile zadań trwa naraz w najgorszym momencie. Zadanie trwa w chwili t,
    # gdy start <= t < koniec, a najwięcej trwających jest zawsze w chwili czyjegoś startu.
    return max((sum(1 for s, k in zadania if s <= t < k) for t, _ in zadania), default=0)


def test_losowe():
    rng = random.Random(110)
    for _ in range(800):
        zadania = []
        for _ in range(rng.randint(0, 10)):
            s = rng.randint(0, 12)
            zadania.append((s, s + rng.randint(1, 6)))
        kopia = list(zadania)
        assert ilu_workerow(zadania) == wzor(zadania), zadania
        assert zadania == kopia, "lista zadań została zmieniona"


def test_styk_i_zagniezdzenie():
    assert ilu_workerow([(5, 9), (1, 5), (9, 12)]) == 1
    assert ilu_workerow([(0, 100), (10, 20), (20, 30), (30, 40)]) == 2
    assert ilu_workerow([(0, 2), (1, 3), (2, 4), (3, 5)]) == 2


def test_wydajnosc():
    rng = random.Random(111)
    zadania = []
    for _ in range(200_000):
        s = rng.randint(0, 10**7)
        zadania.append((s, s + rng.randint(1, 10**5)))
    w_czasie(lambda: ilu_workerow(zadania), 2.0, "wymagane O(n log n)")
