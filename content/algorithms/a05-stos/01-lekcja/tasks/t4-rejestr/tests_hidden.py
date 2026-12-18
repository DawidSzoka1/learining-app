"""Testy ukryte: losowe ciągi operacji porównane ze zwykłą listą, wydajność O(1) na operację."""
import random

from rozwiazanie import Rejestr
from testhelpers import w_czasie


def test_losowe_operacje():
    rng = random.Random(54)
    for _ in range(300):
        r = Rejestr()
        wzor = []
        for _ in range(rng.randint(0, 40)):
            op = rng.random()
            if op < 0.45:
                x = rng.randint(-5, 5)
                r.dodaj(x)
                wzor.append(x)
            elif op < 0.7:
                assert r.usun_ostatni() == (wzor.pop() if wzor else None)
            elif op < 0.85:
                assert r.ostatni() == (wzor[-1] if wzor else None)
            else:
                assert r.minimum() == (min(wzor) if wzor else None)


def test_dwa_niezalezne_rejestry():
    a, b = Rejestr(), Rejestr()
    a.dodaj(1)
    b.dodaj(9)
    assert a.minimum() == 1 and b.minimum() == 9
    assert b.usun_ostatni() == 9
    assert a.ostatni() == 1 and b.ostatni() is None


def test_wydajnosc():
    n = 100_000

    def scenariusz():
        r = Rejestr()
        # minimum na dnie: pętla po pomiarach w minimum() byłaby O(n) przy każdym wywołaniu
        for x in range(n):
            r.dodaj(x)
            r.minimum()
        # każdy nowy pomiar jest nowym minimum: przeliczanie minimum po usunięciu też byłoby O(n)
        for x in range(-1, -n - 1, -1):
            r.dodaj(x)
        for x in range(-n, 0):
            assert r.minimum() == x
            assert r.usun_ostatni() == x
        return r.minimum()

    assert w_czasie(scenariusz, 2.0, "każda metoda ma działać w O(1)") == 0
