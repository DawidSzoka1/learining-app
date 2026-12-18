# Suma tokenów w zakresie

Masz listę `dlugosci`, gdzie każdy element to liczba tokenów w jednym dokumencie. Dostajesz wiele pytań
`(a, b)`: ile tokenów mają razem dokumenty od indeksu `a` do `b` włącznie? Zwróć listę odpowiedzi w kolejności
pytań.
- `dlugosci = [4, 2, 7, 1]`, pytania `[(0, 1), (1, 3), (2, 2)]` → `[6, 10, 7]`
- `dlugosci = [5]`, pytania `[(0, 0)]` → `[5]`

Zasady: zawsze `0 ≤ a ≤ b < len(dlugosci)`. Brak pytań → `[]`.

Pytań może być dużo więcej niż dokumentów. Wymagana złożoność: O(n + p) czasu, gdzie n to liczba dokumentów,
a p to liczba pytań.
