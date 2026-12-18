"""Testy ukryte: porównanie z wyrażeniami regularnymi, wydajność zapytań."""
import random
import re

from rozwiazanie import SlownikWzorcow
from testhelpers import w_czasie


def losowe(rng, alfabet, lo, hi):
    return "".join(rng.choice(alfabet) for _ in range(rng.randint(lo, hi)))


def test_losowe():
    rng = random.Random(1605)
    for _ in range(200):
        s = SlownikWzorcow()
        slowa = []
        for _ in range(rng.randint(0, 40)):
            if rng.random() < 0.5:
                w = losowe(rng, "abc", 1, 4)
                s.dodaj(w)
                slowa.append(w)
            else:
                wzorzec = losowe(rng, "abc..", 1, 5)
                oczekiwane = any(re.fullmatch(wzorzec, x) for x in slowa)
                assert s.pasuje(wzorzec) == oczekiwane, (wzorzec, slowa)


def test_dlugosc_ma_znaczenie():
    s = SlownikWzorcow()
    s.dodaj("abc")
    s.dodaj("abcde")
    assert s.pasuje("....") is False
    assert s.pasuje(".....") is True
    assert s.pasuje("ab") is False
    assert s.pasuje("abcd") is False


def test_wydajnosc():
    rng = random.Random(1606)
    slowa = [losowe(rng, "abcdefghijklmnopqrstuvwxyz", 6, 9) for _ in range(40_000)]
    # Wzorce z najwyżej dwiema kropkami, w większości bez dopasowania: liniowy przegląd musi zajrzeć do każdego słowa.
    wzorce = []
    for _ in range(3000):
        w = list(losowe(rng, "abcdefghijklmnopqrstuvwxyz", 6, 9))
        for _ in range(rng.randint(0, 2)):
            w[rng.randrange(len(w))] = "."
        wzorce.append("".join(w))
    s = SlownikWzorcow()
    for w in slowa:
        s.dodaj(w)
    wynik = w_czasie(lambda: [s.pasuje(w) for w in wzorce], 1.0, "porównywanie wzorca z każdym słowem jest za wolne")
    zbior = set(slowa)
    assert sum(wynik) < 100
    assert all(s.pasuje(w) for w in slowa[:2000]) and all((w in zbior) == s.pasuje(w) for w in wzorce if "." not in w)
