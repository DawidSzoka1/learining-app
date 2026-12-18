# Początek danych w buforze cyklicznym

Bufor cykliczny trzyma pomiary z rosnącymi znacznikami czasu, ale zapis zawinął się na początek tablicy.
Dlatego tablica to posortowana rosnąco lista, obrócona o nieznaną liczbę pozycji: np. `[10, 20, 30, 40, 50]`
mogło się stać `[40, 50, 10, 20, 30]`. Zwróć indeks najmniejszej wartości, czyli najstarszego pomiaru.
- `[40, 50, 10, 20, 30]` → `2`
- `[10, 20, 30]` → `0` (obrót o zero pozycji)
- `[2, 1]` → `1`

Zasady: wartości się nie powtarzają. Pusta lista → `-1`.

Wymagana złożoność: O(log n) czasu.
