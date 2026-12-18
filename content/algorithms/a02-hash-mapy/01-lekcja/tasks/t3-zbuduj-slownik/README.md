# Słownik tokenów i kodowanie

Napisz dwie funkcje:
- `zbuduj_slownik(teksty)` zwraca `dict` słowo → numer. Numery są nadawane od 0 w kolejności pierwszego
  wystąpienia słowa.
- `zakoduj(tekst, slownik)` zamienia tekst na listę numerów. Nieznane słowo dostaje `-1`.

Przykład: `zbuduj_slownik(["ala ma kota", "kot ma ale"])` → `{"ala": 0, "ma": 1, "kota": 2, "kot": 3, "ale": 4}`,
a `zakoduj("ala ma psa", slownik)` → `[0, 1, -1]`.

Zasady: słowa są rozdzielone spacjami. Pusta lista tekstów → `{}`. Pusty tekst → `[]`.
