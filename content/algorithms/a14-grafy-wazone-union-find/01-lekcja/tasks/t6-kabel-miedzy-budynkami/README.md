# Kabel między budynkami

Kampus ma budynki w punktach o współrzędnych całkowitych: `punkty` to lista krotek `(x, y)` (co najmniej
jeden punkt, wszystkie różne). Kabel między dwoma budynkami prowadzi się wzdłuż ulic, więc jego długość to
odległość miejska (Manhattan): `|x1 − x2| + |y1 − y2|`. Kabel można położyć między każdą parą budynków.

Zwróć najmniejszą łączną długość kabli, przy której sieć łączy wszystkie budynki (bezpośrednio albo przez
inne budynki). Nie zmieniaj listy wejściowej.
- `[(0, 0), (2, 2), (3, 10), (5, 2), (7, 0)]` → `20`
- `[(3, 12), (-2, 5), (-4, 1)]` → `18`
- `[(0, 0)]` → `0`
- `[(0, 0), (1, 1)]` → `2`

Graf jest tu pełny: n budynków daje n · (n − 1) / 2 możliwych kabli. Docelowo O(n²) czasu (albo
O(n² log n)). Rozwiązanie O(n³) nie zmieści się w limicie.
