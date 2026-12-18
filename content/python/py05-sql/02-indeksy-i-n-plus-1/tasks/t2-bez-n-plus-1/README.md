# Usuń problem N+1

Kolega napisał funkcję do endpointu `/autorzy`, która zwraca autorów razem z ich książkami. Wynik jest
poprawny, ale funkcja wykonuje 1 + N zapytań (N = liczba autorów) i na produkcji, przy kilku tysiącach autorów,
endpoint odpowiada sekundami. Jego wersja jest w `starter.py`. Przepisz ją tak, żeby wynik był identyczny,
a liczba zapytań **nie zależała od liczby autorów: najwyżej 2**.

Schemat:

```sql
CREATE TABLE autorzy (id INTEGER PRIMARY KEY, imie TEXT NOT NULL);
CREATE TABLE ksiazki (id INTEGER PRIMARY KEY, autor_id INTEGER NOT NULL REFERENCES autorzy(id),
                      tytul TEXT NOT NULL, rok INTEGER NOT NULL);
```

`autorzy_z_ksiazkami(db)` zwraca listę słowników, po jednym na autora:

```python
[
    {"id": 1, "imie": "Lem", "ksiazki": [("Eden", 1959), ("Solaris", 1961)]},
    {"id": 3, "imie": "Nowy autor", "ksiazki": []},
    ...
]
```

- Autorzy posortowani po `imie`, a przy równych imionach po `id`.
- Autor bez książek też jest na liście, z pustą listą.
- Książki autora jako krotki `(tytul, rok)`, posortowane po `rok`, a przy równym roku po `id` książki.

Dwie typowe drogi: jedno zapytanie z `LEFT JOIN` i grupowanie wierszy w Pythonie (tak działa `select_related`)
albo dwa zapytania, autorzy i książki wszystkich autorów naraz, połączone w Pythonie słownikiem
(tak działa `prefetch_related`). Testy liczą zapytania przez `db.set_trace_callback`.
