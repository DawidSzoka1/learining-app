"""Testy ukryte: porównanie z przeglądem wszystkich podzbiorów propozycji, wydajność O(E log E)."""
import random

from rozwiazanie import koszt_dobudowy
from testhelpers import w_czasie


def spojna(n, pary):
    sasiedzi = [[] for _ in range(n)]
    for a, b in pary:
        sasiedzi[a].append(b)
        sasiedzi[b].append(a)
    widziane = {0}
    stos = [0]
    while stos:
        u = stos.pop()
        for v in sasiedzi[u]:
            if v not in widziane:
                widziane.add(v)
                stos.append(v)
    return len(widziane) == n


def wzor(n, istniejace, propozycje):
    najlepszy = -1
    m = len(propozycje)
    for maska in range(1 << m):
        wybrane = [propozycje[i] for i in range(m) if maska >> i & 1]
        koszt = sum(c for _, _, c in wybrane)
        if najlepszy != -1 and koszt >= najlepszy:
            continue
        if spojna(n, list(istniejace) + [(a, b) for a, b, _ in wybrane]):
            najlepszy = koszt
    return najlepszy


def test_losowe():
    rng = random.Random(1406)
    for _ in range(400):
        n = rng.randint(1, 7)
        istniejace = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 3))]
        propozycje = [(rng.randrange(n), rng.randrange(n), rng.randint(1, 9)) for _ in range(rng.randint(0, 9))]
        ki, kp = list(istniejace), list(propozycje)
        wynik = koszt_dobudowy(n, istniejace, propozycje)
        assert wynik == wzor(n, istniejace, propozycje), (n, istniejace, propozycje)
        assert (istniejace, propozycje) == (ki, kp), "listy wejściowe zostały zmienione"


def test_petle_i_duplikaty():
    assert koszt_dobudowy(2, [(0, 0)], [(1, 1, 1)]) == -1
    assert koszt_dobudowy(2, [(0, 0)], [(1, 1, 1), (0, 1, 2), (0, 1, 2)]) == 2
    assert koszt_dobudowy(3, [(0, 1), (0, 1), (1, 0)], [(2, 0, 5), (2, 1, 4)]) == 4


def test_wydajnosc():
    rng = random.Random(1407)
    n = 16_000
    istniejace = [(rng.randrange(n), rng.randrange(n)) for _ in range(500)]
    kolejnosc = list(range(n))
    rng.shuffle(kolejnosc)
    propozycje = [(kolejnosc[i], kolejnosc[i + 1], rng.randint(1, 10**6)) for i in range(n - 1)]
    propozycje += [(rng.randrange(n), rng.randrange(n), rng.randint(1, 10**6)) for _ in range(60_000)]
    rng.shuffle(propozycje)
    wynik = w_czasie(lambda: koszt_dobudowy(n, istniejace, propozycje), 1.5, "wymagane O(E log E), czyli union-find")
    assert wynik > 0
