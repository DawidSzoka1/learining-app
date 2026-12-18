# Czy nawiasy się zgadzają

Dostajesz fragment kodu albo konfiguracji. Sprawdź, czy nawiasy `()`, `[]` i `{}` są poprawnie sparowane:
każdy otwarty jest zamknięty nawiasem tego samego rodzaju, w dobrej kolejności. Zwróć `True` albo `False`.
- `"{[()]}"` → `True`
- `"f(a[0]) { return 1 }"` → `True`
- `"([)]"` → `False`

Zasady: wszystkie znaki poza nawiasami pomijasz. Pusty tekst → `True`. `"(("` → `False` (coś zostało
otwarte). `")("` → `False` (zamknięcie przed otwarciem).

Docelowo O(n) czasu.
