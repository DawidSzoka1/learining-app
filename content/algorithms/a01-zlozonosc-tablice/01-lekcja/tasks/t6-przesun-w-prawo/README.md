# Przesunięcie listy

Przesuń elementy listy o `k` pozycji w prawo. Element, który wypada za koniec, wraca na początek. Zmień listę
**w miejscu**, funkcja nic nie zwraca.
- `[1, 2, 3, 4, 5]`, k = 2 → lista to `[4, 5, 1, 2, 3]`
- `[1, 2, 3]`, k = 4 → lista to `[3, 1, 2]`
- `[7]`, k = 3 → lista to `[7]`

Zasady: `k ≥ 0` i może być większe niż długość listy. `k = 0` nic nie zmienia. Pusta lista zostaje pusta.

Ograniczenie: O(n) czasu i O(1) dodatkowej pamięci. To znaczy: bez drugiej listy i bez wycinków.
