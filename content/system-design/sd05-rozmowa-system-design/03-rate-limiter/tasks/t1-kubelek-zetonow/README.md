# Rate limiter: kubełek żetonów

Zaimplementuj klasę `Limiter`, która ogranicza liczbę zapytań każdego klienta algorytmem token bucket.

- `Limiter(pojemnosc, tempo)`: każdy klient ma własny kubełek mieszczący najwyżej `pojemnosc` żetonów.
  W każdej sekundzie przybywa `tempo` żetonów (żetony przybywają płynnie: po pół sekundy przybywa połowa `tempo`).
  Kubełek nigdy nie ma więcej niż `pojemnosc` żetonów.
- `pozwol(klient, teraz)`: `teraz` to czas w sekundach (liczba, może być ułamkowa). Jeśli w tej chwili klient
  ma co najmniej 1 żeton, metoda zużywa 1 żeton i zwraca `True`. W przeciwnym razie zwraca `False`
  i niczego nie zużywa.
- Kubełek klienta, który pojawia się pierwszy raz, jest pełny.
- Klienci są niezależni: zapytania jednego nie zużywają żetonów drugiego.
- Czas przekazywany w kolejnych wywołaniach nigdy nie maleje.

Przykład dla `Limiter(3, 1)` (pojemność 3, jeden żeton na sekundę) i klienta `"a"`:

| `teraz` | wynik | dlaczego |
|---|---|---|
| 0 | True | pełny kubełek: 3 żetony, zostają 2 |
| 0 | True | zostaje 1 |
| 0 | True | zostaje 0 |
| 0 | False | brak żetonów |
| 1 | True | przez sekundę przybył 1 żeton |
| 1 | False | znów 0 |
| 2.5 | True | przybyło 1,5 żetonu, zostaje 0,5 |
| 2.5 | False | 0,5 to mniej niż 1 |
| 10 | True | przybyło 7,5, ale kubełek mieści najwyżej 3 |

Po tym ostatnim wywołaniu w chwili 10 udadzą się jeszcze dokładnie dwa zapytania klienta `"a"`.
Pierwsze zapytanie klienta `"b"` w chwili 10 zwraca `True`.

Wymagana złożoność: O(1) na zapytanie. Nie uruchamiaj żadnych wątków ani zegarów: wszystko da się policzyć
z czasu, który minął od poprzedniego zapytania klienta.
