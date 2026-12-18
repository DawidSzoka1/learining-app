"""Testy ukryte: losowe porównanie z prostą wersją wzorcową, przypadki brzegowe, czas i pamięć."""

import random

from rozwiazanie import Cache
from testhelpers import szczyt_pamieci, w_czasie


class Wzor:
    """Prosta wersja wzorcowa: słownik z licznikiem ostatniego użycia, wszystko liczone przeglądem."""

    def __init__(self, pojemnosc):
        self.poj = pojemnosc
        self.d = {}  # klucz -> [wartosc, rozmiar, wygasa, ostatnie_uzycie]
        self.zegar = 0

    def _czysc(self, teraz):
        for k in [k for k, v in self.d.items() if v[2] is not None and v[2] <= teraz]:
            del self.d[k]

    def _tik(self):
        self.zegar += 1
        return self.zegar

    def put(self, klucz, wartosc, rozmiar, teraz, ttl=None):
        self._czysc(teraz)
        self.d.pop(klucz, None)
        if rozmiar > self.poj:
            return False
        self.d[klucz] = [wartosc, rozmiar, None if ttl is None else teraz + ttl, self._tik()]
        while sum(v[1] for v in self.d.values()) > self.poj:
            najstarszy = min(self.d, key=lambda k: self.d[k][3])
            del self.d[najstarszy]
        return True

    def get(self, klucz, teraz):
        self._czysc(teraz)
        if klucz not in self.d:
            return None
        self.d[klucz][3] = self._tik()
        return self.d[klucz][0]

    def usun(self, klucz, teraz):
        self._czysc(teraz)
        return self.d.pop(klucz, None) is not None

    def zajete(self, teraz):
        self._czysc(teraz)
        return sum(v[1] for v in self.d.values())

    def liczba(self, teraz):
        self._czysc(teraz)
        return len(self.d)


def losowy_scenariusz(rng, n_ops, klucze, poj, maks_rozmiar, maks_ttl, maks_krok):
    ops = []
    teraz = 0
    for i in range(n_ops):
        teraz += rng.randint(0, maks_krok)
        k = rng.choice(klucze)
        r = rng.random()
        if r < 0.45:
            ttl = None if rng.random() < 0.4 else rng.randint(1, maks_ttl)
            ops.append(("put", k, f"v{i}", rng.randint(1, maks_rozmiar), teraz, ttl))
        elif r < 0.75:
            ops.append(("get", k, teraz))
        elif r < 0.85:
            ops.append(("usun", k, teraz))
        elif r < 0.93:
            ops.append(("zajete", teraz))
        else:
            ops.append(("liczba", teraz))
    return ops


def wykonaj(obiekt, ops):
    wyniki = []
    for op in ops:
        if op[0] == "put":
            _, k, v, rozmiar, teraz, ttl = op
            wyniki.append(obiekt.put(k, v, rozmiar, teraz, ttl))
        elif op[0] in ("get", "usun"):
            wyniki.append(getattr(obiekt, op[0])(op[1], op[2]))
        else:
            wyniki.append(getattr(obiekt, op[0])(op[1]))
    return wyniki


def test_losowe_male():
    rng = random.Random(401)
    for _ in range(300):
        poj = rng.randint(1, 30)
        klucze = [chr(97 + i) for i in range(rng.randint(1, 6))]
        ops = losowy_scenariusz(rng, 40, klucze, poj, rng.randint(1, 35), rng.randint(1, 6), rng.randint(0, 2))
        oczekiwane = wykonaj(Wzor(poj), ops)
        assert wykonaj(Cache(poj), ops) == oczekiwane, (poj, ops)


def test_losowe_dlugie():
    rng = random.Random(402)
    for _ in range(10):
        poj = rng.randint(100, 1000)
        klucze = [f"k{i}" for i in range(40)]
        ops = losowy_scenariusz(rng, 2_000, klucze, poj, 120, 50, 3)
        assert wykonaj(Cache(poj), ops) == wykonaj(Wzor(poj), ops)


def test_brzegowe():
    c = Cache(10)
    assert c.get("x", 0) is None
    assert c.usun("x", 0) is False
    assert c.zajete(0) == 0 and c.liczba(0) == 0
    # wpis dokładnie równy pojemności
    assert c.put("a", 1, 10, 0) is True
    assert c.put("b", 2, 1, 0) is True  # wyrzuca a
    assert c.get("a", 0) is None and c.get("b", 0) == 2
    # ttl = 1: żyje tylko w chwili włożenia
    assert c.put("t", 3, 1, 5, ttl=1) is True
    assert c.get("t", 5) == 3
    assert c.get("t", 6) is None
    # nadpisanie z ttl na bez ttl: stary termin wygaśnięcia nie może usunąć nowej wersji
    c = Cache(100)
    c.put("k", "stara", 5, 0, ttl=3)
    c.put("k", "nowa", 5, 1)
    assert c.get("k", 10) == "nowa"
    # nadpisanie bez ttl na ttl
    c.put("k", "z ttl", 5, 11, ttl=2)
    assert c.get("k", 12) == "z ttl"
    assert c.get("k", 13) is None
    # get odświeża kolejność, ale nie termin wygaśnięcia
    c = Cache(3)
    c.put("a", "A", 1, 0, ttl=5)
    c.put("b", "B", 1, 0)
    c.put("c", "C", 1, 0)
    assert c.get("a", 4) == "A"
    c.put("d", "D", 1, 4)  # wylatuje b (najdawniej użyty)
    assert c.get("b", 4) is None
    assert c.liczba(5) == 2  # a wygasło w chwili 5
    # wygaśnięcie zwalnia miejsce, zanim trzeba będzie wyrzucać
    c = Cache(10)
    c.put("x", "X", 6, 0, ttl=2)
    c.put("y", "Y", 4, 0)
    c.put("z", "Z", 6, 2)  # x już wygasło: y zostaje
    assert c.get("y", 2) == "Y"
    # duże liczby
    c = Cache(10**12)
    assert c.put("big", "B", 10**12, 10**12, ttl=10**12) is True
    assert c.zajete(2 * 10**12 - 1) == 10**12
    assert c.zajete(2 * 10**12) == 0


# ----------------------------------------------------------------------------- wydajność


def test_wydajnosc_sredni_cache():
    rng = random.Random(403)
    klucze = [f"klucz{i}" for i in range(4_000)]
    ops = losowy_scenariusz(rng, 40_000, klucze, 10**6, 300, 5_000, 1)
    wyniki = w_czasie(lambda: wykonaj(Cache(10**6), ops), 0.5, "40 000 operacji, ok. 3000 wpisów")
    assert len(wyniki) == 40_000


def test_wydajnosc_maksymalne_dane():
    rng = random.Random(404)
    klucze = [f"klucz{i}" for i in range(100_000)]
    ops = losowy_scenariusz(rng, 200_000, klucze, 10**7, 1_000, 10**5, 2)
    wyniki = w_czasie(lambda: wykonaj(Cache(10**7), ops), 3.0, "200 000 operacji, do 100 000 kluczy")
    assert len(wyniki) == 200_000
    # dużo wyrzucania: mała pojemność
    ops = losowy_scenariusz(rng, 200_000, klucze, 50_000, 1_000, 10**5, 2)
    w_czasie(lambda: wykonaj(Cache(50_000), ops), 3.0, "200 000 operacji, ciągłe wyrzucanie")


def test_wydajnosc_pamiec_nie_rosnie_z_liczba_operacji():
    # wymaganie: pamięć O(liczba żywych wpisów). Tu żywych jest najwyżej ok. 100,
    # a operacji put z ttl 60 000 (nadpisania tych samych kluczy i wpisy, które szybko wygasają).
    rng = random.Random(405)
    nadpisania = [(f"k{rng.randrange(50)}", rng.randint(1, 10)) for _ in range(30_000)]
    krotkie = [f"tmp{i}" for i in range(30_000)]

    def scenariusz():
        c = Cache(10**9)
        for i, (k, rozmiar) in enumerate(nadpisania):
            c.put(k, "v", rozmiar, i, ttl=10**9)
        start = len(nadpisania)
        for i, k in enumerate(krotkie):
            c.put(k, "v", 1, start + i, ttl=20)
        return c.liczba(start + len(krotkie))

    wynik, bajty = szczyt_pamieci(scenariusz)
    assert wynik == 50 + 19  # 50 kluczy bez wygaśnięcia + krótkie z ostatnich 19 chwil
    assert bajty < 1_500_000, f"cache zużywa {bajty} B przy ok. 70 żywych wpisach; wymagane O(liczba żywych)"
