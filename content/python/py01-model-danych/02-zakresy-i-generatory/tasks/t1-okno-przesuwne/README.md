# Okno przesuwne jako generator

Monitoring dostaje niekończący się strumień pomiarów. Chcesz oglądać go „oknami” po `n` kolejnych elementów.
Napisz generator `okna(iterowalny, n)`, który oddaje kolejne okna jako krotki.

```python
list(okna([1, 2, 3, 4], 2))      # [(1, 2), (2, 3), (3, 4)]
list(okna("abcd", 3))            # [('a', 'b', 'c'), ('b', 'c', 'd')]
list(okna([1, 2], 3))            # []  (za mało elementów na jedno okno)

import itertools
g = okna(itertools.count(1), 3)  # strumień bez końca
next(g)                          # (1, 2, 3)
next(g)                          # (2, 3, 4)
```

Zasady:
- Wejściem jest dowolny obiekt iterowalny: lista, napis, generator, iterator bez końca. Nie zakładaj, że ma
  `len()` albo indeksy, i nie próbuj zamieniać go na listę.
- Funkcja ma być **leniwa**: żeby oddać `k`-te okno, wolno pobrać ze źródła najwyżej `n + k - 1` elementów.
- Pamięć: O(n), niezależnie od długości strumienia.
- Każde okno to nowa krotka o długości dokładnie `n`.
- Dla `n < 1` rzuć `ValueError` (najpóźniej przy próbie pobrania pierwszego okna).
