# Usuwanie od końca

Usuń z listy k-ty węzeł licząc od końca (ostatni węzeł to `k = 1`). Zwróć głowę listy po zmianie.
- `[1, 2, 3, 4, 5]`, `k = 2` → `[1, 2, 3, 5]`
- `[1, 2, 3]`, `k = 3` → `[2, 3]` (usuwasz pierwszy węzeł)
- `[9]`, `k = 1` → pusta lista (`None`)

Zasady: pusta lista → `None`. Jeśli `k` jest poza zakresem (`k < 1` albo `k` większe niż długość listy),
lista zostaje bez zmian: `[1, 2, 3]`, `k = 4` → `[1, 2, 3]`.

Najpierw dowolna działająca wersja, potem cel: jedno przejście po liście.
