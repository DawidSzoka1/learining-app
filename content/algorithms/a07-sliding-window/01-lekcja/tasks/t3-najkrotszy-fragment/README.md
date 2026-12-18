# Najkrótszy fragment o wystarczającej sumie

Dostajesz listę dodatnich liczb (np. rozmiary kolejnych paczek danych) i próg. Zwróć długość najkrótszego
ciągłego fragmentu, którego suma jest **większa lub równa** progowi.
- `[2, 3, 1, 2, 4, 3]`, próg `7` → `2` (fragment `[4, 3]`)
- `[1, 4, 4]`, próg `4` → `1`
- `[1, 1, 1]`, próg `5` → `0` (żaden fragment nie wystarcza)

Zasady: wszystkie liczby są dodatnie, próg też. Jeśli żaden fragment nie wystarcza, zwróć `0`. Pusta lista
→ `0`.

Wymagana złożoność: O(n) czasu.
