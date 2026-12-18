# Zapytanie zabezpieczone (hedged request)

W dużym systemie większość odpowiedzi przychodzi szybko, ale mały odsetek trwa bardzo długo (zatkana replika,
pauza GC, kolejka na dysku). Przy wielu zapytaniach na jedno żądanie użytkownika ten „ogon” psuje opóźnienie
całości. Jedna z technik opisanych przez Google („The Tail at Scale”, Dean i Barroso) to **hedged request**:
wyślij zapytanie do jednej repliki, a jeśli nie odpowie w krótkim czasie, wyślij je też do następnej. Bierzesz
pierwszą dobrą odpowiedź, a pozostałe zapytania anulujesz.

Sygnatura: `async def najszybsza(fabryki, odstep=0.0, timeout=None)`

- `fabryki`: lista funkcji bez argumentów. Wywołanie `fabryki[k]()` zwraca korutynę z zapytaniem do repliki `k`.
  Pusta lista: `ValueError`.
- Replika `k` (licząc od 0) startuje `k * odstep` sekund po starcie funkcji, **chyba że** wcześniej przyszła już
  dobra odpowiedź. Wtedy jej fabryka nie zostaje w ogóle wywołana. Dla `odstep=0` wszystkie startują od razu.
- Funkcja zwraca wynik **pierwszej** repliki, która zakończyła się bez wyjątku. Repliki, które rzuciły
  wyjątek (podklasę `Exception`), są pomijane i czekasz na pozostałe.
- Zanim funkcja zwróci wynik albo rzuci wyjątek, wszystkie inne trwające zapytania mają zostać **anulowane i
  zakończone** (nic nie może zostać w tle).
- Jeśli wszystkie repliki zawiodły, rzuć `ExceptionGroup` z komunikatem dowolnym i z listą wyjątków replik
  w kolejności `fabryki`.
- `timeout` (sekundy, `None` = bez limitu) dotyczy całej operacji. Po jego upływie anuluj wszystko i rzuć
  `TimeoutError`.

```python
async def replika(nazwa, czas):
    await asyncio.sleep(czas)
    return nazwa

wynik = await najszybsza([lambda: replika("A", 1.0), lambda: replika("B", 0.1)], odstep=0.2)
# po 0.2 s startuje B, po 0.3 s odpowiada "B", A zostaje anulowana -> wynik == "B"
```

Przydatne: `asyncio.create_task`, `asyncio.sleep`, `asyncio.as_completed` albo `asyncio.wait`,
`asyncio.timeout`, `task.cancel()`.
