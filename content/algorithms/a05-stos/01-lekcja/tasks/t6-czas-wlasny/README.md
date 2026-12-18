# Czas własny funkcji

Profiler zapisał log wywołań funkcji w jednym wątku. Każdy wpis to krotka `(nazwa, zdarzenie, czas)`, gdzie
zdarzenie to `"start"` albo `"koniec"`, a czas to liczba całkowita. Wpisy są w kolejności czasu. Funkcja
może wywoływać inne funkcje, także samą siebie. Wtedy zewnętrzne wywołanie czeka, aż wewnętrzne się skończy.

**Czas własny** wywołania to czas od startu do końca minus czas, w którym działały wywołania z jego wnętrza.
Zwróć słownik: nazwa funkcji → suma czasów własnych wszystkich jej wywołań.

Czas liczysz jako różnicę: wywołanie od 2 do 5 trwało 3.

- `[("a", "start", 0), ("b", "start", 2), ("b", "koniec", 5), ("a", "koniec", 6)]` → `{"a": 3, "b": 3}`
  (`a` trwało 6, z czego 3 zajęło `b`)
- `[("a", "start", 0), ("a", "start", 1), ("a", "koniec", 3), ("a", "koniec", 4)]` → `{"a": 4}`
  (wewnętrzne `a` ma 2, zewnętrzne 4 − 2 = 2)

Zasady: log jest zawsze poprawny: każdy `"koniec"` zamyka ostatnio rozpoczęte i jeszcze niezamknięte
wywołanie. Pusty log → `{}`. Wywołanie może trwać 0. Dwa wywołania mogą stać jedno po drugim, bez
zagnieżdżenia.
