"""Testy ukryte: porównanie z liczeniem składowych od nowa po każdym połączeniu, wydajność prawie O(n + q)."""
import random

from rozwiazanie import najwieksza_grupa
from testhelpers import w_czasie


def wzor(n, polaczenia):
    wyniki = []
    sasiedzi = [[] for _ in range(n)]
    for a, b in polaczenia:
        sasiedzi[a].append(b)
        sasiedzi[b].append(a)
        widziane = [False] * n
        najwieksza = 0
        for s in range(n):
            if widziane[s]:
                continue
            widziane[s] = True
            stos, ile = [s], 0
            while stos:
                u = stos.pop()
                ile += 1
                for v in sasiedzi[u]:
                    if not widziane[v]:
                        widziane[v] = True
                        stos.append(v)
            najwieksza = max(najwieksza, ile)
        wyniki.append(najwieksza)
    return wyniki


def test_losowe():
    rng = random.Random(1408)
    for _ in range(500):
        n = rng.randint(1, 10)
        polaczenia = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 14))]
        kopia = list(polaczenia)
        assert najwieksza_grupa(n, polaczenia) == wzor(n, polaczenia), (n, polaczenia)
        assert polaczenia == kopia, "lista połączeń została zmieniona"


def test_wieksze_losowe():
    rng = random.Random(1409)
    for _ in range(20):
        n = rng.randint(50, 120)
        polaczenia = [(rng.randrange(n), rng.randrange(n)) for _ in range(150)]
        assert najwieksza_grupa(n, polaczenia) == wzor(n, polaczenia)


def test_lancuch():
    # Długi łańcuch łączony po kolei: bez kompresji ścieżek i bez łączenia według rozmiaru drzewo
    # może zamienić się w listę, a rekurencyjne `znajdz` przekroczyć limit rekurencji.
    n = 30_000
    polaczenia = [(i + 1, i) for i in range(n - 1)]
    assert najwieksza_grupa(n, polaczenia) == list(range(2, n + 1))


def test_wydajnosc():
    rng = random.Random(1410)
    n = 5000
    polaczenia = [(rng.randrange(n), rng.randrange(n)) for _ in range(5000)]
    w_czasie(lambda: najwieksza_grupa(n, polaczenia), 1.0, "liczenie grup od nowa po każdym połączeniu jest za wolne")
    n = 200_000
    duze = [(rng.randrange(n), rng.randrange(n)) for _ in range(300_000)]
    wynik = w_czasie(lambda: najwieksza_grupa(n, duze), 4.0, "wymagany czas prawie liniowy")
    assert len(wynik) == 300_000 and wynik[-1] > n // 2
