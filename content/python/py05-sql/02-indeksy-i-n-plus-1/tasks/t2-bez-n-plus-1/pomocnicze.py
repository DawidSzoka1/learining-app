"""Budowa bazy autorów i liczenie zapytań (dla testów)."""
import sqlite3

SCHEMAT = """
CREATE TABLE autorzy (id INTEGER PRIMARY KEY, imie TEXT NOT NULL);
CREATE TABLE ksiazki (id INTEGER PRIMARY KEY, autor_id INTEGER NOT NULL REFERENCES autorzy(id),
                      tytul TEXT NOT NULL, rok INTEGER NOT NULL);
CREATE INDEX ix_ksiazki_autor ON ksiazki (autor_id);
"""


def zbuduj(autorzy, ksiazki):
    db = sqlite3.connect(":memory:")
    db.executescript(SCHEMAT)
    db.executemany("INSERT INTO autorzy VALUES (?, ?)", autorzy)
    db.executemany("INSERT INTO ksiazki VALUES (?, ?, ?, ?)", ksiazki)
    db.commit()
    return db


def z_licznikiem(db, fn):
    zapytania = []
    db.set_trace_callback(zapytania.append)
    try:
        wynik = fn(db)
    finally:
        db.set_trace_callback(None)
    return wynik, [q for q in zapytania if q.lstrip().upper().startswith(("SELECT", "WITH"))]


def oczekiwany(autorzy, ksiazki):
    po_autorze = {}
    for kid, aid, tytul, rok in sorted(ksiazki, key=lambda k: (k[3], k[0])):
        po_autorze.setdefault(aid, []).append((tytul, rok))
    return [{"id": aid, "imie": imie, "ksiazki": po_autorze.get(aid, [])}
            for aid, imie in sorted(autorzy, key=lambda a: (a[1], a[0]))]
