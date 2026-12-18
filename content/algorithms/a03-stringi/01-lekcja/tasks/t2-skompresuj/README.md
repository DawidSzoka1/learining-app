# Kompresja powtórzeń

Skróć tekst: każdą serię takich samych znaków obok siebie zastąp jednym znakiem i liczbą powtórzeń. Jeśli
znak występuje w serii tylko raz, liczby nie dopisuj.
- `"aaabcc"` → `"a3bc2"`
- `"abc"` → `"abc"`
- `"zzzzzzzzzzzz"` (12 razy `z`) → `"z12"`

Zasady: tekst składa się tylko z liter. Wielkość liter ma znaczenie: `"aA"` → `"aA"`. Ten sam znak w dwóch
osobnych seriach liczysz osobno: `"aabaa"` → `"a2ba2"`. Pusty tekst → `""`.

Wymagana złożoność: O(n) czasu dla całej funkcji, razem z budowaniem wyniku.
