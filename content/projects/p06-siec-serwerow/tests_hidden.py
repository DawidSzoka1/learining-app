"""Testy ukryte: losowe porównanie z prostymi wersjami wzorcowymi, przypadki brzegowe, czas i pamięć."""

import random
from itertools import combinations

from rozwiazanie import koszt_szkieletu, opoznienia, skladowe_po_awariach, trasa
from testhelpers import szczyt_pamieci, w_czasie

INF = float("inf")

# ----------------------------------------------------------------------------- wersje wzorcowe (brute force)


def wzor_odleglosci(n, lacza):
    """Floyd-Warshall: wszystkie pary, O(n^3)."""
    d = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    for a, b, w in lacza:
        d[a][b] = min(d[a][b], w)
        d[b][a] = min(d[b][a], w)
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    return d


def wzor_skladowe(n, krawedzie):
    rodzic = list(range(n))

    def f(x):
        while rodzic[x] != x:
            x = rodzic[x]
        return x

    for a, b in krawedzie:
        rodzic[f(a)] = f(b)
    return len({f(v) for v in range(n)})


def wzor_awarie(n, lacza, awarie):
    wynik = []
    for i in range(len(awarie)):
        zepsute = set(awarie[: i + 1])
        wynik.append(wzor_skladowe(n, [(a, b) for j, (a, b, _) in enumerate(lacza) if j not in zepsute]))
    return wynik


def wzor_szkielet(n, lacza):
    """Przegląd wszystkich podzbiorów n - 1 łączy (tylko dla małych danych)."""
    if n == 1:
        return 0
    najlepszy = -1
    for podzbior in combinations(lacza, n - 1):
        if wzor_skladowe(n, [(a, b) for a, b, _ in podzbior]) == 1:
            koszt = sum(w for _, _, w in podzbior)
            if najlepszy < 0 or koszt < najlepszy:
                najlepszy = koszt
    return najlepszy


def losowa_siec(rng, n, m, maks_w):
    lacza = []
    for _ in range(m):
        a, b = rng.sample(range(n), 2)
        lacza.append((a, b, rng.randint(1, maks_w)))
    return lacza


def sprawdz_trase(n, lacza, a, b, wynik, oczekiwane):
    if oczekiwane == INF:
        assert wynik is None
        return
    koszt, sciezka = wynik
    assert koszt == oczekiwane
    assert sciezka[0] == a and sciezka[-1] == b
    najtansze = {}
    for x, y, w in lacza:
        for k in ((x, y), (y, x)):
            najtansze[k] = min(najtansze.get(k, INF), w)
    assert sum(najtansze[(sciezka[i], sciezka[i + 1])] for i in range(len(sciezka) - 1)) == koszt


# ----------------------------------------------------------------------------- poprawność


def test_losowe_opoznienia_i_trasy():
    rng = random.Random(601)
    for _ in range(200):
        n = rng.randint(2, 9)
        lacza = losowa_siec(rng, n, rng.randint(0, 15), rng.choice([1, 5, 100]))
        d = wzor_odleglosci(n, lacza)
        z = rng.randrange(n)
        assert opoznienia(n, lacza, z) == [x if x != INF else -1 for x in d[z]], (n, lacza, z)
        for _ in range(3):
            a, b = rng.randrange(n), rng.randrange(n)
            sprawdz_trase(n, lacza, a, b, trasa(n, lacza, a, b), d[a][b])


def test_losowe_awarie():
    rng = random.Random(602)
    for _ in range(200):
        n = rng.randint(1, 9) if rng.random() < 0.1 else rng.randint(2, 9)
        lacza = losowa_siec(rng, n, rng.randint(0, 14), 10) if n > 1 else []
        awarie = rng.sample(range(len(lacza)), rng.randint(0, len(lacza)))
        assert skladowe_po_awariach(n, lacza, awarie) == wzor_awarie(n, lacza, awarie), (n, lacza, awarie)


def test_losowe_szkielety():
    rng = random.Random(603)
    for _ in range(200):
        n = rng.randint(1, 6)
        lacza = losowa_siec(rng, n, rng.randint(0, 9), 10) if n > 1 else []
        assert koszt_szkieletu(n, lacza) == wzor_szkielet(n, lacza), (n, lacza)


def test_brzegowe():
    assert opoznienia(1, [], 0) == [0]
    assert trasa(1, [], 0, 0) == (0, [0])
    assert koszt_szkieletu(2, []) == -1
    assert skladowe_po_awariach(3, [(0, 1, 5)], [0]) == [3]
    # wielokrotne łącza: liczy się najtańsze, awaria jednego nie rozłącza
    lacza = [(0, 1, 7), (1, 0, 2), (0, 1, 9)]
    assert opoznienia(2, lacza, 1) == [2, 0]
    assert trasa(2, lacza, 0, 1) == (2, [0, 1])
    assert koszt_szkieletu(2, lacza) == 2
    assert skladowe_po_awariach(2, lacza, [1, 0, 2]) == [1, 1, 2]
    # duże opóźnienia: suma przekracza 2^31
    n = 3000
    lacza = [(i, i + 1, 10**6) for i in range(n - 1)]
    assert opoznienia(n, lacza, 0)[-1] == (n - 1) * 10**6
    assert koszt_szkieletu(n, lacza) == (n - 1) * 10**6


# ----------------------------------------------------------------------------- wydajność


def test_wydajnosc_opoznienia_sredni_rozmiar():
    rng = random.Random(604)
    n = 16_000
    lacza = losowa_siec(rng, n, 48_000, 1_000)
    d = w_czasie(lambda: opoznienia(n, lacza, 0), 0.5, "opoznienia, n = 16 000")
    assert d[0] == 0 and len(d) == n


def test_wydajnosc_trasa_sredni_rozmiar():
    rng = random.Random(605)
    n = 16_000
    lacza = losowa_siec(rng, n, 48_000, 1_000)
    pelne = opoznienia(n, lacza, 1)
    wynik = w_czasie(lambda: trasa(n, lacza, 1, n - 1), 0.5, "trasa, n = 16 000")
    assert wynik[0] == pelne[n - 1]


def test_wydajnosc_awarie_sredni_rozmiar():
    rng = random.Random(606)
    n = 3_000
    lacza = losowa_siec(rng, n, 6_000, 10)
    awarie = rng.sample(range(len(lacza)), 3_000)
    wynik = w_czasie(lambda: skladowe_po_awariach(n, lacza, awarie), 0.5, "awarie, n = 3000, q = 3000")
    assert wynik[-50:] == wzor_awarie_szybki(n, lacza, awarie)[-50:]


def wzor_awarie_szybki(n, lacza, awarie):
    # kontrola na końcówce: tylko ostatnie 50 stanów liczone od zera
    wynik = [None] * len(awarie)
    for i in range(len(awarie) - 50, len(awarie)):
        zepsute = set(awarie[: i + 1])
        wynik[i] = wzor_skladowe(n, [(a, b) for j, (a, b, _) in enumerate(lacza) if j not in zepsute])
    return wynik


def test_wydajnosc_szkielet_sredni_rozmiar():
    rng = random.Random(607)
    n = 16_000
    lacza = [(i, i + 1, rng.randint(1, 1_000)) for i in range(n - 1)] + losowa_siec(rng, n, 32_000, 1_000)
    w_czasie(lambda: koszt_szkieletu(n, lacza), 0.5, "koszt_szkieletu, n = 16 000")


def test_wydajnosc_maksymalne_dane():
    rng = random.Random(608)
    n, m = 50_000, 100_000
    lacza = losowa_siec(rng, n, m, 10**6)
    d = w_czasie(lambda: opoznienia(n, lacza, 0), 3.0, "opoznienia, n = 50 000, m = 100 000")
    osiagalny = max(range(n), key=lambda v: d[v])
    wynik = w_czasie(lambda: trasa(n, lacza, 0, osiagalny), 3.0, "trasa, n = 50 000")
    assert wynik[0] == d[osiagalny]
    awarie = rng.sample(range(m), m)
    wynik = w_czasie(lambda: skladowe_po_awariach(n, lacza, awarie), 2.0, "awarie, q = 100 000")
    assert wynik[-1] == n
    w_czasie(lambda: koszt_szkieletu(n, lacza), 2.0, "koszt_szkieletu, m = 100 000")


def test_wydajnosc_pamiec_liniowa():
    # wymaganie: O(n + m) pamięci (żadnych macierzy n x n)
    rng = random.Random(609)
    n = 5_000
    lacza = losowa_siec(rng, n, 10_000, 1_000)
    awarie = rng.sample(range(len(lacza)), 5_000)
    for opis, fn in [
        ("opoznienia", lambda: opoznienia(n, lacza, 0)),
        ("skladowe_po_awariach", lambda: skladowe_po_awariach(n, lacza, awarie)),
        ("koszt_szkieletu", lambda: koszt_szkieletu(n, lacza)),
    ]:
        _, bajty = szczyt_pamieci(fn)
        assert bajty < 5_000_000, f"{opis} zużywa {bajty} B, wymagane O(n + m)"


def test_wydajnosc_dlugi_lancuch_bez_rekursji():
    n = 50_000
    lacza = [(i, i + 1, 1) for i in range(n - 1)]
    koszt, sciezka = trasa(n, lacza, 0, n - 1)
    assert koszt == n - 1 and sciezka == list(range(n))
    awarie = list(range(n - 1))
    wynik = skladowe_po_awariach(n, lacza, awarie)
    assert wynik[0] == 2 and wynik[-1] == n
