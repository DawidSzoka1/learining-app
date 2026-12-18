"""Testy ukryte: porównanie z zaznaczaniem chwil na osi, wydajność O(n log n)."""
import random

from rozwiazanie import scal_okna
from testhelpers import w_czasie


def wzor(okna):
    # Oś z podwojonymi współrzędnymi: okno (p, k) zajmuje pola 2p..2k. Pole 2t+1 leży między chwilami
    # t i t+1, więc okna (1, 2) i (3, 4) zostają rozdzielone, a (1, 3) i (3, 5) się sklejają.
    if not okna:
        return []
    zajete = set()
    for p, k in okna:
        zajete.update(range(2 * p, 2 * k + 1))
    wynik = []
    for x in sorted(zajete):
        if wynik and x == wynik[-1][1] + 1:
            wynik[-1][1] = x
        else:
            wynik.append([x, x])
    return [(a // 2, b // 2) for a, b in wynik]


def test_losowe():
    rng = random.Random(1501)
    for _ in range(600):
        okna = []
        for _ in range(rng.randint(0, 10)):
            p = rng.randint(0, 25)
            okna.append((p, p + rng.randint(0, 6)))
        kopia = list(okna)
        assert scal_okna(okna) == wzor(okna), okna
        assert okna == kopia, "lista wejściowa została zmieniona"


def test_zagniezdzone_i_powtorzone():
    assert scal_okna([(1, 100), (5, 6), (7, 8), (99, 100)]) == [(1, 100)]
    assert scal_okna([(2, 3), (2, 3), (2, 3)]) == [(2, 3)]
    assert scal_okna([(3, 4), (1, 2), (2, 3)]) == [(1, 4)]
    assert scal_okna([(-5, -1), (-1, 0), (2, 2)]) == [(-5, 0), (2, 2)]


def test_wydajnosc():
    rng = random.Random(1502)
    # Krótkie okna rozrzucone po długiej osi: prawie żadne się nie łączą, więc wynik jest długi.
    okna = []
    for _ in range(8000):
        p = rng.randint(0, 10**9)
        okna.append((p, p + rng.randint(0, 10)))
    wynik = w_czasie(lambda: scal_okna(okna), 0.5, "porównywanie każdego okna z każdym jest za wolne")
    assert len(wynik) > 7900
    duze = []
    for _ in range(300_000):
        p = rng.randint(0, 10**7)
        duze.append((p, p + rng.randint(0, 100)))
    wynik = w_czasie(lambda: scal_okna(duze), 2.0, "wymagane O(n log n)")
    assert all(wynik[i][1] < wynik[i + 1][0] for i in range(len(wynik) - 1))
