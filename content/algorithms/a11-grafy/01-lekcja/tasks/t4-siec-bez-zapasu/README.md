# Sieć bez zapasu

W sieci jest `n` serwerów o numerach od `0` do `n − 1` (`n ≥ 1`) i lista połączeń `(a, b)` działających
w obie strony. Nie ma powtórzonych połączeń ani połączeń serwera z samym sobą. Zwróć `True`, jeśli spełnione
są oba warunki naraz:
- z każdego serwera da się dotrzeć do każdego innego,
- nie ma ani jednego zbędnego połączenia, czyli usunięcie dowolnego połączenia odcina jakiś serwer od reszty.

Przykłady:
- `n = 5`, `[(0, 1), (0, 2), (0, 3), (1, 4)]` → `True`
- `n = 5`, `[(0, 1), (1, 2), (2, 3), (1, 3), (1, 4)]` → `False` (połączenie w trójkącie 1, 2, 3 jest zbędne)
- `n = 4`, `[(0, 1), (2, 3)]` → `False` (dwie osobne części)
- `n = 1`, `[]` → `True`
