"""Testy publiczne (te same, które widzisz w treści)."""
from pomocnicze import z_licznikiem, zbuduj
from rozwiazanie import *  # noqa: F403

AUTORZY = [(1, "Lem"), (2, "Tokarczuk"), (3, "Nowy autor")]
KSIAZKI = [(1, 1, "Solaris", 1961), (2, 1, "Eden", 1959), (3, 2, "Bieguni", 2007)]


def test_wynik():
    wynik = autorzy_z_ksiazkami(zbuduj(AUTORZY, KSIAZKI))
    assert [dict(a, ksiazki=[tuple(k) for k in a["ksiazki"]]) for a in wynik] == [
        {"id": 1, "imie": "Lem", "ksiazki": [("Eden", 1959), ("Solaris", 1961)]},
        {"id": 3, "imie": "Nowy autor", "ksiazki": []},
        {"id": 2, "imie": "Tokarczuk", "ksiazki": [("Bieguni", 2007)]},
    ]


def test_najwyzej_dwa_zapytania():
    autorzy = [(i, f"A{i:03d}") for i in range(1, 51)]
    ksiazki = [(i, 1 + i % 50, f"T{i}", 2000 + i % 7) for i in range(1, 121)]
    _, zapytania = z_licznikiem(zbuduj(autorzy, ksiazki), autorzy_z_ksiazkami)
    assert len(zapytania) <= 2, f"{len(zapytania)} zapytań dla 50 autorów"
