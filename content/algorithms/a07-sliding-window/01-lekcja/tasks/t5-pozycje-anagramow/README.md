# Przestawione słowo w tekście

Dostajesz tekst i wzór. Znajdź wszystkie miejsca, w których zaczyna się fragment tekstu o długości wzoru,
złożony dokładnie z tych samych liter co wzór, w dowolnej kolejności (anagram wzoru). Zwróć listę indeksów
początków, rosnąco.
- `"cbaebabacd"`, `"abc"` → `[0, 6]` (`"cba"` i `"bac"`)
- `"abab"`, `"ab"` → `[0, 1, 2]` (fragmenty mogą na siebie nachodzić)
- `"aab"`, `"aba"` → `[0]`

Zasady: wzór jest niepusty. Liczba powtórzeń liter musi się zgadzać. Wielkość liter ma znaczenie. Wzór
dłuższy od tekstu → `[]`.

Wymagana złożoność: O(n) czasu dla alfabetu o stałym rozmiarze, gdzie n to długość tekstu (nie O(n · m)).
