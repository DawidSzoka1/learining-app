# Wszystkie zestawy flag

Aplikacja ma listę flag funkcji (feature flags). Każda flaga może być włączona albo wyłączona. Zespół QA chce
przetestować każdy możliwy zestaw włączonych flag. Zwróć listę wszystkich zestawów. Zestaw to lista
włączonych flag w tej samej kolejności, w jakiej stoją w wejściu. Pusty zestaw (wszystko wyłączone) też się
liczy. Nazwy flag się nie powtarzają. Kolejność zestawów w wyniku jest dowolna (test ją porządkuje).
Pusta lista flag → `[[]]`.
- `["a", "b"]` → `[[], ["a"], ["b"], ["a", "b"]]`
- `["x"]` → `[[], ["x"]]`
- `[]` → `[[]]`

Docelowo O(2ⁿ · n) czasu.
