"""Testy publiczne (te same, które widzisz w treści)."""
import pytest

from pomocnicze import historia, nowy_bank, stan
from rozwiazanie import *  # noqa: F403


def test_udany_przelew(tmp_path):
    db = nowy_bank(tmp_path / "bank.db", {1: 1000, 2: 0})
    przelej(db, 1, 2, 300)
    assert stan(db) == {1: 700, 2: 300}
    assert historia(db) == [(1, 2, 300)]
    assert not db.in_transaction, "zmiany mają być zatwierdzone"


def test_brak_srodkow(tmp_path):
    db = nowy_bank(tmp_path / "bank.db", {1: 100, 2: 0})
    with pytest.raises(BrakSrodkow):
        przelej(db, 1, 2, 101)
    assert stan(db) == {1: 100, 2: 0}
    assert historia(db) == []


def test_zle_argumenty(tmp_path):
    db = nowy_bank(tmp_path / "bank.db", {1: 100, 2: 0})
    with pytest.raises(ValueError):
        przelej(db, 1, 2, 0)
    with pytest.raises(ValueError):
        przelej(db, 1, 1, 10)
    with pytest.raises(LookupError):
        przelej(db, 1, 99, 10)
    assert stan(db) == {1: 100, 2: 0}
