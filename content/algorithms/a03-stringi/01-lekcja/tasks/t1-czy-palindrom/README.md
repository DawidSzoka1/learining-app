# Palindrom mimo znaków

Sprawdź, czy tekst czyta się tak samo od przodu i od tyłu. Liczą się tylko litery i cyfry. Spacje,
interpunkcja i wielkość liter nie mają znaczenia. Zwróć `True` albo `False`.
- `"Kobyła ma mały bok."` → `True`
- `"A to kanapa pana Kota"` → `True`
- `"kot i kot!"` → `False`

Zasady: pusty tekst → `True`. Tekst bez żadnej litery ani cyfry (np. `"?!"`) → `True`. Cyfry liczą się jak
litery: `"1a2"` → `False`.
