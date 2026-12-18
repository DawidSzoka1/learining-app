# Ścieżki decyzji

Drzewo opisuje drzewo decyzyjne: zaczynasz w korzeniu i w każdym węźle idziesz w lewo albo w prawo, aż
trafisz do liścia. Zwróć wszystkie możliwe drogi od korzenia do liścia. Każda droga to lista wartości
kolejnych węzłów. Kolejność dróg: od lewej do prawej (droga przez lewe dziecko przed drogą przez prawe).
Puste drzewo → `[]`.
- `[1, 2, 3, None, 5]` → `[[1, 2, 5], [1, 3]]`
- `[5, 4, 8, 11, None, 13, 4]` → `[[5, 4, 11], [5, 8, 13], [5, 8, 4]]`
- `[7]` → `[[7]]`
