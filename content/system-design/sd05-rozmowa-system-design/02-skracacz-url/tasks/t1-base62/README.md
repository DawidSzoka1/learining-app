# Kodowanie base62

Skracacz linków zamienia numer kolejny linku na krótki kod złożony z cyfr i liter. Napisz dwie funkcje:

- `koduj(n)`: zamienia nieujemną liczbę całkowitą na napis w systemie o podstawie 62,
- `dekoduj(kod)`: zamienia taki napis z powrotem na liczbę.

Alfabet (stała `ALFABET` w pliku startowym) to kolejno: cyfry `0-9` (wartości 0–9), małe litery `a-z`
(wartości 10–35), wielkie litery `A-Z` (wartości 36–61). Najbardziej znacząca cyfra stoi po lewej, jak
w zwykłym zapisie liczb.

Przykłady:
- `koduj(0)` → `"0"`
- `koduj(61)` → `"Z"`
- `koduj(62)` → `"10"`
- `koduj(125)` → `"21"` (bo 125 = 2 · 62 + 1)
- `koduj(1000000)` → `"4c92"`
- `dekoduj("4c92")` → `1000000`
- `dekoduj("00a")` → `10` (zera wiodące są dozwolone przy dekodowaniu)

Zasady brzegowe:
- `koduj` nie dodaje zer wiodących (wyjątek: sama liczba 0 to `"0"`).
- `koduj(n)` dla `n < 0` zgłasza `ValueError`.
- `dekoduj("")` oraz `dekoduj` napisu ze znakiem spoza alfabetu zgłaszają `ValueError`.
- Liczby mogą być dowolnie duże.
