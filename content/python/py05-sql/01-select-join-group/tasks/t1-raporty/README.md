# Raporty sprzedaży w SQL

Sklep internetowy trzyma dane w czterech tabelach (SQLite):

```sql
CREATE TABLE klienci   (id INTEGER PRIMARY KEY, imie TEXT NOT NULL, miasto TEXT);   -- miasto może być NULL
CREATE TABLE produkty  (id INTEGER PRIMARY KEY, nazwa TEXT NOT NULL,
                        kategoria TEXT NOT NULL, cena INTEGER NOT NULL);            -- cena w groszach
CREATE TABLE zamowienia(id INTEGER PRIMARY KEY, klient_id INTEGER NOT NULL REFERENCES klienci(id),
                        data TEXT NOT NULL);                                        -- 'RRRR-MM-DD'
CREATE TABLE pozycje   (zamowienie_id INTEGER NOT NULL REFERENCES zamowienia(id),
                        produkt_id INTEGER NOT NULL REFERENCES produkty(id),
                        ilosc INTEGER NOT NULL);
```

Wartość pozycji to `ilosc * cena`. Wartość zamówienia to suma wartości jego pozycji; zamówienie **bez pozycji**
ma wartość 0. Wydatki klienta to suma wartości jego zamówień.

Napisz cztery funkcje. Każda dostaje otwarte połączenie `db` (`sqlite3.Connection`) i **wykonuje dokładnie
jedno zapytanie SQL** (jedno wywołanie `execute`). Złączenia, grupowanie, sortowanie i filtrowanie mają się odbyć
w SQL. Wartości od wywołującego przekazuj jako parametry `?`.

1. `przychod_wg_kategorii(db)`: lista krotek `(kategoria, przychod)` dla kategorii, w których coś sprzedano,
   posortowana malejąco po przychodzie, a przy remisie rosnąco po nazwie kategorii.
2. `klienci_bez_zamowien(db)`: lista `id` klientów, którzy nie mają żadnego zamówienia, rosnąco.
3. `srednia_wartosc_zamowienia(db, od, do)`: średnia wartość zamówień z datą w przedziale `[od, do]` (obie
   granice włącznie, daty jako napisy `'RRRR-MM-DD'`), zaokrąglona do 2 miejsc (`round(x, 2)` w SQL albo
   w Pythonie). Zamówienia bez pozycji wliczają się z wartością 0. Gdy w przedziale nie ma zamówień, zwróć `None`.
4. `najlepszy_w_miescie(db)`: słownik `miasto -> (klient_id, wydatki)` z klientem o największych wydatkach w
   każdym mieście. Przy remisie wygrywa mniejsze `id`. Pomiń klientów bez miasta (NULL) i klientów z wydatkami 0
   (miasto, w którym nikt nic nie wydał, nie pojawia się w słowniku).

Testy budują losowe bazy i porównują wyniki z obliczeniami w czystym Pythonie, a przez
`db.set_trace_callback` sprawdzają, że każda funkcja wykonała jedno zapytanie.
