# Największy zajęty obszar

Mapa hali serwerowej to lista wierszy, a każdy wiersz to lista zer i jedynek. `1` oznacza zajęte pole,
`0` wolne. Zajęte pola tworzą jeden obszar, jeśli stykają się bokami (góra, dół, lewo, prawo; po skosie
się nie liczy). Zwróć liczbę pól w największym obszarze. Brak zajętych pól albo pusta mapa → `0`.
```
[[1, 1, 0],
 [0, 1, 0],
 [0, 0, 1]]   → 3
```
- `[[1, 0], [0, 1]]` → `1`
- `[[0, 0]]` → `0`

Docelowo O(wiersze × kolumny) czasu.
