"""Testy ukryte: losowe porównanie z prostą wersją wzorcową, przypadki brzegowe, czas i pamięć."""

import random

from rozwiazanie import bledy_w_przedzialach, percentyle, szczyt_ruchu, top_endpointy
from testhelpers import szczyt_pamieci, w_czasie

# ----------------------------------------------------------------------------- wersje wzorcowe (brute force)


def wzor_top(logi, k):
    nazwy = sorted({e[1] for e in logi})
    pary = [(nazwa, sum(1 for e in logi if e[1] == nazwa)) for nazwa in nazwy]
    pary.sort(key=lambda p: -p[1])  # sortowanie stabilne: remisy zostają alfabetycznie
    return pary[:k]


def wzor_szczyt(logi, w):
    najlepsze = None
    for s in sorted({e[0] for e in logi}):
        ile = sum(1 for e in logi if s <= e[0] <= s + w - 1)
        if najlepsze is None or ile > najlepsze[0]:
            najlepsze = (ile, s)
    return najlepsze


def wzor_percentyle(logi, p):
    wynik = {}
    for nazwa in {e[1] for e in logi}:
        czasy = sorted(e[3] for e in logi if e[1] == nazwa)
        # najmniejsza wartość v, przy której co najmniej p% pomiarów jest <= v
        for v in czasy:
            if 100 * sum(1 for c in czasy if c <= v) >= p * len(czasy):
                wynik[nazwa] = v
                break
    return wynik


def wzor_bledy(logi, zapytania):
    return [len([e for e in logi if e[2] >= 500 and od <= e[0] <= do]) for od, do in zapytania]


def losowe_logi(rng, n, rozpietosc, ile_endpointow):
    czasy = sorted(rng.randint(0, rozpietosc) for _ in range(n))
    endpointy = [f"/e{i}" for i in range(ile_endpointow)]
    statusy = [200, 200, 200, 201, 301, 404, 500, 502, 503]
    return [(t, rng.choice(endpointy), rng.choice(statusy), rng.randint(1, 50)) for t in czasy]


# ----------------------------------------------------------------------------- poprawność


def test_losowe_top():
    rng = random.Random(101)
    for _ in range(300):
        logi = losowe_logi(rng, rng.randint(1, 30), 20, rng.randint(1, 6))
        k = rng.randint(1, 8)
        assert top_endpointy(logi, k) == wzor_top(logi, k), (logi, k)


def test_losowe_szczyt():
    rng = random.Random(102)
    for _ in range(400):
        logi = losowe_logi(rng, rng.randint(1, 30), rng.choice([5, 30, 1000]), 3)
        w = rng.randint(1, 12)
        assert szczyt_ruchu(logi, w) == wzor_szczyt(logi, w), (logi, w)


def test_losowe_percentyle():
    rng = random.Random(103)
    for _ in range(300):
        logi = losowe_logi(rng, rng.randint(1, 30), 50, rng.randint(1, 4))
        p = rng.choice([1, 25, 50, 51, 90, 95, 99, 100, rng.randint(1, 100)])
        assert percentyle(logi, p) == wzor_percentyle(logi, p), (logi, p)


def test_losowe_bledy():
    rng = random.Random(104)
    for _ in range(300):
        logi = losowe_logi(rng, rng.randint(1, 30), 40, 2)
        zapytania = []
        for _ in range(rng.randint(0, 10)):
            od = rng.randint(-5, 45)
            zapytania.append((od, od + rng.randint(0, 20)))
        assert bledy_w_przedzialach(logi, zapytania) == wzor_bledy(logi, zapytania), (logi, zapytania)


def test_brzegowe():
    jeden = [(5, "/a", 503, 7)]
    assert top_endpointy(jeden, 3) == [("/a", 1)]
    assert szczyt_ruchu(jeden, 10**9) == (1, 5)
    assert percentyle(jeden, 1) == {"/a": 7}
    assert bledy_w_przedzialach(jeden, [(5, 5), (0, 4), (6, 10**9)]) == [1, 0, 0]
    # wszystkie żądania w tej samej sekundzie
    rowno = [(3, "/a", 200, i) for i in range(1, 11)]
    assert szczyt_ruchu(rowno, 1) == (10, 3)
    assert percentyle(rowno, 10) == {"/a": 1}
    assert percentyle(rowno, 11) == {"/a": 2}
    # okno szersze niż cały log
    logi = [(0, "/a", 200, 1), (10**9, "/b", 500, 1)]
    assert szczyt_ruchu(logi, 10**9) == (1, 0)
    assert szczyt_ruchu(logi, 10**9 + 1) == (2, 0)
    # brak błędów
    assert bledy_w_przedzialach([(1, "/a", 200, 1)], [(0, 10)]) == [0]


def test_nie_zmienia_wejscia():
    rng = random.Random(105)
    logi = losowe_logi(rng, 50, 100, 5)
    kopia = list(logi)
    top_endpointy(logi, 3)
    szczyt_ruchu(logi, 10)
    percentyle(logi, 90)
    bledy_w_przedzialach(logi, [(0, 50)])
    assert logi == kopia


# ----------------------------------------------------------------------------- wydajność


def test_wydajnosc_szczyt_gesty_ruch():
    # 15 tys. żądań w ciągu 10 tys. sekund, okno 5 tys. sekund: okno obejmuje połowę logu
    rng = random.Random(106)
    logi = losowe_logi(rng, 15_000, 10_000, 20)
    wynik = w_czasie(lambda: szczyt_ruchu(logi, 5_000), 0.5, "szczyt_ruchu")
    assert wynik == szczyt_ruchu_kontrolny(logi, 5_000)


def szczyt_ruchu_kontrolny(logi, w):
    # niezależna wersja O(n log n): dla każdego startu wyszukiwanie binarne końca okna
    from bisect import bisect_right

    czasy = [e[0] for e in logi]
    najlepsze = (0, czasy[0])
    for i, t in enumerate(czasy):
        if i and czasy[i - 1] == t:
            continue
        ile = bisect_right(czasy, t + w - 1) - i
        if ile > najlepsze[0]:
            najlepsze = (ile, t)
    return najlepsze


def test_wydajnosc_bledy_wiele_zapytan():
    rng = random.Random(107)
    logi = losowe_logi(rng, 20_000, 100_000, 50)
    zapytania = []
    for _ in range(5_000):
        od = rng.randint(0, 100_000)
        zapytania.append((od, od + rng.randint(0, 50_000)))
    wynik = w_czasie(lambda: bledy_w_przedzialach(logi, zapytania), 0.5, "bledy_w_przedzialach")
    assert wynik[:20] == wzor_bledy(logi, zapytania[:20])


def test_wydajnosc_percentyle_wiele_endpointow():
    rng = random.Random(108)
    logi = losowe_logi(rng, 50_000, 10**6, 5_000)
    wynik = w_czasie(lambda: percentyle(logi, 95), 1.0, "percentyle")
    assert len(wynik) == len({e[1] for e in logi})


def test_wydajnosc_maksymalne_dane():
    rng = random.Random(109)
    n = 200_000
    logi = losowe_logi(rng, n, 10**9, 10_000)
    zapytania = []
    for _ in range(100_000):
        od = rng.randint(0, 10**9)
        zapytania.append((od, rng.randint(od, 10**9)))
    top = w_czasie(lambda: top_endpointy(logi, 10), 1.0, "top_endpointy, n = 200 000")
    assert [p[1] for p in top] == sorted((p[1] for p in top), reverse=True)
    w_czasie(lambda: szczyt_ruchu(logi, 10**8), 1.5, "szczyt_ruchu, n = 200 000")
    w_czasie(lambda: percentyle(logi, 99), 2.0, "percentyle, n = 200 000")
    w_czasie(lambda: bledy_w_przedzialach(logi, zapytania), 2.0, "bledy_w_przedzialach, q = 100 000")


def test_wydajnosc_pamiec_szczyt_bez_kopii():
    # wymaganie: szczyt_ruchu w O(1) dodatkowej pamięci (bez kopiowania listy czasów)
    rng = random.Random(110)
    logi = losowe_logi(rng, 50_000, 10**6, 10)
    wynik, bajty = szczyt_pamieci(lambda: szczyt_ruchu(logi, 1_000))
    assert wynik == szczyt_ruchu_kontrolny(logi, 1_000)
    assert bajty < 50_000, f"szczyt_ruchu zużywa {bajty} B dodatkowej pamięci, wymagane O(1)"


def test_wydajnosc_pamiec_top_bez_listy_nazw():
    # wymaganie: top_endpointy w O(D) pamięci, D = liczba różnych endpointów (tu 20, a wpisów 50 000)
    rng = random.Random(111)
    logi = losowe_logi(rng, 50_000, 10**6, 20)
    wynik, bajty = szczyt_pamieci(lambda: top_endpointy(logi, 3))
    assert len(wynik) == 3
    assert bajty < 100_000, f"top_endpointy zużywa {bajty} B dodatkowej pamięci, wymagane O(D)"
