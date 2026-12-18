"""Testy publiczne (te same, które widzisz w treści)."""
from pomocnicze import zbuduj
from rozwiazanie import *  # noqa: F403

DANE = {
    "klienci": [(1, "Ala", "Gdansk"), (2, "Ola", "Krakow"), (3, "Ewa", None), (4, "Iza", "Gdansk")],
    "produkty": [(1, "Wiedzmin", "ksiazki", 4000), (2, "Szachy", "gry", 10000), (3, "Pilot", "rtv", 2500)],
    "zamowienia": [(1, 1, "2026-01-10"), (2, 1, "2026-02-01"), (3, 2, "2026-02-15"), (4, 3, "2026-03-01"),
                   (5, 2, "2026-02-20")],
    "pozycje": [(1, 1, 2), (1, 3, 1), (2, 2, 1), (3, 1, 1), (4, 2, 3)],
}


def test_przychod():
    assert przychod_wg_kategorii(zbuduj(DANE)) == [("gry", 40000), ("ksiazki", 12000), ("rtv", 2500)]


def test_bez_zamowien():
    assert klienci_bez_zamowien(zbuduj(DANE)) == [4]


def test_srednia():
    db = zbuduj(DANE)
    # zamówienia 2, 3 i 5 (bez pozycji, wartość 0): (10000 + 4000 + 0) / 3
    assert srednia_wartosc_zamowienia(db, "2026-02-01", "2026-02-28") == 4666.67
    assert srednia_wartosc_zamowienia(db, "2027-01-01", "2027-12-31") is None


def test_najlepszy_w_miescie():
    assert najlepszy_w_miescie(zbuduj(DANE)) == {"Gdansk": (1, 20500), "Krakow": (2, 4000)}
