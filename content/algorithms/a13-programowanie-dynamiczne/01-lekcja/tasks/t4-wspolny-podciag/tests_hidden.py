"""Testy ukryte: porównanie z przeglądem wszystkich podciągów krótszej sekwencji, wydajność O(n · m)."""
import random

from rozwiazanie import dlugosc_wspolnej
from testhelpers import w_czasie


def jest_podciagiem(p, s):
    it = iter(s)
    return all(x in it for x in p)


def wzor(a, b):
    # Każda maska bitowa wybiera podciąg krótszej sekwencji. Sprawdzamy, czy jest też podciągiem dłuższej.
    if len(a) > len(b):
        a, b = b, a
    najlepsza = 0
    for maska in range(1 << len(a)):
        p = [a[i] for i in range(len(a)) if maska >> i & 1]
        if len(p) > najlepsza and jest_podciagiem(p, b):
            najlepsza = len(p)
    return najlepsza


def test_losowe_napisy():
    rng = random.Random(1306)
    for _ in range(400):
        a = "".join(rng.choice("abc") for _ in range(rng.randint(0, 9)))
        b = "".join(rng.choice("abc") for _ in range(rng.randint(0, 9)))
        assert dlugosc_wspolnej(a, b) == wzor(a, b), (a, b)


def test_losowe_listy():
    rng = random.Random(1307)
    for _ in range(200):
        a = [rng.randint(0, 4) for _ in range(rng.randint(0, 9))]
        b = [rng.randint(0, 4) for _ in range(rng.randint(0, 9))]
        ka, kb = list(a), list(b)
        assert dlugosc_wspolnej(a, b) == wzor(a, b), (a, b)
        assert (a, b) == (ka, kb), "dane wejściowe zostały zmienione"


def test_symetria_i_rozne_dlugosci():
    assert dlugosc_wspolnej("a" * 50, "a") == 1
    assert dlugosc_wspolnej("a", "b" * 50 + "a") == 1
    assert dlugosc_wspolnej("abcbdab", "bdcaba") == dlugosc_wspolnej("bdcaba", "abcbdab") == 4


def test_wydajnosc():
    # Brak wspólnych znaków to najgorszy przypadek dla rekurencji bez zapamiętywania.
    assert w_czasie(lambda: dlugosc_wspolnej("a" * 14, "b" * 14), 1.0, "rekurencja bez zapamiętywania") == 0
    rng = random.Random(1308)
    a = [rng.randint(0, 30) for _ in range(900)]
    b = [rng.randint(0, 30) for _ in range(900)]
    wynik = w_czasie(lambda: dlugosc_wspolnej(a, b), 3.0, "wymagane O(n · m)")
    assert 100 < wynik < 900
