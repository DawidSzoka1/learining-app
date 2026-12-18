"""Testy ukryte: losowe bazy porównane z obliczeniami w Pythonie i limit jednego zapytania na funkcję."""
import random

import pytest

import pomocnicze as P
from rozwiazanie import klienci_bez_zamowien, najlepszy_w_miescie, przychod_wg_kategorii, srednia_wartosc_zamowienia


def wykonaj_liczac(db, fn, *args):
    zapytania = []
    db.set_trace_callback(zapytania.append)
    try:
        wynik = fn(db, *args)
    finally:
        db.set_trace_callback(None)
    selecty = [q for q in zapytania if q.lstrip().upper().startswith(("SELECT", "WITH"))]
    assert len(selecty) == 1, f"{fn.__name__} wykonała {len(selecty)} zapytań, a ma jedno"
    return wynik


@pytest.mark.parametrize("seed", range(40))
def test_losowe_bazy(seed):
    rng = random.Random(5051 + seed)
    d = P.losowe_dane(rng)
    db = P.zbuduj(d)
    assert [tuple(r) for r in wykonaj_liczac(db, przychod_wg_kategorii)] == P.oczekiwany_przychod(d)
    assert list(wykonaj_liczac(db, klienci_bez_zamowien)) == P.oczekiwani_bez_zamowien(d)
    for _ in range(3):
        a, b = sorted(f"2026-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}" for _ in range(2))
        wynik = wykonaj_liczac(db, srednia_wartosc_zamowienia, a, b)
        oczek = P.oczekiwana_srednia(d, a, b)
        if oczek is None:
            assert wynik is None
        else:
            assert wynik == pytest.approx(oczek, abs=0.006), (a, b)
    najlepszy = wykonaj_liczac(db, najlepszy_w_miescie)
    assert {m: tuple(v) for m, v in najlepszy.items()} == P.oczekiwany_najlepszy(d)


def test_pusta_baza():
    db = P.zbuduj({"klienci": [], "produkty": [], "zamowienia": [], "pozycje": []})
    assert list(przychod_wg_kategorii(db)) == []
    assert list(klienci_bez_zamowien(db)) == []
    assert srednia_wartosc_zamowienia(db, "2000-01-01", "2100-01-01") is None
    assert najlepszy_w_miescie(db) == {}


def test_remis_w_miescie_wygrywa_mniejsze_id():
    d = {
        "klienci": [(7, "A", "Gdansk"), (3, "B", "Gdansk"), (5, "C", "Gdansk")],
        "produkty": [(1, "x", "gry", 100)],
        "zamowienia": [(1, 7, "2026-01-01"), (2, 3, "2026-01-01"), (3, 5, "2026-01-01")],
        "pozycje": [(1, 1, 2), (2, 1, 2), (3, 1, 1)],
    }
    assert najlepszy_w_miescie(P.zbuduj(d)) == {"Gdansk": (3, 200)}


def test_remis_kategorii_alfabetycznie():
    d = {
        "klienci": [(1, "A", None)],
        "produkty": [(1, "x", "rtv", 500), (2, "y", "agd", 500), (3, "z", "gry", 100)],
        "zamowienia": [(1, 1, "2026-05-05")],
        "pozycje": [(1, 1, 1), (1, 2, 1), (1, 3, 1)],
    }
    assert [tuple(r) for r in przychod_wg_kategorii(P.zbuduj(d))] == [("agd", 500), ("rtv", 500), ("gry", 100)]


def test_granice_dat_wlacznie():
    d = {
        "klienci": [(1, "A", "Krakow")],
        "produkty": [(1, "x", "gry", 300)],
        "zamowienia": [(1, 1, "2026-03-01"), (2, 1, "2026-03-31"), (3, 1, "2026-04-01")],
        "pozycje": [(1, 1, 1), (2, 1, 2), (3, 1, 10)],
    }
    assert srednia_wartosc_zamowienia(P.zbuduj(d), "2026-03-01", "2026-03-31") == 450


def test_parametry_a_nie_sklejanie():
    db = P.zbuduj(P.losowe_dane(random.Random(5)))
    assert srednia_wartosc_zamowienia(db, "2026-01-01' OR '1'='1", "2026-01-01") is None
