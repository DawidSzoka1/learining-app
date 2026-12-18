# Najdłuższa seria bez powtórek

Dostajesz listę identyfikatorów tokenów wygenerowanych przez model. Zwróć długość najdłuższego ciągłego
fragmentu, w którym żaden token się nie powtarza.
- `[1, 2, 3, 1, 2, 4]` → `4` (fragment `[3, 1, 2, 4]`)
- `[5, 5, 5]` → `1`
- `[1, 2, 2, 1, 3]` → `3` (fragment `[2, 1, 3]`)

Zasady: pusta lista → `0`.

Wymagana złożoność: O(n) czasu.
