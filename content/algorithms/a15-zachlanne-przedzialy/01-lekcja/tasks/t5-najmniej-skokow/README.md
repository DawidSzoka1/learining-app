# Najmniej skoków

Zasady jak w poprzednim zadaniu: stoisz na polu `0`, a `skoki[i]` to największa długość skoku z pola `i`.
Tym razem wiadomo, że do ostatniego pola **da się dojść**. Zwróć najmniejszą liczbę skoków, która tam
prowadzi. Nie zmieniaj listy.
- `[2, 3, 1, 1, 4]` → `2` (0 → 1 → 4)
- `[2, 3, 0, 1, 4]` → `2`
- `[1, 1, 1, 1]` → `3`
- `[7]` → `0`

Docelowo O(n) czasu i O(1) dodatkowej pamięci. Tablica „najmniej skoków do każdego pola” liczona
dla każdej pary pól jest za wolna.
