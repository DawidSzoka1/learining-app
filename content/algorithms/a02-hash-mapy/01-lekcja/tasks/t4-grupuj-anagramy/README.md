# Grupowanie anagramów

Pogrupuj słowa, które składają się z tych samych liter. Zwróć listę grup.
- `["kot", "tok", "ala", "kto", "laa"]` → `[["kot", "tok", "kto"], ["ala", "laa"]]`
- `["ab", "cd", "ba"]` → `[["ab", "ba"], ["cd"]]`

Zasady: kolejność grup według pierwszego wystąpienia. Kolejność słów w grupie jak w wejściu. Słowo bez pary
tworzy grupę jednoelementową. Pusta lista → `[]`.
