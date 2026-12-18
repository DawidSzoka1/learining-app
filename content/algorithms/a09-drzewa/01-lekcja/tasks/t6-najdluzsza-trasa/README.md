# Najdłuższa trasa w sieci

Drzewo opisuje sieć: węzły to urządzenia, a połączenie rodzic–dziecko to kabel. Pakiet może iść kablem
w obie strony, ale przez żadne urządzenie nie przechodzi dwa razy. Zwróć liczbę kabli na najdłuższej możliwej
trasie między dwoma urządzeniami. Trasa nie musi przechodzić przez korzeń. Puste drzewo i drzewo z jednym
węzłem → `0`.
- `[1, 2, 3, 4, 5]` → `3` (na przykład trasa 4 → 2 → 1 → 3)
- `[1, 2]` → `1`
- `[1, 2, None, 3, 4, 5, None, None, 6]` → `4` (trasa 5 → 3 → 2 → 4 → 6 omija korzeń)

Docelowo O(n) czasu: każdy węzeł odwiedzony stałą liczbę razy.
