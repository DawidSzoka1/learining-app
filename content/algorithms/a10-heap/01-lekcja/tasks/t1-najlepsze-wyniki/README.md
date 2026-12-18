# Najlepsze wyniki wyszukiwania

Wyszukiwarka policzyła ocenę (score) dla każdego dokumentu. Dostajesz listę ocen i liczbę `k`. Zwróć `k`
najwyższych ocen, od najwyższej do najniższej. Powtórzone oceny liczą się osobno. Jeśli ocen jest mniej
niż `k`, zwróć wszystkie. Dla `k = 0` albo pustej listy zwróć `[]`.
- `[3, 9, 4, 7, 1]`, k = 2 → `[9, 7]`
- `[5, 5, 1]`, k = 2 → `[5, 5]`
- `[2, 8]`, k = 5 → `[8, 2]`

Ograniczenie: nie sortuj całej listy ocen (bez `sorted(oceny)` i `oceny.sort()`) i nie używaj gotowego
`nlargest`. Dokumentów są miliony, a `k` jest małe. Docelowo O(n log k) czasu i O(k) pamięci.
