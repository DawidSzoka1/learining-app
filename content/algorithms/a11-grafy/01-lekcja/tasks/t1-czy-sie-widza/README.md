# Czy serwery się widzą

Dostajesz listę połączeń między serwerami. Każde połączenie to para nazw `(a, b)` i działa w obie strony.
Sprawdź, czy z serwera `start` da się dotrzeć do serwera `cel`, idąc po połączeniach (także przez inne
serwery). Jeśli `start == cel`, odpowiedź to `True`, nawet gdy serwer nie ma żadnych połączeń.

Dla połączeń `[("a", "b"), ("b", "c"), ("d", "e")]`:
- `start = "a"`, `cel = "c"` → `True`
- `start = "a"`, `cel = "e"` → `False`
- `start = "x"`, `cel = "x"` → `True`

Docelowo O(V + E) czasu.
