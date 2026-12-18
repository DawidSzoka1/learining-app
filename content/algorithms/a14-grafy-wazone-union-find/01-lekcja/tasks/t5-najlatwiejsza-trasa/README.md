# Najłatwiejsza trasa przez góry

`wysokosci` to prostokątna siatka liczb całkowitych `>= 0` (co najmniej jedno pole): wysokość terenu
w każdym polu. Idziesz z lewego górnego rogu do prawego dolnego, w każdym kroku na pole stykające się
bokiem (góra, dół, lewo, prawo). **Wysiłek trasy** to największa różnica wysokości między dwoma kolejnymi
polami na tej trasie (wartość bezwzględna). Zwróć najmniejszy możliwy wysiłek. Nie zmieniaj siatki.
```
[[1, 2, 2],
 [3, 8, 2],
 [5, 3, 5]]   → 2   (trasa 1, 3, 5, 3, 5: żaden krok nie zmienia wysokości o więcej niż 2)
```
- `[[1, 2, 3], [3, 8, 4], [5, 3, 5]]` → `1` (trasa 1, 2, 3, 4, 5)
- `[[7]]` → `0`
- `[[1, 10]]` → `9`

Zwróć uwagę: liczy się najgorszy krok, a nie suma kroków ani długość trasy. Trasa może być kręta.

Docelowo O(P log P) czasu, gdzie P to liczba pól siatki.
