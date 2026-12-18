# Liczba z nagłówka

Wartości z nagłówków HTTP i parametrów przychodzą jako tekst, czasem z dopiskami. Wyciągnij liczbę całkowitą
z początku tekstu według tych reguł, w tej kolejności:
1. Pomiń spacje na początku.
2. Potem może stać jeden znak `+` albo `-`.
3. Potem czytaj cyfry tak długo, jak są. Pierwszy znak, który nie jest cyfrą, kończy czytanie.
4. Jeśli nie przeczytałeś ani jednej cyfry, zwróć `None`.

- `"  42"` → `42`
- `"-17ms"` → `-17`
- `"abc 5"` → `None`

Zasady: `"007"` → `7`. `"3.9"` → `3`. `"+"`, `"- 5"`, `"--5"` i pusty tekst → `None`. `"-0"` → `0`.

Ograniczenie: **bez `int()` i bez `float()`**. Liczbę składasz samodzielnie z kolejnych znaków.
