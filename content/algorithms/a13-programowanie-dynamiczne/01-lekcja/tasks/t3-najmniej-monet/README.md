# Najmniej monet

Automat wydaje resztę. `nominaly` to lista różnych nominałów (liczby dodatnie), każdego nominału jest
dowolnie dużo. Zwróć najmniejszą liczbę monet, którymi da się wydać dokładnie `kwota` (`kwota >= 0`).
Jeśli się nie da, zwróć `-1`. Nie zmieniaj listy `nominaly`.
- `min_monet([1, 2, 5], 11)` → `3` (5 + 5 + 1)
- `min_monet([1, 3, 4], 6)` → `2` (3 + 3; branie zawsze największej monety dałoby 4 + 1 + 1, czyli 3 monety)
- `min_monet([2], 3)` → `-1`
- `min_monet([5], 0)` → `0`

Docelowo O(kwota · k) czasu, gdzie k to liczba nominałów, i O(kwota) pamięci. W testach kwota sięga
60 000, więc rekurencja o takiej głębokości przekroczy domyślny limit Pythona (1000 ramek): licz pętlą
od najmniejszych kwot.
