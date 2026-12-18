# Dwa posortowane logi

Dwa serwery zapisują czasy żądań (liczby całkowite). Każda lista jest już posortowana rosnąco. Zwróć jedną
listę ze wszystkimi czasami z obu, też posortowaną rosnąco.
- `[1, 4, 9]` i `[2, 3, 10]` → `[1, 2, 3, 4, 9, 10]`
- `[]` i `[5, 6]` → `[5, 6]`
- `[1, 1]` i `[1]` → `[1, 1, 1]`

Zasady: powtórzenia zostają. Listy mogą mieć różne długości i mogą być puste. List wejściowych nie zmieniaj.

Ograniczenie: **bez `sorted` i bez `sort`**. Wymagana złożoność: O(n + m) czasu.
