# Najwięcej spotkań w jednej sali

Masz jedną salę i listę próśb o rezerwację. Każda prośba to krotka `(poczatek, koniec)` liczb całkowitych,
`poczatek < koniec`, i oznacza przedział półotwarty `[poczatek, koniec)`: spotkanie kończące się o 10
i spotkanie zaczynające się o 10 **nie** kolidują. Wybierz jak najwięcej spotkań, z których żadne dwa
nie nachodzą na siebie, i zwróć ich liczbę. Nie zmieniaj listy wejściowej.
- `[(1, 4), (3, 5), (0, 6), (5, 7), (3, 9), (5, 9), (6, 10), (8, 11), (8, 12), (2, 14), (12, 16)]` → `4`
  (na przykład `(1, 4)`, `(5, 7)`, `(8, 11)`, `(12, 16)`)
- `[(0, 10), (1, 2), (3, 4)]` → `2` (branie spotkania, które zaczyna się najwcześniej, daje tylko 1)
- `[(1, 2), (2, 3), (3, 4)]` → `3`
- `[]` → `0`

Docelowo O(n log n) czasu. Wersja, która dla każdego spotkania przegląda wszystkie wcześniejsze, jest za wolna.
