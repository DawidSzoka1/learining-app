"""Testy ukryte: losowe porównanie z prostą wersją wzorcową, przypadki brzegowe, czas i pamięć."""

import random

from rozwiazanie import Kalendarz, minimalna_liczba_sal, przydziel_sale, wolne_okna
from testhelpers import szczyt_pamieci, w_czasie

# ----------------------------------------------------------------------------- wersje wzorcowe (brute force)


def wzor_sale(spotkania):
    # na małych liczbach: liczba spotkań trwających w każdej jednostce czasu
    if not spotkania:
        return 0
    return max(sum(1 for s, k in spotkania if s <= t < k) for t in range(min(s for s, _ in spotkania),
                                                                         max(k for _, k in spotkania)))


def wzor_przydzial(spotkania):
    # dosłownie reguła z treści: sale jako lista list przydzielonych spotkań
    sale = []
    wynik = [None] * len(spotkania)
    for i in sorted(range(len(spotkania)), key=lambda i: (spotkania[i][0], i)):
        s, k = spotkania[i]
        for nr, lista in enumerate(sale):
            if all(spotkania[j][1] <= s for j in lista):
                lista.append(i)
                wynik[i] = nr
                break
        else:
            sale.append([i])
            wynik[i] = len(sale) - 1
    return wynik


def wzor_okna(spotkania, od, do, min_dlugosc):
    # jednostka po jednostce: czy chwila t jest zajęta
    zajete = {t for s, k in spotkania for t in range(s, k)}
    wynik = []
    t = od
    while t < do:
        if t in zajete:
            t += 1
            continue
        a = t
        while t < do and t not in zajete:
            t += 1
        if t - a >= min_dlugosc:
            wynik.append((a, t))
    return wynik


class WzorKalendarz:
    def __init__(self):
        self.r = {}

    def rezerwuj(self, s, k):
        if any(set(range(s, k)) & set(range(a, b)) for a, b in self.r.items()):
            return False
        self.r[s] = k
        return True

    def anuluj(self, s):
        return self.r.pop(s, None) is not None

    def ile_kolizji(self, od, do):
        return sum(1 for a, b in self.r.items() if set(range(a, b)) & set(range(od, do)))


def losowe_spotkania(rng, n, zakres, maks_dl):
    wynik = []
    for _ in range(n):
        s = rng.randint(0, zakres)
        wynik.append((s, s + rng.randint(1, maks_dl)))
    return wynik


# ----------------------------------------------------------------------------- poprawność


def test_losowe_sale_i_przydzial():
    rng = random.Random(501)
    for _ in range(400):
        sp = losowe_spotkania(rng, rng.randint(0, 12), 20, rng.choice([1, 3, 8]))
        assert minimalna_liczba_sal(sp) == wzor_sale(sp), sp
        assert przydziel_sale(sp) == wzor_przydzial(sp), sp


def test_przydzial_jest_poprawny_i_optymalny():
    rng = random.Random(502)
    for _ in range(50):
        sp = losowe_spotkania(rng, 300, 1_000, 60)
        sale = przydziel_sale(sp)
        assert max(sale) + 1 == minimalna_liczba_sal(sp)
        po_salach = {}
        for (s, k), nr in zip(sp, sale):
            po_salach.setdefault(nr, []).append((s, k))
        for lista in po_salach.values():
            lista.sort()
            assert all(lista[i][1] <= lista[i + 1][0] for i in range(len(lista) - 1))


def test_losowe_wolne_okna():
    rng = random.Random(503)
    for _ in range(400):
        sp = losowe_spotkania(rng, rng.randint(0, 8), 30, 6)
        od = rng.randint(-3, 25)
        do = od + rng.randint(1, 20)
        m = rng.randint(1, 4)
        assert wolne_okna(sp, od, do, m) == wzor_okna(sp, od, do, m), (sp, od, do, m)


def test_losowy_kalendarz():
    rng = random.Random(504)
    for _ in range(100):
        k, w = Kalendarz(), WzorKalendarz()
        for _ in range(40):
            r = rng.random()
            if r < 0.5:
                s = rng.randint(0, 30)
                e = s + rng.randint(1, 6)
                assert k.rezerwuj(s, e) == w.rezerwuj(s, e)
            elif r < 0.7:
                s = rng.choice(list(w.r) or [0]) if rng.random() < 0.7 else rng.randint(0, 30)
                assert k.anuluj(s) == w.anuluj(s)
            else:
                od = rng.randint(-2, 35)
                do = od + rng.randint(1, 10)
                assert k.ile_kolizji(od, do) == w.ile_kolizji(od, do), (w.r, od, do)


def test_brzegowe():
    assert minimalna_liczba_sal([(0, 10**9)]) == 1
    assert minimalna_liczba_sal([(5, 6)] * 4) == 4
    assert przydziel_sale([(5, 6)] * 3) == [0, 1, 2]
    assert przydziel_sale([]) == []
    # spotkania stykające się końcami: jedna sala
    assert przydziel_sale([(3, 4), (1, 2), (2, 3)]) == [0, 0, 0]
    assert wolne_okna([(0, 10)], 2, 5, 1) == []
    assert wolne_okna([(0, 2), (2, 4)], 0, 6, 1) == [(4, 6)]  # styk to nie luka
    assert wolne_okna([(5, 7)], 0, 10, 6) == []
    assert wolne_okna([(5, 7), (1, 20)], 0, 10, 1) == [(0, 1)]  # zawieranie
    k = Kalendarz()
    assert k.ile_kolizji(0, 1) == 0
    assert k.anuluj(3) is False
    assert k.rezerwuj(5, 10) and not k.rezerwuj(5, 6) and not k.rezerwuj(4, 11) and not k.rezerwuj(6, 7)
    assert k.rezerwuj(10, 11) and k.rezerwuj(4, 5)
    assert k.ile_kolizji(5, 10) == 1
    assert k.ile_kolizji(4, 11) == 3
    assert k.ile_kolizji(10, 11) == 1
    assert k.ile_kolizji(11, 12) == 0


# ----------------------------------------------------------------------------- wydajność


def test_wydajnosc_sale_sredni_rozmiar():
    rng = random.Random(505)
    # 12 000 spotkań w krótkim okresie: prawie wszystkie trwają naraz, więc sal jest kilka tysięcy
    sp = losowe_spotkania(rng, 12_000, 2_000, 20_000)
    oczekiwane = wzor_sale_szybki(sp)
    assert w_czasie(lambda: minimalna_liczba_sal(sp), 0.5, "minimalna_liczba_sal, n = 12 000") == oczekiwane
    sale = w_czasie(lambda: przydziel_sale(sp), 0.5, "przydziel_sale, n = 12 000")
    assert max(sale) + 1 == oczekiwane


def wzor_sale_szybki(sp):
    # niezależna kontrola dla dużych danych: zdarzenia (czas, +1/-1), koniec przed początkiem przy remisie
    zdarzenia = sorted([(s, 1) for s, _ in sp] + [(k, -1) for _, k in sp])
    trwa = naj = 0
    for _, d in zdarzenia:
        trwa += d
        naj = max(naj, trwa)
    return naj


def test_wydajnosc_kalendarz_sredni_rozmiar():
    rng = random.Random(506)
    ops = []
    for i in range(8_000):
        ops.append(("r", i * 10, i * 10 + rng.randint(1, 10)))
    rng.shuffle(ops)
    for _ in range(8_000):
        od = rng.randint(0, 80_000)
        ops.append(("q", od, od + rng.randint(1, 5_000)))

    def wykonaj():
        k = Kalendarz()
        suma = 0
        for op, a, b in ops:
            if op == "r":
                suma += k.rezerwuj(a, b)
            else:
                suma += k.ile_kolizji(a, b)
        return suma

    w_czasie(wykonaj, 0.5, "Kalendarz, 16 000 operacji")


def test_wydajnosc_okna_sredni_rozmiar():
    rng = random.Random(507)
    sp = losowe_spotkania(rng, 20_000, 10**7, 100)
    okna = w_czasie(lambda: wolne_okna(sp, 0, 10**7, 1), 0.5, "wolne_okna, n = 20 000")
    assert okna[:50] == wzor_okna(sp, 0, okna[50][0], 1)[:50]


def test_wydajnosc_maksymalne_dane():
    rng = random.Random(508)
    n = 100_000
    sp = losowe_spotkania(rng, n, 10**9, 10**6)
    w_czasie(lambda: minimalna_liczba_sal(sp), 1.0, "minimalna_liczba_sal, n = 100 000")
    w_czasie(lambda: przydziel_sale(sp), 1.5, "przydziel_sale, n = 100 000")
    w_czasie(lambda: wolne_okna(sp, 0, 10**9, 1), 1.0, "wolne_okna, n = 100 000")
    gesto = losowe_spotkania(rng, n, 10**5, 10**4)  # ok. 5000 sal naraz
    sale = w_czasie(lambda: przydziel_sale(gesto), 2.0, "przydziel_sale, wiele sal")
    assert max(sale) + 1 == wzor_sale_szybki(gesto)
    starty = list(range(0, 20 * 40_000, 20))
    rng.shuffle(starty)
    zapytania = [(t, t + rng.randint(1, 10**4)) for t in (rng.randint(0, 20 * 40_000) for _ in range(40_000))]

    def kalendarz():
        k = Kalendarz()
        for s in starty:
            k.rezerwuj(s, s + 15)
        wynik = [k.ile_kolizji(a, b) for a, b in zapytania]
        for s in starty[:20_000]:
            k.anuluj(s)
        return wynik

    w_czasie(kalendarz, 2.0, "Kalendarz, 100 000 operacji, 40 000 rezerwacji")


def test_wydajnosc_pamiec_niezalezna_od_zakresu_czasu():
    # wymaganie: pamięć O(n), niezależna od wartości czasów (bez tablicy indeksowanej czasem)
    rng = random.Random(509)
    sp = losowe_spotkania(rng, 20_000, 10**7, 10**4)
    wynik, bajty = szczyt_pamieci(lambda: minimalna_liczba_sal(sp))
    assert wynik == wzor_sale_szybki(sp)
    assert bajty < 5_000_000, f"minimalna_liczba_sal zużywa {bajty} B, wymagane O(n)"
