# Kolejka zadań z priorytetami

Worker dostaje listę operacji w kolejności ich nadejścia. Operacja to krotka:
- `("dodaj", nazwa, priorytet)`: nowe zadanie trafia do kolejki. Mniejsza liczba to pilniejsze zadanie.
- `("pobierz",)`: worker zabiera z kolejki najpilniejsze zadanie. Przy równym priorytecie pierwsze idzie to,
  które zostało dodane wcześniej. Jeśli kolejka jest pusta, wynikiem tej operacji jest `None`.

Zwróć listę wyników wszystkich operacji `pobierz`, po kolei (nazwy zadań albo `None`).
- `[("dodaj", "backup", 5), ("dodaj", "alert", 1), ("pobierz",), ("dodaj", "raport", 5), ("pobierz",),
  ("pobierz",), ("pobierz",)]` → `["alert", "backup", "raport", None]`
- `[("dodaj", "zeta", 2), ("dodaj", "alfa", 2), ("pobierz",)]` → `["zeta"]`
- `[("pobierz",)]` → `[None]`

Docelowo O(log n) na jedną operację.
