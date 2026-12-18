# Kolejka o ograniczonej pojemności (bounded blocking queue)

Klasyczne zadanie z rozmów o współbieżności (LeetCode 1188 „Design Bounded Blocking Queue”). Kolejka łączy
producentów i konsumentów działających w różnych wątkach. Ograniczona pojemność daje **backpressure**: szybki
producent musi zaczekać, zamiast zapełnić całą pamięć.

Napisz klasę `OgraniczonaKolejka` **bez** modułu `queue` (to właśnie jego zachowanie odtwarzasz). Użyj
`threading.Condition` albo `threading.Lock` i `threading.Condition`.

Sygnatura: `OgraniczonaKolejka(pojemnosc)`

- `pojemnosc < 1`: `ValueError`.
- `put(element, timeout=None)`: dodaje element na koniec. Jeśli kolejka jest pełna, **czeka**, aż zwolni się
  miejsce. Z `timeout` (sekundy) czeka najwyżej tyle i, jeśli miejsce się nie zwolniło, rzuca `TimeoutError`
  (element nie zostaje dodany).
- `get(timeout=None)`: zdejmuje i zwraca element z początku (FIFO). Jeśli kolejka jest pusta, czeka na element.
  Z `timeout` po upływie czasu rzuca `TimeoutError`.
- `len(kolejka)`: liczba elementów w tej chwili.
- Czekanie nie może zużywać procesora (żadnych pętli z `time.sleep`): wątek ma spać na warunku i zostać
  obudzony przez `notify`.
- Wszystkie metody są bezpieczne przy wywołaniach z wielu wątków naraz.

```python
k = OgraniczonaKolejka(2)
k.put(1); k.put(2)
k.put(3, timeout=0.1)   # TimeoutError: kolejka pełna
k.get()                 # 1
```

Testy uruchamiają po kilku producentów i konsumentów i sprawdzają, że żaden element nie zginął ani się nie
powtórzył, że pojemność nigdy nie jest przekroczona i że `put` na pełnej kolejce naprawdę czeka.
