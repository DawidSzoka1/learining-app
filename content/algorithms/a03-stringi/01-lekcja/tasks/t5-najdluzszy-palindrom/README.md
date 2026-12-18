# Najdłuższy fragment lustrzany

Znajdź w tekście najdłuższy ciągły fragment, który jest palindromem, i zwróć go.
- `"xabbay"` → `"abba"`
- `"banana"` → `"anana"`
- `"abc"` → `"a"`

Zasady: tutaj liczy się każdy znak i wielkość liter (inaczej niż w zadaniu 1). Jeśli jest kilka fragmentów
o tej samej, największej długości, zwróć ten, który zaczyna się najwcześniej. Pusty tekst → `""`.

Wymagana złożoność: O(n²) czasu albo lepsza, O(1) dodatkowej pamięci poza wynikiem.
