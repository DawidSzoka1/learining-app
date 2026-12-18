# Najmniej przeskoków

Usługi rozmawiają ze sobą przez połączenia `(a, b)`, które działają w obie strony. Zwróć najmniejszą liczbę
połączeń, przez które musi przejść żądanie z usługi `start` do usługi `cel`. Jeśli `start == cel`, wynik
to `0`. Jeśli nie da się dotrzeć, wynik to `-1`.

Dla połączeń `[("a", "b"), ("b", "c"), ("c", "d"), ("a", "d"), ("d", "e")]`:
- `start = "a"`, `cel = "c"` → `2`
- `start = "a"`, `cel = "e"` → `2`
- `start = "a"`, `cel = "z"` → `-1`

Docelowo O(V + E) czasu.
