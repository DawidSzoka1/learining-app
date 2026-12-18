# LRU cache jako klasa

Serwis trzyma w pamięci wyniki drogich zapytań, ale pamięć jest ograniczona. Gdy cache jest pełny, wyrzuca
wpis **najdawniej używany** (LRU, least recently used). Napisz klasę `LRUCache`.

```python
c = LRUCache(2)          # pojemność: 2 wpisy
c.put("a", 1)
c.put("b", 2)
c.get("a")               # 1   ("a" staje się ostatnio używane)
c.put("c", 3)            # cache pełny: wypada "b", bo było najdawniej używane
c.get("b")               # None
c.get("b", -1)           # -1  (własna wartość domyślna)
"a" in c                 # True
len(c)                   # 2
```

Interfejs:
- `LRUCache(pojemnosc)`: `pojemnosc` to maksymalna liczba wpisów. Dla `pojemnosc < 1` rzuć `ValueError`.
- `get(klucz, domyslna=None)`: zwraca wartość i oznacza klucz jako ostatnio używany. Gdy klucza nie ma, zwraca
  `domyslna`.
- `put(klucz, wartosc)`: wstawia albo nadpisuje wartość i oznacza klucz jako ostatnio używany. Jeśli po
  wstawieniu NOWEGO klucza wpisów byłoby więcej niż `pojemnosc`, najpierw usuwa najdawniej używany.
  Nadpisanie istniejącego klucza niczego nie usuwa.
- `len(cache)`: liczba wpisów.
- `klucz in cache`: czy klucz jest w cache. To sprawdzenie **nie** zmienia kolejności użycia.

„Użycie” klucza to udane `get` albo `put`. Wartością może być cokolwiek, także `None`.

Wymagana złożoność: `get`, `put`, `in` i `len` w czasie O(1) (średnio). Pamięć: O(pojemność).
