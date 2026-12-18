"""Testy ukryte: porównanie z filtrowaniem posortowanej listy, wydajność zapytań."""
import random

from rozwiazanie import Podpowiadacz
from testhelpers import w_czasie


def wzor(slowa, prefiks):
    return sorted({s for s in slowa if s.startswith(prefiks)})[:3]


def losowe_slowo(rng, alfabet, lo, hi):
    return "".join(rng.choice(alfabet) for _ in range(rng.randint(lo, hi)))


def test_losowe():
    rng = random.Random(1603)
    for _ in range(300):
        slowa = [losowe_slowo(rng, "abc", 0, 5) for _ in range(rng.randint(0, 25))]
        kopia = list(slowa)
        p = Podpowiadacz(slowa)
        assert slowa == kopia, "lista słów została zmieniona"
        for _ in range(10):
            prefiks = losowe_slowo(rng, "abc", 0, 3)
            assert p.podpowiedz(prefiks) == wzor(slowa, prefiks), (slowa, prefiks)


def test_slowo_bedace_prefiksem_innych():
    p = Podpowiadacz(["git", "gitk", "gitignore", "gist", "gi"])
    assert p.podpowiedz("gi") == ["gi", "gist", "git"]
    assert p.podpowiedz("git") == ["git", "gitignore", "gitk"]
    assert p.podpowiedz("giti") == ["gitignore"]


def test_wydajnosc():
    rng = random.Random(1604)
    slowa = [losowe_slowo(rng, "abcdefghijklmnop", 4, 12) for _ in range(40_000)]
    p = Podpowiadacz(slowa)
    pytania = [losowe_slowo(rng, "abcdefghijklmnop", 0, 3) for _ in range(4000)]
    wynik = w_czasie(lambda: [p.podpowiedz(q) for q in pytania], 1.0, "przeglądanie wszystkich słów przy każdym zapytaniu")
    for i in range(0, 4000, 400):
        assert wynik[i] == wzor(slowa, pytania[i])
