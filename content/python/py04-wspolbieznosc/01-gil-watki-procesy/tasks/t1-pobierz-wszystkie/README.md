# Pobierz wszystko, ale nie więcej niż N naraz

Serwis musi pobrać dane spod kilkuset adresów. Robienie tego po kolei trwa za długo, a wysłanie wszystkich
zapytań naraz zaleje zdalny serwer (i może skończyć się blokadą). Napisz funkcję, która pobiera współbieżnie
w puli wątków, z limitem równoległości, i zbiera osobno wyniki i błędy.

```python
def pobierz(adres):            # blokujące I/O, np. requests.get(adres).text
    ...

wyniki, bledy = pobierz_wszystkie(["a", "b", "c"], pobierz, max_rownolegle=2)
# wyniki == {"a": "...", "c": "..."}
# bledy  == {"b": TimeoutError(...)}
```

Sygnatura: `pobierz_wszystkie(adresy, pobierz, max_rownolegle=8)`

- `adresy`: lista napisów (bez powtórzeń), `pobierz`: funkcja jednego argumentu, która może trwać długo
  i może rzucić dowolny wyjątek dziedziczący po `Exception`.
- Zwraca krotkę `(wyniki, bledy)`: dwa słowniki. `wyniki[adres]` to wartość zwrócona przez `pobierz(adres)`,
  `bledy[adres]` to **obiekt wyjątku**, który rzuciło `pobierz(adres)`. Każdy adres trafia do dokładnie jednego
  słownika. Klucze w obu słownikach są w kolejności występowania w `adresy`.
- W żadnej chwili nie może trwać więcej niż `max_rownolegle` wywołań `pobierz` jednocześnie.
- Wywołania mają być naprawdę współbieżne: dla 20 adresów po 0.1 s każdy i `max_rownolegle=10` całość ma
  trwać około 0.2 s, a nie 2 s.
- Dla `max_rownolegle < 1` rzuć `ValueError`. Dla pustej listy zwróć `({}, {})`.
- Funkcja wraca dopiero wtedy, gdy wszystkie wywołania się zakończyły.

Użyj `concurrent.futures.ThreadPoolExecutor`. Testy podstawiają własną funkcję `pobierz` (z `time.sleep`
zamiast sieci), która mierzy, ile wywołań trwa naraz.
