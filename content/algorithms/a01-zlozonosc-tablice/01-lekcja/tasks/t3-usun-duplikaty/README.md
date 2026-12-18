# Usuń duplikaty z posortowanej listy

Lista jest posortowana rosnąco. Usuń powtórzenia **w miejscu** (bez tworzenia nowej listy) i zwróć liczbę
unikalnych elementów `k`. Pierwsze `k` pozycji listy ma zawierać unikalne wartości w kolejności.
- `[1, 1, 2, 3, 3, 3]` → zwraca `3`, lista zaczyna się od `[1, 2, 3]`
- `[2, 2, 2]` → zwraca `1`, lista zaczyna się od `[2]`

Zasady: pusta lista → `0`. To, co zostaje w liście za pozycją `k`, nie ma znaczenia.
Wymagane O(n) czasu, O(1) dodatkowej pamięci.
