# Wspólny początek ścieżek

Dostajesz listę ścieżek z logów serwera. Zwróć najdłuższy tekst, od którego zaczyna się każda z nich.
Porównujesz znak po znaku, nie całe segmenty między ukośnikami.
- `["/api/v1/users", "/api/v1/orders", "/api/v2/users"]` → `"/api/v"`
- `["logs/app", "data/app"]` → `""`
- `["/health"]` → `"/health"`

Zasady: pusta lista → `""`. Jeśli któraś ścieżka jest pusta, wynik to `""`. Wielkość liter ma znaczenie.
