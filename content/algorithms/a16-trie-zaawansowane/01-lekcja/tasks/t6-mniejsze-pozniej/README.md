# Ile później było mniejszych

`czasy` to lista czasów odpowiedzi serwisu z kolejnych minut (liczby całkowite, mogą się powtarzać, mogą
być ujemne po korekcie zegara). Dla każdej minuty `i` policz, w ilu **późniejszych** minutach czas był
**ściśle mniejszy** niż `czasy[i]`. Zwróć listę tych liczb. Nie zmieniaj listy wejściowej.
- `[5, 2, 6, 1]` → `[2, 1, 1, 0]` (po 5 są mniejsze 2 i 1; po 2 jest 1; po 6 jest 1; po 1 nic)
- `[3, 3, 3]` → `[0, 0, 0]` (równe się nie liczą)
- `[-1, -2]` → `[1, 0]`
- `[]` → `[]`

Docelowo O(n log n) czasu. Porównanie każdej pary minut (O(n²)) jest za wolne.
