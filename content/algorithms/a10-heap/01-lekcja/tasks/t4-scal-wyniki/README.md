# Wyniki z kilku shardów

Zapytanie poszło do `k` shardów bazy. Każdy shard odesłał swoją listę liczb posortowaną rosnąco. Zwróć jedną
listę ze wszystkimi liczbami, posortowaną rosnąco. Powtórzenia zostają. Niektóre listy mogą być puste.
Brak list → `[]`.
- `[[1, 4, 7], [2, 5], [3, 6, 9]]` → `[1, 2, 3, 4, 5, 6, 7, 9]`
- `[[1, 1], [1]]` → `[1, 1, 1]`
- `[[], [3]]` → `[3]`

Ograniczenie: bez `sorted`, bez `sort` i bez gotowego `heapq.merge`. Docelowo O(n log k), gdzie `n` to łączna
liczba elementów.
