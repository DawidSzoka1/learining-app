"""Testy ukryte: losowe operacje porównane ze zwykłym zbiorem, wydajność O(L) na operację."""
import random

from rozwiazanie import SlownikPrefiksow
from testhelpers import w_czasie


def losowe_slowo(rng, alfabet, lo, hi):
    return "".join(rng.choice(alfabet) for _ in range(rng.randint(lo, hi)))


def test_losowe_operacje():
    rng = random.Random(1601)
    for _ in range(200):
        s = SlownikPrefiksow()
        wzor = set()
        for _ in range(rng.randint(0, 60)):
            op = rng.random()
            napis = losowe_slowo(rng, "abc", 0, 4)
            if op < 0.45:
                s.dodaj(napis)
                wzor.add(napis)
            elif op < 0.7:
                assert s.zawiera(napis) == (napis in wzor), (napis, wzor)
            else:
                assert s.ile_z_prefiksem(napis) == sum(1 for w in wzor if w.startswith(napis)), (napis, wzor)


def test_dwa_niezalezne_slowniki():
    a, b = SlownikPrefiksow(), SlownikPrefiksow()
    a.dodaj("abc")
    assert b.ile_z_prefiksem("a") == 0 and b.zawiera("abc") is False
    b.dodaj("ab")
    assert a.ile_z_prefiksem("ab") == 1 and a.zawiera("ab") is False


def test_puste_slowo_i_powtorzenia():
    s = SlownikPrefiksow()
    s.dodaj("")
    s.dodaj("")
    assert s.zawiera("") is True
    assert s.ile_z_prefiksem("") == 1
    for _ in range(5):
        s.dodaj("aaa")
    assert s.ile_z_prefiksem("a") == 1
    assert s.ile_z_prefiksem("") == 2


def test_wydajnosc():
    rng = random.Random(1602)
    slowa = [losowe_slowo(rng, "abcdefgh", 5, 12) for _ in range(40_000)]
    pytania = [losowe_slowo(rng, "abcdefgh", 1, 4) for _ in range(5000)]

    def scenariusz():
        s = SlownikPrefiksow()
        for w in slowa:
            s.dodaj(w)
        return [s.ile_z_prefiksem(p) for p in pytania] + [s.zawiera(w) for w in slowa[:5000]]

    wynik = w_czasie(scenariusz, 2.0, "wymagane O(L) na operację, bez przeglądania wszystkich słów")
    assert all(wynik[5000:])
    assert wynik[0] == sum(1 for w in set(slowa) if w.startswith(pytania[0]))
