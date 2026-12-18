# Dekorator ponawiający wywołanie

Wywołania sieciowe czasem zawodzą przejściowo: timeout, zerwane połączenie, HTTP 503. Standardowa obrona to
ponowić próbę po chwili, za każdym razem czekając dwa razy dłużej (exponential backoff). Napisz dekorator
z parametrami `ponawiaj`.

```python
@ponawiaj(proby=4, wyjatki=(ConnectionError, TimeoutError), przerwa=0.5)
def pobierz(url):
    ...

pobierz("https://api.example.com/x")
# 1. próba: ConnectionError  -> czeka 0.5 s
# 2. próba: ConnectionError  -> czeka 1.0 s
# 3. próba: sukces           -> zwraca wynik
```

Sygnatura: `ponawiaj(proby=3, wyjatki=(Exception,), przerwa=0.0, czekaj=time.sleep)`

- `proby`: łączna maksymalna liczba wywołań funkcji (pierwsze też się liczy). Dla `proby < 1` rzuć
  `ValueError` od razu, przy wywołaniu `ponawiaj(...)`, zanim jakakolwiek funkcja zostanie ozdobiona.
- `wyjatki`: krotka klas wyjątków, po których warto próbować ponownie. Wyjątek **spoza** tej krotki leci
  dalej natychmiast, bez kolejnych prób.
- Po nieudanej próbie numer `k` (liczonej od 1), jeśli zostały jeszcze próby, wywołaj
  `czekaj(przerwa * 2 ** (k - 1))`, czyli kolejno `przerwa`, `2 * przerwa`, `4 * przerwa` i tak dalej.
  Wywołuj `czekaj` także wtedy, gdy `przerwa` wynosi 0. Testy podstawiają własną funkcję `czekaj`, więc nie
  wołaj `time.sleep` bezpośrednio.
- Gdy ostatnia dozwolona próba też się nie uda, wyjątek z tej próby leci dalej (bez czekania po niej).
- Ozdobiona funkcja przyjmuje dowolne argumenty pozycyjne i nazwane, przekazuje je bez zmian i zwraca wynik
  oryginału.
- Ozdobiona funkcja zachowuje `__name__` i `__doc__` oryginału.
- Każde wywołanie ozdobionej funkcji liczy próby od nowa.
