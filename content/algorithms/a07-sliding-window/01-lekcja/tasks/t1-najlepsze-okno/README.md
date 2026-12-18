# Najbardziej obciążone minuty

Dostajesz listę liczby żądań w kolejnych minutach i liczbę `k`. Znajdź `k` kolejnych minut, w których łącznie
było najwięcej żądań, i zwróć tę łączną liczbę.
- `[4, 2, 9, 7, 1]`, `k = 2` → `16` (minuty z `9` i `7`)
- `[4, 2, 9, 7, 1]`, `k = 5` → `23`
- `[-5, -2, -8, -1]`, `k = 2` → `-7`

Zasady: `k >= 1`. Jeśli lista jest krótsza niż `k`, zwróć `None`: `[1]`, `k = 2` → `None`. Wartości mogą być
ujemne (np. lista zmian, a nie liczby żądań).

Wymagana złożoność: O(n) czasu, niezależnie od `k`.
