# Asynchroniczne pobieranie z limitem i timeoutem

To samo zadanie co pula wątków z lekcji 1, ale w asyncio, w stylu serwisu na FastAPI albo aiohttp: pobierz
dane spod wielu adresów współbieżnie, najwyżej `limit` naraz, z timeoutem na każde pojedyncze zapytanie.

```python
async def pobierz(adres):      # np. await klient.get(adres)
    ...

wyniki = await pobierz_async(["a", "b", "c"], pobierz, limit=2, timeout=1.0)
# [dane_a, TimeoutError(), dane_c]
```

Sygnatura: `async def pobierz_async(adresy, pobierz, limit=10, timeout=None)`

- `pobierz` to funkcja `async def` jednego argumentu. Może trwać długo i może rzucić wyjątek dziedziczący po
  `Exception`.
- Zwraca listę tej samej długości co `adresy`. Element `i` to wynik `await pobierz(adresy[i])` albo **obiekt
  wyjątku**, który to wywołanie rzuciło. Przekroczenie timeoutu daje na tej pozycji obiekt `TimeoutError`.
- Najwyżej `limit` wywołań `pobierz` może trwać jednocześnie. `limit < 1`: `ValueError` (rzucony przy
  `await pobierz_async(...)`).
- `timeout` (sekundy albo `None` = bez limitu) liczy się osobno dla każdego wywołania, od chwili, gdy to
  wywołanie się zaczęło, a nie od startu całej funkcji. Czekanie w kolejce na wolne miejsce się nie liczy.
- Wywołania mają naprawdę czekać równocześnie: 20 adresów po 0.1 s z `limit=10` to około 0.2 s.
- Błąd jednego adresu nie przerywa pozostałych.

Narzędzia: `asyncio.Semaphore`, `asyncio.timeout` (Python 3.11+) i `asyncio.gather`.
