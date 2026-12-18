# Rozchodzenie się aktualizacji

Siatka opisuje szafy w serwerowni. Pole ma jedną z wartości: `0` to puste miejsce, `1` to serwer ze starą
wersją, `2` to serwer z nową wersją. W każdej minucie każdy serwer z nową wersją aktualizuje wszystkie
serwery ze starą wersją, które stykają się z nim bokiem (góra, dół, lewo, prawo). Zwróć liczbę minut, po
której nie zostanie żaden serwer ze starą wersją. Jeśli od początku takiego nie ma, wynik to `0`. Jeśli
jakiś serwer nigdy nie dostanie aktualizacji, wynik to `-1`.
```
[[2, 1, 1],
 [1, 1, 0],
 [0, 1, 1]]   → 4
```
- `[[2, 1, 1, 1, 2]]` → `2`
- `[[2, 1, 1], [0, 1, 1], [1, 0, 1]]` → `-1`
- `[[0, 2]]` → `0`

Docelowo O(wiersze × kolumny) czasu.
