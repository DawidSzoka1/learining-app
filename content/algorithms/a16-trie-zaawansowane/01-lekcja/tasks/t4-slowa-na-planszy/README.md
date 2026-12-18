# Wszystkie słowa na planszy

`plansza` to prostokątna siatka małych liter (lista list jednoliterowych napisów, co najmniej jedno pole).
Słowo **da się ułożyć** na planszy, jeśli istnieje ścieżka po polach sąsiadujących bokiem (góra, dół,
lewo, prawo), która czyta kolejne litery słowa, a każde pole jest użyte w tym słowie najwyżej raz.
Różne słowa mogą korzystać z tych samych pól.

Zwróć posortowaną listę różnych słów z listy `slowa`, które da się ułożyć. Nie zmieniaj planszy
(albo przywróć ją przed powrotem) ani listy słów.
```
plansza = [["o", "a", "a", "n"],
           ["e", "t", "a", "e"],
           ["i", "h", "k", "r"],
           ["i", "f", "l", "v"]]
slowa = ["oath", "pea", "eat", "rain"]   → ["eat", "oath"]
```
- `[["a", "b"], ["c", "d"]]`, `["abcb", "abdc", "ab", "ac", "ad"]` → `["ab", "abdc", "ac"]`
  („abcb” wymagałoby dwa razy pola „b”, a „ad” idzie po skosie)

Docelowo jedno przeszukiwanie planszy z drzewem prefiksowym wszystkich słów, zamiast osobnego
przeszukiwania dla każdego słowa. Ścieżka, której prefiks nie zaczyna żadnego słowa, ma być
przerywana od razu.
