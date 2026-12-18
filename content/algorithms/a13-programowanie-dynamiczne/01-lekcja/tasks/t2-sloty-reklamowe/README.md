# Sloty reklamowe

Strona ma rząd slotów reklamowych. `zyski[i]` to zysk z wykupienia slotu `i` (liczba całkowita `>= 0`).
Regulamin zabrania wykupienia dwóch slotów, które ze sobą sąsiadują. Zwróć największy łączny zysk.
Pusta lista → `0`. Nie zmieniaj listy wejściowej.
- `[5, 1, 1, 5]` → `10` (sloty 0 i 3)
- `[2, 7, 9, 3, 1]` → `12` (sloty 0, 2 i 4)
- `[4, 10, 4]` → `10` (sam środkowy slot)

Uwaga: branie co drugiego slotu nie zawsze jest najlepsze (pierwszy przykład).

Docelowo O(n) czasu i O(1) dodatkowej pamięci.
