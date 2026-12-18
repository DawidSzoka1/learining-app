# Wartości piętro po piętrze

Zwróć listę list: pierwsza lista to wartość korzenia, druga to wartości jego dzieci, trzecia to wartości
wnuków i tak dalej. W każdej liście wartości idą od lewej do prawej. Puste drzewo → `[]`.
- `[3, 9, 20, None, None, 15, 7]` → `[[3], [9, 20], [15, 7]]`
- `[1, None, 2, 3]` → `[[1], [2], [3]]`
- `[1]` → `[[1]]`

Docelowo O(n) czasu.
