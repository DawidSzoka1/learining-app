# Para o zadanej sumie

Dostajesz listę liczb i liczbę `cel`. Zwróć indeksy dwóch różnych elementów, których suma to `cel`, jako
krotkę `(i, j)` z `i < j`.
- `[2, 7, 11, 15]`, cel 9 → `(0, 1)`
- `[3, 2, 4]`, cel 6 → `(1, 2)`
- `[1, 2, 3]`, cel 7 → `None`

Zasady: jeśli takiej pary nie ma, zwróć `None`. Zakładamy najwyżej jedną taką parę. Tego samego elementu nie
wolno użyć dwa razy, ale dwie równe wartości na różnych pozycjach są w porządku. Liczby mogą być ujemne.

Wymagana złożoność: O(n) czasu.
