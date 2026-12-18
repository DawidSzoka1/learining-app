"""Schemat, zapytania i sprawdzanie planów (dla testów)."""
import sqlite3

SCHEMAT = """
CREATE TABLE klienci   (id INTEGER PRIMARY KEY, email TEXT NOT NULL, kraj TEXT NOT NULL);
CREATE TABLE zamowienia(id INTEGER PRIMARY KEY, klient_id INTEGER NOT NULL, status TEXT NOT NULL,
                        data TEXT NOT NULL, kwota INTEGER NOT NULL);
"""

ZAPYTANIA = {
    "Z1": ("SELECT * FROM klienci WHERE email = ?", ("a@x.pl",)),
    "Z2": ("SELECT id, data FROM zamowienia WHERE klient_id = ? ORDER BY data DESC LIMIT 10", (1,)),
    "Z3": ("SELECT SUM(kwota) FROM zamowienia WHERE status = ? AND data >= ?", ("oplacone", "2026-01-01")),
    "Z4": ("SELECT COUNT(*) FROM zamowienia WHERE klient_id = ? AND status = ?", (1, "nowe")),
}


def nowa_baza():
    db = sqlite3.connect(":memory:")
    db.executescript(SCHEMAT)
    return db


def plan(db, nazwa):
    q, params = ZAPYTANIA[nazwa]
    return [wiersz[3] for wiersz in db.execute("EXPLAIN QUERY PLAN " + q, params)]


def indeksy(db):
    return [n for (n,) in db.execute(
        "SELECT name FROM sqlite_master WHERE type = 'index' AND name NOT LIKE 'sqlite_autoindex%'")]
