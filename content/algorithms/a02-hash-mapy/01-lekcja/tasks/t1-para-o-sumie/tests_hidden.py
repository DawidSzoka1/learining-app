"""Testy ukryte: porównanie z przeglądem wszystkich par i wydajność O(n)."""
import random

from rozwiazanie import para_o_sumie
from testhelpers import w_czasie


def wszystkie_pary(liczby, cel):
    return [(i, j) for i in range(len(liczby)) for j in range(i + 1, len(liczby)) if liczby[i] + liczby[j] == cel]


def test_losowe():
    rng = random.Random(10)
    sprawdzone = 0
    while sprawdzone < 400:
        liczby = [rng.randint(-15, 15) for _ in range(rng.randint(0, 9))]
        cel = rng.randint(-20, 20)
        pary = wszystkie_pary(liczby, cel)
        if len(pary) > 1:
            continue  # treść gwarantuje najwyżej jedną parę
        assert para_o_sumie(liczby, cel) == (pary[0] if pary else None), (liczby, cel)
        sprawdzone += 1


def test_rowne_wartosci():
    assert para_o_sumie([5, 1, 5], 10) == (0, 2)
    assert para_o_sumie([5], 10) is None


def test_wydajnosc():
    n = 200_000
    liczby = list(range(0, 2 * n, 2))  # same parzyste: suma nieparzysta nie istnieje
    assert w_czasie(lambda: para_o_sumie(liczby, 1), 1.5, "wymagane O(n)") is None
    liczby[-1], liczby[-2] = 10**9, 7
    assert w_czasie(lambda: para_o_sumie(liczby, 10**9 + 7), 1.5) == (n - 2, n - 1)
