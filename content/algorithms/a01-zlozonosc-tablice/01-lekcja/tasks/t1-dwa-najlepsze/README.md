# Dwa najlepsze wyniki

Model zwraca listę wyników (liczby). Zwróć krotkę: największy i drugi największy wynik.
- `[3, 9, 4, 7]` → `(9, 7)`
- `[5, 5, 1]` → `(5, 5)`
- `[-4, -1, -9]` → `(-1, -4)`

Zasady: lista ma co najmniej 2 elementy. Jeśli największa wartość występuje więcej niż raz, obie pozycje
krotki są równe. Liczby mogą być ujemne.

Ograniczenie: **bez `sorted` i bez `sort`**, w jednym przejściu po liście. Wymagane O(n) czasu, O(1) pamięci.
