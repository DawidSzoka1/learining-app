# Limit żądań

Napisz filtr dla API: klient może wykonać najwyżej `limit` przyjętych żądań w każdym oknie o długości `okno`
sekund. Dostajesz listę czasów kolejnych żądań (w sekundach, niemalejąco). Dla każdego żądania zdecyduj, czy
je przyjąć. Żądanie w chwili `t` przyjmujesz, jeśli w przedziale `(t - okno, t]` przyjęto wcześniej mniej niż
`limit` żądań. Odrzucone żądania się nie liczą. Zwróć listę wartości `True` (przyjęte) i `False`
(odrzucone).
- `[1, 2, 3, 11, 12, 12]`, `limit = 2`, `okno = 10` → `[True, True, False, True, True, False]`
- `[0, 0, 0]`, `limit = 2`, `okno = 5` → `[True, True, False]`
- `[1, 2, 3, 4]`, `limit = 1`, `okno = 2` → `[True, False, True, False]`

Zasady: w pierwszym przykładzie żądanie w chwili `11` jest przyjęte, bo przedział `(1, 11]` zawiera tylko
jedno przyjęte żądanie (z chwili `2`). Kilka żądań może mieć ten sam czas. `limit >= 1`, `okno >= 1`. Pusta
lista → `[]`.

Wymagana złożoność: O(n) czasu.
