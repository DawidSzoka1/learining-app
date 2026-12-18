# Głęboka kopia bez modułu copy

Napisz funkcję `gleboka_kopia(obj)`, która zwraca głęboką kopię zagnieżdżonej struktury danych.
Nie wolno używać modułu `copy` (ani `pickle`, `json` itp.): chodzi o to, żeby samemu przejść strukturę.

Struktura składa się wyłącznie z:
- wartości prostych: `int`, `float`, `str`, `bool`, `None`,
- pojemników: `list`, `dict`, `tuple`, `set`, dowolnie zagnieżdżonych.

Przykład:

```python
oryginal = {"porty": [80, 443], "tagi": {"a", "b"}, "punkt": (1, [2, 3])}
kopia = gleboka_kopia(oryginal)

kopia == oryginal                     # True
kopia["porty"] is oryginal["porty"]   # False
kopia["porty"].append(8080)           # oryginał bez zmian
kopia["punkt"][1].append(4)           # oryginał bez zmian
```

Zasady:
- Wynik ma być równy oryginałowi (`==`) i mieć te same typy pojemników.
- Żadna lista, słownik ani zbiór z wyniku nie może być tym samym obiektem co w oryginale, na żadnym poziomie.
- Krotka może zawierać listę, więc jej elementy też trzeba skopiować.
- Klucze słowników i elementy zbiorów są niemutowalne (tak wymaga Python), można je wstawić bez kopiowania.
- Wartości proste zwracaj bez zmian.
- Struktura nie zawiera cykli (żaden pojemnik nie zawiera samego siebie).
