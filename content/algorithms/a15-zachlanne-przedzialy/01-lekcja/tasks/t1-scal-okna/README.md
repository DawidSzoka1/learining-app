# Scal okna serwisowe

Kilka zespołów zgłosiło okna serwisowe. Każde okno to krotka `(poczatek, koniec)` liczb całkowitych,
`poczatek <= koniec`, i oznacza przedział domknięty: okno trwa od chwili `poczatek` do chwili `koniec`
włącznie. Scal okna, które na siebie nachodzą albo się stykają (`(1, 3)` i `(3, 5)` dają `(1, 5)`),
i zwróć listę rozłącznych okien posortowaną po początku. Okna `(1, 2)` i `(3, 4)` się nie stykają
(między chwilą 2 a 3 jest przerwa), więc zostają osobno. Nie zmieniaj listy wejściowej.
- `[(1, 3), (2, 6), (8, 10), (15, 18)]` → `[(1, 6), (8, 10), (15, 18)]`
- `[(1, 4), (4, 5)]` → `[(1, 5)]`
- `[(1, 10), (2, 3), (4, 5)]` → `[(1, 10)]` (okno w środku innego okna)
- `[(5, 6), (1, 2)]` → `[(1, 2), (5, 6)]` (wejście nie musi być posortowane)
- `[]` → `[]`

Docelowo O(n log n) czasu, gdzie n to liczba okien. Porównywanie każdego okna z każdym jest za wolne.
