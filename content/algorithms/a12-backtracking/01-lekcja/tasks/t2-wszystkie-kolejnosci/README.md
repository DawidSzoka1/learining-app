# Wszystkie kolejności

Chcesz sprawdzić, czy testy integracyjne przechodzą niezależnie od kolejności uruchomienia. Dostajesz listę
różnych elementów. Zwróć listę wszystkich możliwych kolejności tych elementów. Każda kolejność to lista
zawierająca wszystkie elementy dokładnie raz. Kolejność list w wyniku jest dowolna (test ją porządkuje).
Listy wejściowej nie zmieniaj. Pusta lista → `[[]]`.
- `[1, 2, 3]` → `[[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]`
- `["b", "a"]` → `[["b", "a"], ["a", "b"]]`
- `["a"]` → `[["a"]]`

Docelowo O(n! · n) czasu.
