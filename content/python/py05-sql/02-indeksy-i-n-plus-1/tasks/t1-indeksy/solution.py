"""Idea: trzy indeksy. (1) UNIQUE na email: wyszukiwanie Z1 i reguła unikalności naraz. (2) (klient_id, data):
lewy prefiks obsługuje równość w Z2 i Z4 (Z4 dofiltruje status), a druga kolumna daje kolejność dla ORDER BY data
bez sortowania. (3) (status, data, kwota): najpierw kolumna z równością, potem zakres, na końcu kwota, żeby Z3
nie musiało czytać tabeli (indeks pokrywający).
Czas: każde zapytanie O(log n + wynik), pamięć: trzy dodatkowe B-drzewa."""
import sqlite3


def utworz_indeksy(db):
    db.executescript(
        """
        CREATE UNIQUE INDEX ux_klienci_email ON klienci (email);
        CREATE INDEX ix_zamowienia_klient_data ON zamowienia (klient_id, data);
        CREATE INDEX ix_zamowienia_status_data_kwota ON zamowienia (status, data, kwota);
        """
    )
