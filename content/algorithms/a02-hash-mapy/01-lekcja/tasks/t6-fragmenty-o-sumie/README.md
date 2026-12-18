# Fragmenty o zadanej sumie

Dostajesz listę liczb i liczbę `cel`. Policz, ile ciągłych, niepustych fragmentów listy ma sumę równą `cel`.
- `[1, 2, 3]`, cel 3 → `2` (fragmenty `[1, 2]` i `[3]`)
- `[1, -1, 1, -1]`, cel 0 → `4`
- `[0, 0]`, cel 0 → `3`

Zasady: fragment to elementy leżące obok siebie. Fragmenty o tych samych wartościach, ale na innych
pozycjach, liczą się osobno. Liczby mogą być ujemne i równe zero. Pusta lista → `0`.

Wymagana złożoność: O(n) czasu.
