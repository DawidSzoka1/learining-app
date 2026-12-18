# Odległość edycyjna

Podpowiadacz komend („czy chodziło Ci o `git status`?”) musi wiedzieć, jak bardzo dwa napisy się różnią.
Zwróć odległość edycyjną (Levenshteina) napisów `a` i `b`: najmniejszą liczbę operacji, które zamieniają
`a` w `b`. Jedna operacja to wstawienie jednego znaku, usunięcie jednego znaku albo zamiana jednego
znaku na inny.
- `odleglosc("kot", "kto")` → `2` (dwie zamiany)
- `odleglosc("horse", "ros")` → `3`
- `odleglosc("", "abc")` → `3` (trzy wstawienia)
- `odleglosc("status", "status")` → `0`

Docelowo O(n · m) czasu i O(min(n, m)) dodatkowej pamięci, gdzie n i m to długości napisów.
Testy mierzą pamięć: pełna tabela n × m się nie zmieści.
