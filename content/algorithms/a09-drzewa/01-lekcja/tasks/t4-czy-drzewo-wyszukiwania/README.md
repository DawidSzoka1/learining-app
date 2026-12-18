# Czy to poprawne drzewo wyszukiwania

Sprawdź, czy drzewo spełnia własność BST z teorii: dla każdego węzła wszystkie wartości w lewym poddrzewie
są ściśle mniejsze, a wszystkie w prawym ściśle większe. Powtórzona wartość oznacza, że drzewo nie jest
poprawne. Puste drzewo jest poprawne.
- `[2, 1, 3]` → `True`
- `[5, 1, 4, None, None, 3, 6]` → `False`
- `[5, 4, 6, None, None, 3, 7]` → `False`
- `[2, 2]` → `False`

Docelowo O(n) czasu.
