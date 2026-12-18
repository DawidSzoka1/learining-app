# Porównanie wersji

Numery wersji to liczby rozdzielone kropkami, np. `"1.12.3"`. Porównaj dwie wersje. Zwróć `-1`, gdy pierwsza
jest starsza, `1`, gdy jest nowsza, i `0`, gdy są równe.
- `"1.2.10"` i `"1.2.9"` → `1`
- `"1.0"` i `"1"` → `0`
- `"0.9"` i `"1"` → `-1`

Zasady: części porównujesz jako liczby, od lewej. Brakująca część liczy się jak 0. Zera na początku części
nie mają znaczenia: `"2.01"` i `"2.1"` → `0`. Wejście jest zawsze poprawne: niepuste, same cyfry i kropki.
