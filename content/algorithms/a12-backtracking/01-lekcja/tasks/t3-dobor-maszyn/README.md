# Dobór maszyn

Chmura oferuje kilka typów maszyn. Lista `moce` mówi, ile rdzeni ma każdy typ (różne dodatnie liczby).
Potrzebujesz dokładnie `cel` rdzeni. Każdy typ możesz wziąć dowolnie wiele razy. Zwróć wszystkie różne
zestawy maszyn, które dają razem dokładnie `cel`. Zestaw to lista mocy posortowana rosnąco. Zestawy różniące
się tylko kolejnością to ten sam zestaw i mają wystąpić raz. Kolejność zestawów w wyniku jest dowolna.
- `moce = [2, 3, 6, 7]`, `cel = 7` → `[[2, 2, 3], [7]]`
- `moce = [2, 3, 5]`, `cel = 8` → `[[2, 2, 2, 2], [2, 3, 3], [3, 5]]`
- `moce = [2]`, `cel = 1` → `[]`

Zasady: `cel = 0` → `[[]]` (nic nie trzeba kupować). Pusta lista `moce` przy `cel > 0` → `[]`.
