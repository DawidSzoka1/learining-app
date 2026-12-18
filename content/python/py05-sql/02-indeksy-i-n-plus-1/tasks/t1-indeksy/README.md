# Zaprojektuj indeksy pod zapytania

Serwis sklepu ma dwie tabele (SQLite):

```sql
CREATE TABLE klienci   (id INTEGER PRIMARY KEY, email TEXT NOT NULL, kraj TEXT NOT NULL);
CREATE TABLE zamowienia(id INTEGER PRIMARY KEY, klient_id INTEGER NOT NULL, status TEXT NOT NULL,
                        data TEXT NOT NULL, kwota INTEGER NOT NULL);
```

Z logów wiadomo, że prawie cały ruch to cztery zapytania:

```sql
-- Z1: logowanie
SELECT * FROM klienci WHERE email = ?;
-- Z2: ostatnie zamówienia klienta
SELECT id, data FROM zamowienia WHERE klient_id = ? ORDER BY data DESC LIMIT 10;
-- Z3: raport przychodu
SELECT SUM(kwota) FROM zamowienia WHERE status = ? AND data >= ?;
-- Z4: licznik w panelu klienta
SELECT COUNT(*) FROM zamowienia WHERE klient_id = ? AND status = ?;
```

Napisz funkcję `utworz_indeksy(db)`, która na otwartym połączeniu z tymi tabelami tworzy indeksy (`CREATE INDEX`
albo `CREATE UNIQUE INDEX`) tak, żeby:

1. Plan (`EXPLAIN QUERY PLAN`) żadnego z zapytań Z1-Z4 nie zawierał `SCAN` ani `USE TEMP B-TREE` (czyli każde
   zapytanie wyszukuje w indeksie i nie sortuje osobno).
2. Z3 było obsłużone przez **indeks pokrywający**: w planie ma być `COVERING INDEX`.
3. Adres e-mail był **unikalny**: wstawienie drugiego klienta z tym samym `email` ma rzucić
   `sqlite3.IntegrityError`.
4. Indeksów było **najwyżej trzy** (każdy indeks spowalnia zapisy, a ta tabela przyjmuje dużo zamówień).

Funkcja może zostać wywołana na pustej bazie albo na bazie z danymi. Nie zmieniaj tabel ani danych.
