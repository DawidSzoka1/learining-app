# Seria sukcesów z tolerancją

Masz historię kolejnych wywołań zewnętrznego API: `True` to sukces, `False` to błąd. Zwróć długość
najdłuższego ciągłego fragmentu historii, w którym było **najwyżej `k` błędów**.
- `[True, True, False, True, True, False, True]`, `k = 1` → `5`
- ta sama historia, `k = 0` → `2`
- ta sama historia, `k = 2` → `7`

Zasady: `k >= 0`. Pusta historia → `0`. `[False, False, False]`, `k = 2` → `2` (fragment może się składać
z samych błędów).

Wymagana złożoność: O(n) czasu, O(1) dodatkowej pamięci.
