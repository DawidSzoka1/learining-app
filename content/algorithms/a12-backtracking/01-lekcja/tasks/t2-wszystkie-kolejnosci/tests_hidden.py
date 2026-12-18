"""Testy ukryte: porównanie z itertools.permutations, wejście bez zmian, wydajność O(n! · n)."""
import itertools
import random

from rozwiazanie import wszystkie_kolejnosci
from testhelpers import w_czasie


def test_losowe():
    rng = random.Random(121)
    for _ in range(150):
        elementy = rng.sample(["a", "b", "c", 0, 1, 2, -5, "x"], rng.randint(0, 6))
        kopia = list(elementy)
        wynik = wszystkie_kolejnosci(elementy)
        oczekiwane = [list(p) for p in itertools.permutations(elementy)]
        klucz = repr
        assert sorted(wynik, key=klucz) == sorted(oczekiwane, key=klucz), elementy
        assert len(wynik) == len(oczekiwane), "każda kolejność ma wystąpić dokładnie raz"
        assert elementy == kopia, "lista wejściowa została zmieniona"


def test_wartosci_falszywe():
    # 0, "" i None to zwykłe elementy, a nie „brak elementu”.
    wynik = wszystkie_kolejnosci([0, "", None])
    assert len(wynik) == 6 and all(len(k) == 3 for k in wynik)
    assert len({tuple(k) for k in wynik}) == 6


def test_kolejnosci_to_osobne_listy():
    wynik = wszystkie_kolejnosci([1, 2])
    wynik[0].append(9)
    assert sorted(len(k) for k in wynik) == [2, 3], "kolejności w wyniku nie mogą być tą samą listą"


def test_wydajnosc():
    # 9! = 362 880 kolejności. Generowanie wszystkich 9^9 ≈ 387 mln ciągów i odrzucanie tych z powtórzeniami
    # jest wielokrotnie wolniejsze.
    elementy = list(range(9))
    wynik = w_czasie(lambda: wszystkie_kolejnosci(elementy), 2.0, "wymagane O(n! · n)")
    assert len(wynik) == 362_880 and len(set(map(tuple, wynik))) == 362_880
