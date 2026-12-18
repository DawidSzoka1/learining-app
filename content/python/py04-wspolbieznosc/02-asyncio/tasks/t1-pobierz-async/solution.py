"""Idea: semafor z `limit` miejscami ogranicza liczbę trwających wywołań. Każdy adres obsługuje osobna
korutyna: bierze miejsce w semaforze, dopiero potem włącza `asyncio.timeout`, więc czekanie w kolejce nie
zjada limitu czasu. Wyjątki zamieniamy na wartości, a `gather` zwraca wyniki w kolejności adresów.
Czas: ok. ceil(n / limit) razy czas jednego wywołania, pamięć: O(n)."""
import asyncio


async def pobierz_async(adresy, pobierz, limit=10, timeout=None):
    if limit < 1:
        raise ValueError("limit musi być >= 1")
    semafor = asyncio.Semaphore(limit)

    async def jeden(adres):
        async with semafor:
            try:
                async with asyncio.timeout(timeout):
                    return await pobierz(adres)
            except Exception as e:  # noqa: BLE001 (TimeoutError też jest Exception)
                return e

    return list(await asyncio.gather(*(jeden(a) for a in adresy)))
