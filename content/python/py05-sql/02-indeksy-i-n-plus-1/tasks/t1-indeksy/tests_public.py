"""Testy publiczne (te same, które widzisz w treści)."""
import sqlite3

import pytest

from pomocnicze import ZAPYTANIA, indeksy, nowa_baza, plan
from rozwiazanie import *  # noqa: F403


@pytest.mark.parametrize("nazwa", sorted(ZAPYTANIA))
def test_bez_scan_i_sortowania(nazwa):
    db = nowa_baza()
    utworz_indeksy(db)
    p = plan(db, nazwa)
    assert not any("SCAN" in w or "TEMP B-TREE" in w for w in p), f"{nazwa}: {p}"


def test_z3_pokrywajacy():
    db = nowa_baza()
    utworz_indeksy(db)
    assert any("COVERING INDEX" in w for w in plan(db, "Z3")), plan(db, "Z3")


def test_email_unikalny_i_limit_indeksow():
    db = nowa_baza()
    utworz_indeksy(db)
    db.execute("INSERT INTO klienci (email, kraj) VALUES ('a@x.pl', 'PL')")
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("INSERT INTO klienci (email, kraj) VALUES ('a@x.pl', 'DE')")
    assert len(indeksy(db)) <= 3
