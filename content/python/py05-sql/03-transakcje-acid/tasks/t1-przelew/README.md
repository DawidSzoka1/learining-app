# Bezpieczny przelew

Napisz funkcję przelewu dla prostego banku w SQLite. Ma być **atomowa** (wszystko albo nic), **nie może gubić
zmian** przy wielu równoległych przelewach i musi zostawiać ślad w historii.

```sql
CREATE TABLE konta   (id INTEGER PRIMARY KEY, saldo INTEGER NOT NULL);   -- saldo w groszach
CREATE TABLE historia(id INTEGER PRIMARY KEY AUTOINCREMENT,
                      z_konta INTEGER NOT NULL, na_konto INTEGER NOT NULL, kwota INTEGER NOT NULL);
```

Sygnatura: `przelej(db, z_konta, na_konto, kwota)`

- `db` to połączenie `sqlite3.connect(...)` z domyślnymi ustawieniami. Nie zamykaj go.
- `kwota` to dodatnia liczba całkowita. Dla `kwota <= 0` albo `z_konta == na_konto` rzuć `ValueError`
  i nic nie zmieniaj.
- Jeśli któregoś konta nie ma, rzuć `LookupError` i nic nie zmieniaj (to sprawdzenie ma pierwszeństwo przed
  sprawdzeniem środków).
- Jeśli na koncie źródłowym jest mniej niż `kwota`, rzuć `BrakSrodkow` (klasa jest w starterze) i nic nie zmieniaj.
- W przeciwnym razie odejmij kwotę z `z_konta`, dodaj do `na_konto`, dopisz wiersz do `historia` i **zatwierdź**
  zmiany, zanim funkcja wróci.
- Jeśli cokolwiek pójdzie źle w trakcie (np. baza odrzuci wpis do historii), żadna z trzech zmian nie może zostać
  w bazie, a wyjątek ma polecieć dalej.
- Funkcja jest wywoływana równolegle z wielu wątków, każdy z **własnym połączeniem** do tego samego pliku bazy.
  Po wszystkich przelewach suma sald musi się zgadzać, żadne saldo nie może być ujemne, a saldo każdego konta
  musi być równe saldu początkowemu plus wpływy minus wypływy zapisane w `historia`.

Wskazówka do ostatniego punktu: wzorzec „odczytaj saldo, policz w Pythonie, zapisz” gubi zmiany (lekcja:
utracona aktualizacja). Pozwól bazie liczyć i sprawdzaj `cursor.rowcount`.
