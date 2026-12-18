"""Tworzenie bazy banku i sprawdzanie spójności (dla testów)."""
import sqlite3

SCHEMAT = """
CREATE TABLE konta   (id INTEGER PRIMARY KEY, saldo INTEGER NOT NULL);
CREATE TABLE historia(id INTEGER PRIMARY KEY AUTOINCREMENT,
                      z_konta INTEGER NOT NULL, na_konto INTEGER NOT NULL, kwota INTEGER NOT NULL);
"""


def nowy_bank(sciezka, salda):
    db = sqlite3.connect(sciezka)
    db.executescript(SCHEMAT)
    db.executemany("INSERT INTO konta VALUES (?, ?)", list(salda.items()))
    db.commit()
    return db


def stan(db):
    return dict(db.execute("SELECT id, saldo FROM konta ORDER BY id").fetchall())


def historia(db):
    return db.execute("SELECT z_konta, na_konto, kwota FROM historia ORDER BY id").fetchall()


def odtworz(salda, wpisy):
    wynik = dict(salda)
    for z, na, k in wpisy:
        wynik[z] -= k
        wynik[na] += k
    return wynik
