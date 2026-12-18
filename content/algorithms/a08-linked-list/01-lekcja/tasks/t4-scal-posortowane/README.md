# Łączenie dwóch posortowanych strumieni

Dwa serwisy wysyłają zdarzenia ze znacznikami czasu. Każdy strumień to lista węzłów posortowana rosnąco.
Połącz je w jedną listę posortowaną rosnąco i zwróć jej głowę. Użyj istniejących węzłów, nie twórz nowych
dla danych.
- `[1, 4, 9]` i `[2, 3, 10, 11]` → `[1, 2, 3, 4, 9, 10, 11]`
- `[1, 2]` i `[1, 2]` → `[1, 1, 2, 2]`
- pusta lista i `[5, 6]` → `[5, 6]`

Zasady: obie listy puste → `None`. Wartości mogą się powtarzać, także między listami.

Wymagana złożoność: O(n + m) czasu, O(1) dodatkowej pamięci.
