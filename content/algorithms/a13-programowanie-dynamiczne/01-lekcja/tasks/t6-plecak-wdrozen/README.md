# Co zmieścić w oknie serwisowym

Masz okno serwisowe o długości `pojemnosc` minut i listę zmian do wdrożenia. Zmiana `i` trwa `czasy[i]`
minut (liczba całkowita `>= 1`) i daje `wartosci[i]` punktów korzyści (`>= 0`). Każdą zmianę można wdrożyć
najwyżej raz i tylko w całości. Zwróć największą sumę punktów ze zmian, których łączny czas nie przekracza
`pojemnosc`. Nie zmieniaj list wejściowych.
- `max_wartosc([1, 3, 4, 5], [1, 4, 5, 7], 7)` → `9` (zmiany o czasach 3 i 4)
- `max_wartosc([5, 4, 4], [10, 7, 7], 8)` → `14` (dwie tańsze zmiany biją jedną „najlepszą”)
- `max_wartosc([10], [100], 5)` → `0`
- `max_wartosc([], [], 10)` → `0`

Docelowo O(n · pojemnosc) czasu i O(pojemnosc) dodatkowej pamięci.
