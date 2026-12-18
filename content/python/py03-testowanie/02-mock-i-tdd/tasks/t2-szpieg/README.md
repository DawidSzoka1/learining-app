# Własny szpieg: mały odpowiednik `Mock`

`unittest.mock.Mock` wygląda na magię, ale jego rdzeń to zwykła klasa z metodą `__call__`, która zapisuje
argumenty i decyduje, co zwrócić. Napisz klasę `Szpieg`, żeby zobaczyć to od środka.

```python
api = Szpieg(side_effect=[TimeoutError("raz"), 4.0])
api("EUR")                  # rzuca TimeoutError
api("EUR", cache=False)     # zwraca 4.0
api.liczba_wywolan          # 2
api.wywolania               # [(("EUR",), {}), (("EUR",), {"cache": False})]
api.sprawdz_ostatnie("EUR", cache=False)   # przechodzi
api.sprawdz_ostatnie("USD")                # AssertionError
```

Sygnatura: `Szpieg(return_value=None, side_effect=None)`

- Atrybuty `return_value` i `side_effect` są publiczne i można je zmienić po utworzeniu obiektu.
- Każde wywołanie `szpieg(*args, **kwargs)` **najpierw** zapisuje parę `(args, kwargs)` (krotka i słownik) na
  końcu listy `wywolania`, nawet jeśli potem rzuci wyjątek. Zapisz kopię słownika argumentów nazwanych.
- Potem decyduje o wyniku według `side_effect`, w tej kolejności:
  1. `None`: zwraca `return_value`.
  2. Wyjątek: klasa wyjątku (podklasa `BaseException`) albo jego instancja. Rzuca go.
  3. Coś wywoływalnego (funkcja, lambda): woła ją z tymi samymi argumentami i zwraca jej wynik.
  4. Cokolwiek innego traktuje jako iterowalne (lista, krotka, generator). Każde wywołanie bierze kolejny
     element. Jeśli element jest wyjątkiem (klasą albo instancją), rzuca go, a w przeciwnym razie go zwraca.
     Gdy elementy się skończą, rzuca `StopIteration`. Iterator twórz raz, przy pierwszym użyciu albo przy
     przypisaniu nowego `side_effect`, a nie przy każdym wywołaniu.
- `liczba_wywolan`: właściwość (property) tylko do odczytu, równa długości `wywolania`.
- `sprawdz_ostatnie(*args, **kwargs)`: rzuca `AssertionError`, jeśli nie było żadnego wywołania albo ostatnie
  miało inne argumenty. Inaczej nic nie robi.
- `sprawdz_raz(*args, **kwargs)`: rzuca `AssertionError`, jeśli liczba wywołań jest różna od 1 albo jedyne
  wywołanie miało inne argumenty.
- `resetuj()`: czyści listę wywołań (nie zmienia `return_value` ani `side_effect`).

Uwaga: prawdziwy `Mock` ma dodatkowo atrybuty-dzieci, specyfikacje (`spec`) i specjalną wartość `DEFAULT`.
Tu ich nie robimy.
