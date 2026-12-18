# Największy zbiornik

Lista `wysokosci` opisuje pionowe ściany ustawione co 1 metr. Wybierasz dwie ściany i nalewasz między nie
wodę. Woda sięga do wysokości niższej z nich, a ściany pomiędzy nie przeszkadzają. Pojemność to odległość
między ścianami razy wysokość niższej. Zwróć największą możliwą pojemność.
- `[3, 1, 2, 5, 2, 4]` → `15` (ściany na pozycjach 0 i 5: odległość 5, wysokość 3)
- `[4, 3, 2, 1, 4]` → `16`
- `[1, 1]` → `1`

Zasady: wysokości są nieujemne. Mniej niż 2 ściany → `0`.

Wymagana złożoność: O(n) czasu i O(1) pamięci.
