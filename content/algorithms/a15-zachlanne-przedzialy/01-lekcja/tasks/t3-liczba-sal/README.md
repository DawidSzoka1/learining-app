# Ile sal potrzeba

Dostajesz listę spotkań na jeden dzień. Każde spotkanie to krotka `(poczatek, koniec)` liczb całkowitych,
`poczatek < koniec`, i oznacza przedział półotwarty `[poczatek, koniec)`: sala zwolniona o 10 może od razu
przyjąć spotkanie, które zaczyna się o 10. Zwróć najmniejszą liczbę sal, w których zmieszczą się
**wszystkie** spotkania (spotkania nie da się przenieść ani podzielić). Nie zmieniaj listy wejściowej.
- `[(0, 30), (5, 10), (15, 20)]` → `2`
- `[(7, 10), (2, 4)]` → `1`
- `[(1, 5), (5, 10), (10, 15)]` → `1` (każde spotkanie zaczyna się, gdy poprzednie się kończy)
- `[(1, 10), (2, 9), (3, 8)]` → `3`
- `[]` → `0`

Ta liczba to największa liczba spotkań trwających w tej samej chwili.

Docelowo O(n log n) czasu. Liczenie dla każdego spotkania, z iloma innymi się nakłada, jest za wolne.
