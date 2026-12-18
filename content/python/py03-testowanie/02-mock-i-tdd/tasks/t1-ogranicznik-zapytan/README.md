# Ogranicznik zapytań z wstrzykiwanym zegarem

API publiczne prawie zawsze ma limit zapytań (rate limiting): na przykład najwyżej 100 zapytań na minutę na
jednego klienta. Napisz klasę `Ogranicznik`, która to liczy metodą przesuwanego okna (sliding window log), i to
tak, żeby dało się ją przetestować **bez czekania**: zegar jest parametrem konstruktora.

```python
ogr = Ogranicznik(limit=2, okno_s=10, zegar=lambda: czas[0])
czas = [0.0]
ogr.pozwol("ala")    # True  (1. zapytanie w oknie)
ogr.pozwol("ala")    # True  (2.)
ogr.pozwol("ala")    # False (limit wyczerpany)
ogr.pozwol("ola")    # True  (każdy klucz ma osobny limit)
czas[0] = 10.0
ogr.pozwol("ala")    # True  (zapytania z chwili 0 już wypadły z okna)
```

Sygnatura: `Ogranicznik(limit, okno_s, zegar=time.monotonic)`

- `limit` (int) to największa liczba **przyjętych** zapytań jednego klucza w oknie, `okno_s` (liczba) to długość
  okna w sekundach. Dla `limit < 1` albo `okno_s <= 0` konstruktor rzuca `ValueError`.
- `zegar` to funkcja bez argumentów zwracająca bieżący czas w sekundach. Klasa nie woła `time` bezpośrednio,
  tylko `zegar()`.
- `pozwol(klucz) -> bool`: odczytuje czas `t = zegar()`. Zapytanie przyjęte w chwili `s` liczy się do okna,
  jeśli `t - s < okno_s` (czyli po dokładnie `okno_s` sekundach już się nie liczy). Jeśli w oknie jest mniej niż
  `limit` przyjętych zapytań, zapisz to zapytanie i zwróć `True`, w przeciwnym razie zwróć `False`.
  Odrzucone zapytania **nie** liczą się do limitu.
- `pozostalo(klucz) -> int`: ile zapytań klucz może jeszcze wykonać w chwili `zegar()`, bez zapisywania czegokolwiek.
- Zegar nigdy się nie cofa. Pamięć: dla każdego klucza trzymaj najwyżej `limit` znaczników czasu.
- Czas: zamortyzowane O(1) na wywołanie (podpowiedź: `collections.deque`).

Wszystkie testy podają sztuczny zegar, więc cały zestaw wykonuje się w ułamku sekundy, chociaż „symuluje” godziny.
