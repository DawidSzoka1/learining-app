# Koszt scalania segmentów

Baza danych trzyma dane w segmentach różnej wielkości. Jedna operacja scala dwa dowolne segmenty w jeden.
Koszt operacji to suma rozmiarów obu segmentów, a nowy segment ma rozmiar równy tej sumie. Scalasz tak
długo, aż zostanie jeden segment. Zwróć najmniejszy możliwy łączny koszt. Dla pustej listy i dla jednego
segmentu koszt to `0`.
- `[4, 3, 2, 6]` → `29` (2+3 = 5, potem 4+5 = 9, potem 6+9 = 15; razem 5 + 9 + 15)
- `[1, 2]` → `3`
- `[5]` → `0`

Docelowo O(n log n) czasu.
