# Dobudowa sieci

Firma ma `n` serwerowni o numerach od `0` do `n − 1`. Część jest już połączona: `istniejace` to lista par
`(a, b)` gotowych łączy (działają w obie strony i nic nie kosztują). `propozycje` to lista krotek
`(a, b, koszt)`: łącze, które można dobudować za `koszt` (`koszt >= 1`).

Zwróć najmniejszy łączny koszt dobudowy, po której z każdej serwerowni da się dotrzeć do każdej innej.
Jeśli nawet po zbudowaniu wszystkich propozycji sieć nie będzie spójna, zwróć `-1`. Jeśli sieć jest spójna
od początku, wynik to `0`. Nie zmieniaj list wejściowych.
- `n = 4`, `istniejace = [(0, 1)]`, `propozycje = [(1, 2, 5), (2, 3, 2), (0, 2, 3), (1, 3, 9)]` → `5`
  (łącza `(2, 3)` za 2 i `(0, 2)` za 3)
- `n = 3`, `istniejace = [(0, 1), (1, 2)]`, `propozycje = [(0, 2, 7)]` → `0`
- `n = 3`, `istniejace = []`, `propozycje = [(0, 1, 4)]` → `-1`

Docelowo O(E log E) czasu, gdzie E to łączna liczba łączy istniejących i proponowanych.
