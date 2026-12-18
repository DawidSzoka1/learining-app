"""Testy ukryte: losowe porównanie z prostą wersją (lista wszystkich zdarzeń), granice okna, pamięć, wydajność."""
import random

import pytest

from rozwiazanie import Ogranicznik
from testhelpers import w_czasie


class Wzorzec:
    """Naiwnie: pamięta wszystkie przyjęte czasy i za każdym razem liczy je od nowa."""

    def __init__(self, limit, okno):
        self.limit, self.okno, self.log = limit, okno, {}

    def ile(self, klucz, t):
        return sum(1 for s in self.log.get(klucz, []) if t - s < self.okno)

    def pozwol(self, klucz, t):
        if self.ile(klucz, t) < self.limit:
            self.log.setdefault(klucz, []).append(t)
            return True
        return False


def test_losowe_porownanie_z_wzorcem():
    rng = random.Random(3031)
    for _ in range(200):
        limit = rng.randint(1, 5)
        okno = rng.choice([1, 2.5, 10, 60])
        czas = [0.0]
        ogr = Ogranicznik(limit, okno, zegar=lambda: czas[0])
        wz = Wzorzec(limit, okno)
        for _ in range(60):
            czas[0] += rng.choice([0, 0, 0.5, 1, okno / 2, okno, 3 * okno])
            klucz = rng.choice("abc")
            if rng.random() < 0.3:
                assert ogr.pozostalo(klucz) == limit - wz.ile(klucz, czas[0])
            else:
                assert ogr.pozwol(klucz) == wz.pozwol(klucz, czas[0]), (limit, okno, czas[0])


def test_granica_okna_jest_otwarta():
    czas = [0.0]
    ogr = Ogranicznik(1, 5, zegar=lambda: czas[0])
    assert ogr.pozwol("x")
    czas[0] = 4.999
    assert not ogr.pozwol("x")
    czas[0] = 5.0
    assert ogr.pozwol("x"), "po dokładnie okno_s sekundach stare zapytanie już się nie liczy"


def test_odrzucone_nie_licza_sie():
    czas = [0.0]
    ogr = Ogranicznik(2, 10, zegar=lambda: czas[0])
    assert ogr.pozwol("k") and ogr.pozwol("k")
    for t in range(1, 10):
        czas[0] = float(t)
        assert not ogr.pozwol("k")
    czas[0] = 10.0
    assert ogr.pozwol("k") and ogr.pozwol("k"), "odrzucone próby w chwilach 1..9 nie mogą blokować"


def test_pozostalo_nie_zapisuje():
    czas = [0.0]
    ogr = Ogranicznik(1, 10, zegar=lambda: czas[0])
    for _ in range(5):
        assert ogr.pozostalo("k") == 1
    assert ogr.pozwol("k")
    assert ogr.pozostalo("k") == 0


def test_uzywa_wstrzyknietego_zegara():
    wywolania = []

    def zegar():
        wywolania.append(1)
        return 1000.0

    ogr = Ogranicznik(1, 1, zegar=zegar)
    ogr.pozwol("a")
    ogr.pozostalo("a")
    assert len(wywolania) >= 2


@pytest.mark.parametrize("limit,okno", [(-1, 5), (0, 5), (3, -2), (3, 0)])
def test_walidacja(limit, okno):
    with pytest.raises(ValueError):
        Ogranicznik(limit, okno, zegar=lambda: 0.0)


def test_wydajnosc_duzo_zapytan_w_oknie():
    # limit 5000 w ogromnym oknie: naiwne liczenie całej historii przy każdym wywołaniu to O(n^2)
    czas = [0.0]
    ogr = Ogranicznik(5_000, 10**9, zegar=lambda: czas[0])

    def seria():
        ok = 0
        for i in range(40_000):
            czas[0] = i * 0.001
            ok += ogr.pozwol("k")
        return ok

    assert w_czasie(seria, 1.0, "40 000 zapytań") == 5_000
