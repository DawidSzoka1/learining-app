"""Testy ukryte: plany na bazie z danymi i po ANALYZE, wyniki zapytań bez zmian, limit indeksów, dane nietknięte."""
import random
import sqlite3

import pytest

from pomocnicze import ZAPYTANIA, indeksy, nowa_baza, plan
from rozwiazanie import utworz_indeksy


def wypelnij(db, rng, n_klientow=300, n_zamowien=5000):
    db.executemany("INSERT INTO klienci (id, email, kraj) VALUES (?, ?, ?)",
                   [(i, f"k{i}@x.pl", rng.choice(["PL", "DE", "CZ"])) for i in range(1, n_klientow + 1)])
    db.executemany(
        "INSERT INTO zamowienia (klient_id, status, data, kwota) VALUES (?, ?, ?, ?)",
        [(rng.randint(1, n_klientow), rng.choice(["nowe", "oplacone", "wyslane", "anulowane"]),
          f"202{rng.randint(4, 6)}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}", rng.randint(1, 10_000))
         for _ in range(n_zamowien)])
    db.commit()


def wyniki(db, rng):
    out = []
    for _ in range(30):
        out.append(db.execute(ZAPYTANIA["Z1"][0], (f"k{rng.randint(1, 320)}@x.pl",)).fetchall())
        kid = rng.randint(1, 300)
        # przy remisach dat LIMIT może wybrać inne id, więc z Z2 porównujemy tylko daty (w kolejności)
        out.append([d for _, d in db.execute(ZAPYTANIA["Z2"][0], (kid,))])
        st = rng.choice(["nowe", "oplacone", "wyslane"])
        out.append(db.execute(ZAPYTANIA["Z3"][0], (st, f"2025-{rng.randint(1, 12):02d}-01")).fetchall())
        out.append(db.execute(ZAPYTANIA["Z4"][0], (kid, st)).fetchall())
    return out


@pytest.mark.parametrize("analyze", [False, True])
def test_plany_na_danych(analyze):
    db = nowa_baza()
    wypelnij(db, random.Random(5052))
    utworz_indeksy(db)
    if analyze:
        db.execute("ANALYZE")
    for nazwa in ZAPYTANIA:
        p = plan(db, nazwa)
        assert not any("SCAN" in w or "TEMP B-TREE" in w for w in p), f"{nazwa}: {p}"
    assert any("COVERING INDEX" in w for w in plan(db, "Z3"))


def test_wyniki_takie_same_jak_bez_indeksow():
    a, b = nowa_baza(), nowa_baza()
    wypelnij(a, random.Random(7))
    wypelnij(b, random.Random(7))
    utworz_indeksy(b)
    przed = wyniki(a, random.Random(8))
    po = wyniki(b, random.Random(8))
    assert przed == po


def test_dane_i_tabele_nietkniete():
    db = nowa_baza()
    wypelnij(db, random.Random(9), 50, 400)
    przed = (db.execute("SELECT COUNT(*), SUM(kwota) FROM zamowienia").fetchone(),
             db.execute("SELECT sql FROM sqlite_master WHERE type = 'table' ORDER BY name").fetchall())
    utworz_indeksy(db)
    po = (db.execute("SELECT COUNT(*), SUM(kwota) FROM zamowienia").fetchone(),
          db.execute("SELECT sql FROM sqlite_master WHERE type = 'table' ORDER BY name").fetchall())
    assert przed == po


def test_najwyzej_trzy_indeksy_i_unikalnosc():
    db = nowa_baza()
    utworz_indeksy(db)
    assert 1 <= len(indeksy(db)) <= 3, indeksy(db)
    db.execute("INSERT INTO klienci (email, kraj) VALUES ('x@y.pl', 'PL')")
    db.execute("INSERT INTO klienci (email, kraj) VALUES ('X@y.pl', 'PL')")  # inna wielkość liter to inny adres
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("INSERT INTO klienci (email, kraj) VALUES ('x@y.pl', 'CZ')")


def test_duplikat_w_istniejacych_danych_zatrzymuje_unikalny_indeks():
    db = nowa_baza()
    db.executemany("INSERT INTO klienci (email, kraj) VALUES (?, ?)", [("a@x.pl", "PL"), ("a@x.pl", "DE")])
    with pytest.raises(sqlite3.IntegrityError):
        utworz_indeksy(db)
