# Trójki o sumie zero

Znajdź wszystkie trójki liczb z listy (z trzech różnych pozycji), których suma to 0. Każdą trójkę zwróć jako
krotkę ułożoną rosnąco. Wynik to lista krotek posortowana rosnąco, bez powtórzeń.
- `[3, -2, -1, 0, 2, -2]` → `[(-2, -1, 3), (-2, 0, 2)]`
- `[0, 0, 0, 0]` → `[(0, 0, 0)]`
- `[1, 2, -4]` → `[]`

Zasady: lista nie musi być posortowana i może mieć powtórzenia. Ta sama trójka wartości trafia do wyniku
tylko raz, nawet jeśli da się ją ułożyć z różnych pozycji. Mniej niż 3 liczby → `[]`.

Wymagana złożoność: O(n²) czasu.
