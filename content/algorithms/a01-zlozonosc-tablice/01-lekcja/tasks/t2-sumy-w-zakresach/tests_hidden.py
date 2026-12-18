"""Testy ukryte: losowe porównanie z sumą „na piechotę” i test wydajności O(n + p)."""
import random

from rozwiazanie import sumy_w_zakresach
from testhelpers import w_czasie


def test_losowe():
    rng = random.Random(3)
    for _ in range(300):
        n = rng.randint(1, 15)
        d = [rng.randint(0, 50) for _ in range(n)]
        pyt = []
        for _ in range(rng.randint(0, 10)):
            a = rng.randrange(n)
            pyt.append((a, rng.randrange(a, n)))
        assert sumy_w_zakresach(d, pyt) == [sum(d[a:b + 1]) for a, b in pyt]


def test_wydajnosc():
    # 100 000 dokumentów i 100 000 szerokich pytań: liczenie każdej sumy od nowa to ok. 10^10 kroków.
    n = 100_000
    d = [7] * n
    pyt = [(i % 10, n - 1 - i % 10) for i in range(100_000)]
    wynik = w_czasie(lambda: sumy_w_zakresach(d, pyt), 2.0, "wymagane O(n + p)")
    assert wynik[0] == 7 * (n - 0 - 0) and wynik[1] == 7 * (n - 2)
