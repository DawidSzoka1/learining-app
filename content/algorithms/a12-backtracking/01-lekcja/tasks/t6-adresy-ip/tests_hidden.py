"""Testy ukryte: porównanie z przeglądem wszystkich miejsc na trzy kropki."""
import itertools
import random

from rozwiazanie import adresy_ip


def wzor(cyfry):
    wynik = []
    for i, j, k in itertools.combinations(range(1, len(cyfry)), 3):
        czesci = [cyfry[:i], cyfry[i:j], cyfry[j:k], cyfry[k:]]
        if all(len(c) <= 3 and int(c) <= 255 and (c == "0" or c[0] != "0") for c in czesci):
            wynik.append(".".join(czesci))
    return sorted(wynik)


def test_losowe():
    rng = random.Random(124)
    for _ in range(2000):
        cyfry = "".join(rng.choice("0012559") for _ in range(rng.randint(0, 14)))
        wynik = adresy_ip(cyfry)
        assert sorted(wynik) == wzor(cyfry), cyfry
        assert len(wynik) == len(set(wynik)), "adres powtórzony w wyniku"


def test_brzegowe():
    assert sorted(adresy_ip("255255255255")) == ["255.255.255.255"]
    assert adresy_ip("1111") == ["1.1.1.1"]
    assert adresy_ip("00000") == []
    assert sorted(adresy_ip("1001")) == ["1.0.0.1"]
    assert sorted(adresy_ip("2560")) == ["2.5.6.0"]
    assert adresy_ip("1" * 13) == []
    assert len(adresy_ip("1" * 12)) == 1
