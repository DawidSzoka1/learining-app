"""Testy ukryte: losowe porównanie z prostą wersją wzorcową, przypadki brzegowe, czas i pamięć."""

import random
from functools import lru_cache

from rozwiazanie import czas_minimalny, harmonogram, kolejnosc, znajdz_cykl
from testhelpers import szczyt_pamieci, w_czasie

# ----------------------------------------------------------------------------- wersje wzorcowe (brute force)


def wzor_kolejnosc(n, zal):
    pozostale = set(range(n))
    wynik = []
    while pozostale:
        gotowe = [v for v in pozostale if not any(b == v and a in pozostale for a, b in zal)]
        if not gotowe:
            return None
        v = min(gotowe)
        pozostale.remove(v)
        wynik.append(v)
    return wynik


def wzor_czas(n, czasy, zal):
    if wzor_kolejnosc(n, zal) is None:
        return None

    @lru_cache(maxsize=None)
    def koniec(v):
        return czasy[v] + max((koniec(a) for a, b in zal if b == v), default=0)

    return max(koniec(v) for v in range(n))


def wzor_harmonogram(n, czasy, zal, workery):
    # symulacja sekunda po sekundzie
    if wzor_kolejnosc(n, zal) is None:
        return None
    start = [None] * n
    t = 0
    while None in start:
        skonczone = {v for v in range(n) if start[v] is not None and start[v] + czasy[v] <= t}
        zajeci = sum(1 for v in range(n) if start[v] is not None and v not in skonczone)
        for v in range(n):
            if zajeci < workery and start[v] is None and all(a in skonczone for a, b in zal if b == v):
                start[v] = t
                zajeci += 1
        t += 1
    return start


def jest_cyklem(cykl, zal):
    krawedzie = set(zal)
    return (
        isinstance(cykl, list)
        and len(cykl) >= 2
        and len(set(cykl)) == len(cykl)
        and all((cykl[i], cykl[(i + 1) % len(cykl)]) in krawedzie for i in range(len(cykl)))
    )


def losowy_graf(rng, n, m, z_cyklem=False):
    """Krawędzie zgodne z losową permutacją (DAG); opcjonalnie jedna krawędź „pod prąd” (zwykle cykl)."""
    perm = list(range(n))
    rng.shuffle(perm)
    zal = []
    if n >= 2:
        for _ in range(m):
            i, j = sorted(rng.sample(range(n), 2))
            zal.append((perm[i], perm[j]))
        if z_cyklem:
            i, j = sorted(rng.sample(range(n), 2))
            zal.append((perm[j], perm[i]))
    return zal


# ----------------------------------------------------------------------------- poprawność


def test_losowe_kolejnosc_i_cykle():
    rng = random.Random(201)
    for _ in range(400):
        n = rng.randint(1, 9)
        zal = losowy_graf(rng, n, rng.randint(0, 14), z_cyklem=rng.random() < 0.4)
        oczekiwane = wzor_kolejnosc(n, zal)
        assert kolejnosc(n, zal) == oczekiwane, (n, zal)
        cykl = znajdz_cykl(n, zal)
        if oczekiwane is None:
            assert jest_cyklem(cykl, zal), (n, zal, cykl)
        else:
            assert cykl is None, (n, zal, cykl)


def test_losowe_czasy():
    rng = random.Random(202)
    for _ in range(300):
        n = rng.randint(1, 8)
        zal = losowy_graf(rng, n, rng.randint(0, 12), z_cyklem=rng.random() < 0.2)
        czasy = [rng.randint(1, 5) for _ in range(n)]
        assert czas_minimalny(n, czasy, zal) == wzor_czas(n, czasy, zal), (n, czasy, zal)
        w = rng.randint(1, 4)
        assert harmonogram(n, czasy, zal, w) == wzor_harmonogram(n, czasy, zal, w), (n, czasy, zal, w)


def test_brzegowe():
    assert kolejnosc(1, []) == [0]
    assert czas_minimalny(1, [7], []) == 7
    assert harmonogram(1, [7], [], 3) == [0]
    assert znajdz_cykl(1, []) is None
    # powtórzona zależność
    assert kolejnosc(2, [(1, 0), (1, 0)]) == [1, 0]
    assert harmonogram(2, [2, 3], [(1, 0), (1, 0)], 5) == [3, 0]
    # więcej workerów niż usług, brak zależności
    assert harmonogram(3, [4, 1, 2], [], 10) == [0, 0, 0]
    # jeden worker: kolejność po numerach gotowych
    assert harmonogram(3, [4, 1, 2], [], 1) == [0, 4, 5]
    # cykl dwóch usług
    zal = [(0, 1), (1, 0)]
    assert jest_cyklem(znajdz_cykl(3, zal), zal)
    assert harmonogram(3, [1, 1, 1], zal, 1) is None
    # jednoczesne zakończenia zwalniają workerów naraz
    assert harmonogram(4, [2, 2, 1, 1], [(0, 3)], 2) == [0, 0, 2, 2]


# ----------------------------------------------------------------------------- wydajność


def test_wydajnosc_kolejnosc_sredni_graf():
    rng = random.Random(203)
    n = 12_000
    zal = losowy_graf(rng, n, 24_000)
    wynik = w_czasie(lambda: kolejnosc(n, zal), 0.5, "kolejnosc, n = 12 000")
    pozycja = {v: i for i, v in enumerate(wynik)}
    assert len(wynik) == n and all(pozycja[a] < pozycja[b] for a, b in zal)


def test_wydajnosc_harmonogram_sredni_graf():
    rng = random.Random(204)
    n = 8_000
    zal = losowy_graf(rng, n, 16_000)
    czasy = [rng.randint(1, 100) for _ in range(n)]
    start = w_czasie(lambda: harmonogram(n, czasy, zal, 8), 0.5, "harmonogram, n = 8000")
    assert all(start[a] + czasy[a] <= start[b] for a, b in zal)


def test_wydajnosc_czas_odwrocony_lancuch():
    n = 10_000
    zal = [(i, i + 1) for i in reversed(range(n - 1))]
    czasy = [2] * n
    assert w_czasie(lambda: czas_minimalny(n, czasy, zal), 0.5, "czas_minimalny, łańcuch 10 000") == 2 * n


def test_wydajnosc_cykl_sredni_graf():
    rng = random.Random(205)
    n = 6_000
    # łańcuch 0 -> 1 -> ... -> n-1 plus losowe krawędzie „do przodu”: z każdego wierzchołka widać resztę łańcucha
    zal = [(i, i + 1) for i in range(n - 1)]
    for _ in range(12_000):
        i, j = sorted(rng.sample(range(n), 2))
        zal.append((i, j))
    rng.shuffle(zal)
    assert w_czasie(lambda: znajdz_cykl(n, zal), 0.5, "znajdz_cykl, n = 6000") is None


def test_wydajnosc_maksymalne_dane():
    rng = random.Random(206)
    n, m = 100_000, 200_000
    zal = losowy_graf(rng, n, m)
    czasy = [rng.randint(1, 10_000) for _ in range(n)]
    wynik = w_czasie(lambda: kolejnosc(n, zal), 2.0, "kolejnosc, n = 100 000")
    assert len(wynik) == n
    w_czasie(lambda: czas_minimalny(n, czasy, zal), 2.0, "czas_minimalny, n = 100 000")
    w_czasie(lambda: harmonogram(n, czasy, zal, 16), 2.5, "harmonogram, n = 100 000")
    assert w_czasie(lambda: znajdz_cykl(n, zal), 2.0, "znajdz_cykl, n = 100 000") is None
    zal_c = zal + [(wynik[-1], wynik[0])]
    zal_c += [(wynik[i], wynik[i + 1]) for i in range(n - 1)]
    assert jest_cyklem(w_czasie(lambda: znajdz_cykl(n, zal_c), 2.0, "znajdz_cykl z cyklem"), zal_c)


def test_wydajnosc_pamiec_liniowa():
    # wymaganie: O(n + m) pamięci (bez macierzy n x n)
    rng = random.Random(207)
    n, m = 5_000, 10_000
    zal = losowy_graf(rng, n, m)
    czasy = [rng.randint(1, 100) for _ in range(n)]
    _, bajty = szczyt_pamieci(lambda: harmonogram(n, czasy, zal, 4))
    assert bajty < 4_000_000, f"harmonogram zużywa {bajty} B, wymagane O(n + m)"
    _, bajty = szczyt_pamieci(lambda: znajdz_cykl(n, zal))
    assert bajty < 4_000_000, f"znajdz_cykl zużywa {bajty} B, wymagane O(n + m)"


def test_wydajnosc_dlugi_lancuch_bez_rekursji():
    n = 100_000
    zal = [(i, i + 1) for i in range(n - 1)]
    assert znajdz_cykl(n, zal) is None
    zal.append((n - 1, 0))
    cykl = znajdz_cykl(n, zal)
    assert jest_cyklem(cykl, zal) and len(cykl) == n
    assert czas_minimalny(n - 1, [1] * (n - 1), [(i, i + 1) for i in range(n - 2)]) == n - 1
