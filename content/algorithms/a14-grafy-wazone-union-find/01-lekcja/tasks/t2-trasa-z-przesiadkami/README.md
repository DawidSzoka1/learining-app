# Najtańsza trasa z limitem przesiadek

Jest `n` lotnisk o numerach od `0` do `n − 1`. `loty` to lista krotek `(a, b, cena)`: lot **w jedną stronę**
z `a` do `b` (`a != b`, `cena >= 1`). Zwróć najniższą łączną cenę podróży ze `start` do `cel`, w której jest
**najwyżej `k` przesiadek**, czyli najwyżej `k + 1` lotów (`k >= 0`). Jeśli takiej podróży nie ma, zwróć `-1`.
Dla `start == cel` wynik to `0`. Nie zmieniaj listy wejściowej.

Przykład: `n = 4`, `loty = [(0, 1, 100), (1, 2, 100), (2, 3, 100), (0, 3, 500)]`, `start = 0`, `cel = 3`:
- `k = 0` → `500` (tylko lot bezpośredni)
- `k = 1` → `500` (trasa przez 1 i 2 ma dwie przesiadki)
- `k = 2` → `300`

Inne przykłady:
- `n = 3`, `[(0, 1, 5)]`, `0 → 2`, `k = 5` → `-1`
- `n = 3`, `[(0, 1, 1), (1, 2, 1), (0, 2, 10)]`, `0 → 2`, `k = 0` → `10`

Uwaga: zwykły algorytm Dijkstry tu nie wystarczy, bo tańsza droga do lotniska pośredniego może zużyć
za dużo przesiadek.

Docelowo O(k · E) czasu, gdzie E to liczba lotów.
