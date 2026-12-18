# Kiedy będzie wolniej

Masz listę czasów odpowiedzi serwera z kolejnych minut. Dla każdej minuty policz, ile minut trzeba czekać,
aż czas odpowiedzi będzie **ściśle większy** niż w tej minucie. Jeśli to się już nie zdarzy, wpisz `0`.
Zwróć listę wyników tej samej długości.
- `[30, 20, 25, 40, 10]` → `[3, 1, 1, 0, 0]`
- `[1, 2, 3]` → `[1, 1, 0]`
- `[5, 5, 6]` → `[2, 1, 0]` (równy czas się nie liczy)

Zasady: pusta lista → `[]`. Wartości mogą być ujemne.

Wymagana złożoność: O(n) czasu. Test zawiera listę ze 100 000 elementów, na której wersja O(n²) nie skończy
się w rozsądnym czasie.
