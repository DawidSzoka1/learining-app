# Słowo na planszy

Plansza to lista napisów o równej długości. Każdy napis to wiersz liter. Sprawdź, czy da się ułożyć słowo
`slowo`, zaczynając od dowolnego pola i przechodząc za każdym razem na pole sąsiednie w górę, w dół, w lewo
albo w prawo (po skosie nie wolno). Każde pole może zostać użyte w jednym słowie najwyżej raz. Wielkość liter
ma znaczenie. Zwróć `True` albo `False`.

Dla planszy:
```
KOTA
RAKI
LOSY
```
- `"KRAK"` → `True`
- `"TKS"` → `True`
- `"KOK"` → `False` (jedyne `K` obok `O` musiałoby zostać użyte dwa razy)
- `"TAKS"` → `False`

Zasady: puste słowo → `True`. Pusta plansza (`[]`) i niepuste słowo → `False`. Po skończeniu funkcji
plansza ma wyglądać tak samo jak na początku.
