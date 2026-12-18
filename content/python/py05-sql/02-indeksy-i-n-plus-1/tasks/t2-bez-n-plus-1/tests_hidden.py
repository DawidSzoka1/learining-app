"""Testy ukryte: losowe bazy porównane z wersją w Pythonie, liczba zapytań niezależna od N, remisy, wydajność."""
import random

import pytest

from pomocnicze import oczekiwany, z_licznikiem, zbuduj
from rozwiazanie import autorzy_z_ksiazkami
from testhelpers import w_czasie


def normalizuj(wynik):
    return [{"id": a["id"], "imie": a["imie"], "ksiazki": [tuple(k) for k in a["ksiazki"]]} for a in wynik]


def losowe(rng, n_autorow):
    ids = rng.sample(range(1, 10 * n_autorow + 10), n_autorow)
    imiona = ["Lem", "Szymborska", "Tokarczuk", "Mrozek", "Prus"]
    autorzy = [(i, rng.choice(imiona)) for i in ids]  # celowo powtarzające się imiona
    ksiazki = []
    for kid in range(1, rng.randint(0, 3 * n_autorow) + 1):
        ksiazki.append((kid, rng.choice(ids), f"T{rng.randint(1, 50)}", rng.randint(1990, 1995)))
    return autorzy, ksiazki


@pytest.mark.parametrize("seed", range(30))
def test_losowe_bazy(seed):
    rng = random.Random(5053 + seed)
    autorzy, ksiazki = losowe(rng, rng.randint(0, 25))
    wynik, zapytania = z_licznikiem(zbuduj(autorzy, ksiazki), autorzy_z_ksiazkami)
    assert normalizuj(wynik) == oczekiwany(autorzy, ksiazki)
    assert len(zapytania) <= 2


@pytest.mark.parametrize("n", [1, 10, 300])
def test_liczba_zapytan_nie_rosnie(n):
    autorzy, ksiazki = losowe(random.Random(n), n)
    _, zapytania = z_licznikiem(zbuduj(autorzy, ksiazki), autorzy_z_ksiazkami)
    assert 1 <= len(zapytania) <= 2, f"{len(zapytania)} zapytań dla {n} autorów"


def test_pusta_baza():
    assert list(autorzy_z_ksiazkami(zbuduj([], []))) == []


def test_sami_autorzy_bez_ksiazek():
    wynik = autorzy_z_ksiazkami(zbuduj([(5, "B"), (2, "A"), (9, "A")], []))
    assert normalizuj(wynik) == [{"id": 2, "imie": "A", "ksiazki": []}, {"id": 9, "imie": "A", "ksiazki": []},
                                 {"id": 5, "imie": "B", "ksiazki": []}]


def test_wydajnosc_duza_baza():
    rng = random.Random(77)
    autorzy = [(i, f"A{rng.randint(0, 10**6)}") for i in range(1, 20_001)]
    ksiazki = [(k, rng.randint(1, 20_000), f"T{k}", rng.randint(1900, 2026)) for k in range(1, 60_001)]
    db = zbuduj(autorzy, ksiazki)
    wynik = w_czasie(lambda: autorzy_z_ksiazkami(db), 3.0, "20 000 autorów i 60 000 książek")
    assert normalizuj(wynik) == oczekiwany(autorzy, ksiazki)
