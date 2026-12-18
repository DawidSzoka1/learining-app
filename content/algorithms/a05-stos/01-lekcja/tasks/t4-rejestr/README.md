# Rejestr z szybkim minimum

Napisz klasę `Rejestr`, która przechowuje kolejne pomiary (liczby) i obsługuje cztery metody:
- `dodaj(x)`: dopisuje pomiar na koniec,
- `usun_ostatni()`: usuwa ostatnio dodany pomiar i go zwraca,
- `ostatni()`: zwraca ostatnio dodany pomiar, bez usuwania,
- `minimum()`: zwraca najmniejszy z pomiarów, które są teraz w rejestrze.

Przykład: po `dodaj(5)`, `dodaj(3)`, `dodaj(8)` kolejne wywołania `minimum()`, `ostatni()`, `usun_ostatni()`,
`usun_ostatni()`, `minimum()` zwracają `3`, `8`, `8`, `3`, `5`.

Zasady: gdy rejestr jest pusty, `usun_ostatni()`, `ostatni()` i `minimum()` zwracają `None`. Pomiary mogą się
powtarzać i mogą być ujemne. Usunięcie jednej z dwóch takich samych wartości minimalnych nie zmienia minimum.

Wymagana złożoność: **każda** z czterech metod w O(1) czasu. Pętla po wszystkich pomiarach w `minimum()` nie
spełnia wymagania.
