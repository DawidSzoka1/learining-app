# Pierwsze zepsute wydanie

Wydania aplikacji mają numery od `0` do `n - 1`. W którymś momencie wkradł się błąd i od tego wydania
wszystkie kolejne też są zepsute. Dostajesz `n` i funkcję `czy_zepsute(i)`, która uruchamia testy na wydaniu
`i` i zwraca `True` albo `False`. Uruchomienie testów jest drogie. Zwróć numer pierwszego zepsutego wydania.
- `n = 6`, zepsute są wydania od 4 w górę → `4`
- `n = 6`, wszystkie zepsute → `0`
- `n = 6`, żadne nie jest zepsute → `-1`

Zasady: `n = 0` → `-1`. Funkcja `czy_zepsute` dostaje tylko numery od `0` do `n - 1`.

Wymaganie: test liczy wywołania `czy_zepsute`. Dla miliona wydań wolno jej wywołać najwyżej 25 razy.
