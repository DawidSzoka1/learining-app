# Najczęstsze tokeny

Dostajesz tekst i liczbę `k`. Podziel tekst na słowa (po spacjach, małe litery) i zwróć `k` najczęstszych
słów jako listę, od najczęstszego. Tak buduje się słownik tokenów (vocabulary) dla modeli językowych.
- `"the cat and the dog and the bird"`, k = 2 → `["the", "and"]`
- `"b a b a c"`, k = 2 → `["a", "b"]`
- `"Ala ala ALA kot"`, k = 1 → `["ala"]`

Zasady: przy remisie wcześniej ma być słowo wcześniejsze alfabetycznie. Jeśli różnych słów jest mniej niż `k`,
zwróć wszystkie. Pusty tekst → `[]`.
