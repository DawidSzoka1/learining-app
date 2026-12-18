"""Usuń problem N+1. Treść: README.md. Testy: learn task test <id>.

Poniższa wersja działa poprawnie, ale wykonuje 1 + N zapytań. Przepisz ją.
"""
import sqlite3


def autorzy_z_ksiazkami(db):
    wynik = []
    for aid, imie in db.execute("SELECT id, imie FROM autorzy ORDER BY imie, id").fetchall():
        ksiazki = db.execute(
            "SELECT tytul, rok FROM ksiazki WHERE autor_id = ? ORDER BY rok, id", (aid,)
        ).fetchall()
        wynik.append({"id": aid, "imie": imie, "ksiazki": ksiazki})
    return wynik
