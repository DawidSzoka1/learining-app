"""Testy ukryte: porównanie z wyliczeniem przez maski bitowe, kolejność w zestawie, wydajność O(2ⁿ · n)."""
import random

from rozwiazanie import zestawy_flag
from testhelpers import w_czasie


def wzor(flagi):
    # Liczba od 0 do 2^n - 1: bit i mówi, czy flaga i jest włączona.
    n = len(flagi)
    return sorted([flagi[i] for i in range(n) if maska >> i & 1] for maska in range(2**n))


def test_losowe():
    rng = random.Random(120)
    for _ in range(200):
        flagi = rng.sample(["a", "b", "c", "d", "e", "f", "g", "x", "y"], rng.randint(0, 7))
        kopia = list(flagi)
        wynik = zestawy_flag(flagi)
        assert sorted(wynik) == wzor(flagi), flagi
        assert len(wynik) == 2 ** len(flagi), "każdy zestaw ma wystąpić dokładnie raz"
        assert flagi == kopia, "lista flag została zmieniona"


def test_kolejnosc_w_zestawie():
    # Zestaw zachowuje kolejność z wejścia, nawet gdy nie jest alfabetyczna.
    wynik = zestawy_flag(["z", "m", "a"])
    assert ["z", "a"] in wynik and ["a", "z"] not in wynik
    assert ["z", "m", "a"] in wynik


def test_zestawy_to_osobne_listy():
    wynik = zestawy_flag(["a", "b"])
    for zestaw in wynik:
        zestaw.append("!")
    assert sorted(len(z) for z in wynik) == [1, 2, 2, 3], "zestawy w wyniku nie mogą być tą samą listą"


def test_wydajnosc():
    # 2^16 = 65 536 zestawów. Usuwanie powtórzeń przez `if zestaw not in wynik` to O(4ⁿ).
    flagi = [f"f{i}" for i in range(16)]
    wynik = w_czasie(lambda: zestawy_flag(flagi), 2.0, "wymagane O(2ⁿ · n)")
    assert len(wynik) == 2**16 and len(set(map(tuple, wynik))) == 2**16
