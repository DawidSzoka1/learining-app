# Transakcja na słowniku

Konfiguracja serwisu siedzi w słowniku. Chcesz wprowadzać w niej kilka zmian naraz na zasadzie „wszystko albo
nic”: jeśli w trakcie coś pójdzie źle, słownik ma wrócić do stanu sprzed zmian. To samo robi transakcja
w bazie danych (COMMIT albo ROLLBACK).

Napisz context manager `transakcja(slownik)`.

```python
konfig = {"porty": [80], "tryb": "prod"}

with transakcja(konfig) as k:      # k to ten sam obiekt co konfig
    k["tryb"] = "test"
    k["porty"].append(8080)
# bez wyjątku: zmiany zostają
# konfig == {"porty": [80, 8080], "tryb": "test"}

try:
    with transakcja(konfig):
        konfig["tryb"] = "debug"
        konfig["porty"].append(9999)
        del konfig["porty"]
        raise RuntimeError("walidacja nie przeszła")
except RuntimeError:
    pass
# po wyjątku: stan jak przed blokiem
# konfig == {"porty": [80, 8080], "tryb": "test"}
```

Zasady:
- `with transakcja(d) as x`: `x` jest tym samym obiektem co `d`.
- Jeśli blok zakończy się bez wyjątku, zmiany zostają.
- Jeśli blok zakończy się wyjątkiem (dowolnym dziedziczącym po `Exception`), zawartość słownika wraca do stanu
  z chwili wejścia do bloku, a wyjątek **leci dalej** (nie jest tłumiony).
- Przywracasz zawartość **tego samego obiektu** słownika (inne części programu trzymają do niego referencję),
  a nie podmieniasz go na nowy.
- Wycofane muszą być też zmiany w wartościach zagnieżdżonych (listy i słowniki w środku).
- Transakcje można zagnieżdżać: wyjątek złapany wewnątrz bloku zewnętrznego wycofuje tylko zmiany z bloku
  wewnętrznego.

Możesz napisać klasę z `__enter__`/`__exit__` albo funkcję z `@contextmanager`.
