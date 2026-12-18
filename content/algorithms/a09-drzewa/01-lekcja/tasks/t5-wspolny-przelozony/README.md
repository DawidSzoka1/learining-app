# Wspólny przełożony

Drzewo opisuje strukturę zespołu: korzeń to szef, dzieci węzła to jego bezpośredni podwładni (najwyżej
dwoje). Wartości to unikalne numery pracowników. Dostajesz numery `a` i `b`. Zwróć numer osoby, która stoi
najniżej w strukturze i ma pod sobą obie te osoby. Przyjmujemy, że każdy „ma pod sobą” także samego siebie,
więc jeśli `a` jest przełożonym `b`, wynikiem jest `a`. Jeśli `a == b`, wynikiem jest `a`.
Jeśli któregoś numeru nie ma w drzewie (albo drzewo jest puste), zwróć `None`.

Dla drzewa `[3, 5, 1, 6, 2, 0, 8, None, None, 7, 4]`:
- `a = 5`, `b = 1` → `3`
- `a = 5`, `b = 4` → `5`
- `a = 7`, `b = 4` → `2`
- `a = 5`, `b = 99` → `None`

Docelowo O(n) czasu.
