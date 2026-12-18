# Wyrażenie z operatorem na końcu

Kalkulator dostaje wyrażenie jako listę tokenów, w której operator stoi zawsze po swoich dwóch argumentach.
Na przykład `["2", "3", "+"]` znaczy `2 + 3`, a `["2", "3", "+", "4", "*"]` znaczy `(2 + 3) * 4`.
Oblicz wartość i zwróć ją jako `int`.
- `["2", "3", "+", "4", "*"]` → `20`
- `["5", "1", "2", "+", "-"]` → `2` (czyli `5 - (1 + 2)`)
- `["7"]` → `7`

Zasady: operatory to `+`, `-`, `*` i `/`. Przy `-` i `/` kolejność ma znaczenie: `["10", "2", "-"]` → `8`.
Dzielenie jest całkowite i obcina wynik w stronę zera: `["7", "-2", "/"]` → `-3`. Liczby mogą być ujemne
(`"-2"` to liczba, a nie operator). Wyrażenie jest zawsze poprawne i nie ma dzielenia przez zero. Wynik
i wszystkie wyniki pośrednie mieszczą się w zakresie liczb 32-bitowych (od −2³¹ do 2³¹ − 1).
