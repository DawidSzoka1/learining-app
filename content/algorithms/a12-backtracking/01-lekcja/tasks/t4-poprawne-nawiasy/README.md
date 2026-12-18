# Poprawne nawiasy

Generator testów dla parsera potrzebuje wszystkich poprawnych napisów z `n` par nawiasów `(` i `)`. Napis
jest poprawny, gdy każdy nawias otwierający ma swój zamykający stojący za nim i żaden zamykający nie pojawia
się, zanim zostanie otwarty. Zwróć listę wszystkich takich napisów o długości `2n`. Kolejność napisów
w wyniku jest dowolna. `n = 0` → `[""]`.
- `n = 1` → `["()"]`
- `n = 2` → `["(())", "()()"]`
- `n = 3` → `["((()))", "(()())", "(())()", "()(())", "()()()"]`

Ograniczenie: nie generuj wszystkich 2²ⁿ napisów z nawiasów, żeby dopiero potem odfiltrować poprawne. Każdy
napis, który zaczynasz budować, ma się dać dokończyć do poprawnego.
