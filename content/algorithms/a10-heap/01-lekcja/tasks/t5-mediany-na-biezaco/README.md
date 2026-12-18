# Mediana czasów odpowiedzi na bieżąco

Monitoring dostaje czasy odpowiedzi serwera jeden po drugim. Po każdym nowym pomiarze chce znać medianę
wszystkich dotychczasowych pomiarów. Mediana to środkowa wartość po uporządkowaniu, a przy parzystej liczbie
pomiarów średnia dwóch środkowych. Zwróć listę median (jako `float`), po jednej na każdy pomiar.
Pusta lista → `[]`.
- `[5, 2, 8, 1]` → `[5.0, 3.5, 5.0, 3.5]`
- `[10, 20, 30]` → `[10.0, 15.0, 20.0]`
- `[3]` → `[3.0]`

Ograniczenie: obsługa jednego nowego pomiaru ma kosztować O(log n). Sortowanie wszystkiego od nowa po każdym
pomiarze jest za wolne.
