# Dwa produkty za dokładną kwotę

Masz listę cen posortowaną rosnąco i kwotę `budzet`. Znajdź dwa produkty (dwie różne pozycje listy), których
ceny dają razem dokładnie `budzet`. Zwróć krotkę z tymi cenami, mniejsza pierwsza.
- `[10, 20, 35, 50, 70]`, budżet 85 → `(35, 50)`
- `[5, 5, 8]`, budżet 10 → `(5, 5)`
- `[1, 2, 3]`, budżet 10 → `None`

Zasady: jeśli takiej pary nie ma, zwróć `None`. Jeśli par jest kilka, zwróć tę z najmniejszą pierwszą ceną:
`[1, 2, 3, 4]`, budżet 5 → `(1, 4)`. Jednego produktu nie wolno wziąć dwa razy. Mniej niż 2 ceny → `None`.

Wymagana złożoność: O(n) czasu i O(1) dodatkowej pamięci.
