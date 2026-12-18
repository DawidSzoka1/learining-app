# Stoper: context manager z pomiarem czasu

Chcesz mierzyć, ile trwają fragmenty kodu (zapytanie do bazy, wywołanie API), bez rozsypywania po kodzie
wywołań `time.perf_counter()`. Napisz klasę `Stoper`, której używa się z `with`.

```python
with Stoper() as s:
    wykonaj_zapytanie()
print(s.czas)            # np. 0.0421 (sekundy, float)

pomiary = {}
with Stoper("import", pomiary):
    importuj_dane()
with Stoper("import", pomiary):
    importuj_dane()
pomiary                  # {"import": [1.92, 2.05]}
```

Interfejs:
- `Stoper(nazwa=None, pomiary=None, zegar=time.perf_counter)`:
  - `zegar` to funkcja bez argumentów zwracająca bieżący czas w sekundach. Testy podstawiają tu własny,
    sztuczny zegar, dlatego czas odczytuj **wyłącznie** przez `zegar()`.
  - `pomiary` to opcjonalny słownik `nazwa -> lista czasów`. Jeśli został podany, po wyjściu z bloku dopisz
    zmierzony czas do listy pod kluczem `nazwa` (utwórz listę, gdy klucza jeszcze nie ma).
- `with Stoper(...) as s`: `s` to ten sam obiekt stopera.
- `s.czas`: przed pierwszym pomiarem i w trakcie bloku `None`, po wyjściu z bloku różnica wskazań zegara
  między wyjściem a wejściem.
- Czas ma być zmierzony i zapisany **także wtedy, gdy blok kończy się wyjątkiem**. Stoper nie tłumi wyjątków:
  wyjątek leci dalej.
- Ten sam obiekt można użyć w `with` ponownie: `czas` pokazuje wtedy ostatni pomiar (a w trakcie nowego
  bloku znowu `None`).
- Zegar wolno odczytać dokładnie raz na wejściu i raz na wyjściu.
