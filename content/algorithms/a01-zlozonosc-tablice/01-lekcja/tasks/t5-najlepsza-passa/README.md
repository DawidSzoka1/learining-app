# Najlepsza passa

Lista `zmiany` mówi, o ile danego dnia zmieniła się liczba aktywnych użytkowników (plus albo minus). Wybierz
ciągły okres (co najmniej jeden dzień), w którym łączna zmiana jest największa. Zwróć tę łączną zmianę.
- `[2, -5, 3, 4, -1]` → `7` (dni z wartościami 3 i 4)
- `[4, -1, 2, -7, 5]` → `5`
- `[-3, -1, -2]` → `-1`

Zasady: okres to dni leżące obok siebie, bez przerw. Gdy wszystkie wartości są ujemne, wynikiem jest
największa z nich. Pusta lista → `0`.

Wymagane O(n) czasu, O(1) pamięci.
