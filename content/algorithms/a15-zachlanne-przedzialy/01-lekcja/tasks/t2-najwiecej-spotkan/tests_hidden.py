"""Testy ukryte: porównanie z przeglądem wszystkich podzbiorów, wydajność O(n log n)."""
import random

from rozwiazanie import najwiecej_spotkan
from testhelpers import w_czasie


def wzor(spotkania):
    n = len(spotkania)
    najlepiej = 0
    for maska in range(1 << n):
        wybrane = sorted(spotkania[i] for i in range(n) if maska >> i & 1)
        if all(wybrane[i][1] <= wybrane[i + 1][0] for i in range(len(wybrane) - 1)):
            najlepiej = max(najlepiej, len(wybrane))
    return najlepiej


def test_losowe():
    rng = random.Random(1503)
    for _ in range(400):
        spotkania = []
        for _ in range(rng.randint(0, 11)):
            p = rng.randint(0, 20)
            spotkania.append((p, p + rng.randint(1, 8)))
        kopia = list(spotkania)
        assert najwiecej_spotkan(spotkania) == wzor(spotkania), spotkania
        assert spotkania == kopia, "lista wejściowa została zmieniona"


def test_pulapki_innych_regul():
    # Najkrótsze spotkanie pierwsze: (4, 7) blokuje dwa inne.
    assert najwiecej_spotkan([(0, 5), (4, 7), (6, 11)]) == 2
    # Najwcześniejszy początek pierwszy: długie spotkanie blokuje wszystko.
    assert najwiecej_spotkan([(0, 100), (1, 2), (2, 3), (3, 4)]) == 3
    # Stykające się spotkania nie kolidują, powtórzone zajmują salę tylko raz.
    assert najwiecej_spotkan([(1, 3), (1, 3), (3, 5), (3, 5)]) == 2


def test_wydajnosc():
    rng = random.Random(1504)
    srednie = []
    for _ in range(10_000):
        p = rng.randint(0, 10**6)
        srednie.append((p, p + rng.randint(1, 1000)))
    w_czasie(lambda: najwiecej_spotkan(srednie), 0.5, "przeglądanie wszystkich wcześniejszych spotkań jest za wolne")
    duze = []
    for _ in range(300_000):
        p = rng.randint(0, 10**8)
        duze.append((p, p + rng.randint(1, 10**4)))
    wynik = w_czasie(lambda: najwiecej_spotkan(duze), 2.0, "wymagane O(n log n)")
    assert 1000 < wynik < 300_000
