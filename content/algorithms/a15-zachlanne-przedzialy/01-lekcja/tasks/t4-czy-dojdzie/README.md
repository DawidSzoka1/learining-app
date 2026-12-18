# Czy dojdziesz do końca

Stoisz na polu `0` listy `skoki` (niepusta lista liczb całkowitych `>= 0`). Wartość `skoki[i]` to
**największa** długość skoku z pola `i`: możesz z niego przejść na dowolne pole od `i + 1` do `i + skoki[i]`.
Zwróć `True`, jeśli da się dojść do ostatniego pola, a `False` w przeciwnym razie. Nie zmieniaj listy.
- `[2, 3, 1, 1, 4]` → `True` (0 → 1 → 4)
- `[3, 2, 1, 0, 4]` → `False` (każda droga kończy się na polu 3, z którego nie da się skoczyć)
- `[0]` → `True` (już stoisz na ostatnim polu)
- `[0, 1]` → `False`

Docelowo O(n) czasu i O(1) dodatkowej pamięci. Testy mierzą pamięć: lista „osiągalnych pól” jest za duża.
