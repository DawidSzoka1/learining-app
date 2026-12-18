"""Idea: dla każdej repliki k tworzymy zadanie, które najpierw śpi k * odstep, a potem woła fabrykę. Zadania
odbieramy przez as_completed w kolejności ukończenia: pierwszy sukces kończy pętlę, błędy pomijamy. Blok finally
anuluje wszystko, co jeszcze trwa (także repliki, które jeszcze śpią, więc ich fabryka nie zostanie wywołana),
i czeka na zakończenie anulowanych zadań. Cała operacja jest w asyncio.timeout.
Czas: do pierwszego sukcesu (albo timeout), pamięć: O(liczba replik)."""
import asyncio


async def najszybsza(fabryki, odstep=0.0, timeout=None):
    if not fabryki:
        raise ValueError("brak replik")

    async def uruchom(k, fabryka):
        if k and odstep:
            await asyncio.sleep(k * odstep)
        return await fabryka()

    zadania = [asyncio.create_task(uruchom(k, f)) for k, f in enumerate(fabryki)]
    try:
        async with asyncio.timeout(timeout):
            for gotowe in asyncio.as_completed(zadania):
                try:
                    return await gotowe
                except Exception:  # noqa: BLE001 (błąd jednej repliki: czekamy na kolejne)
                    continue
        raise ExceptionGroup("wszystkie repliki zawiodły", [z.exception() for z in zadania])
    finally:
        for z in zadania:
            z.cancel()
        await asyncio.gather(*zadania, return_exceptions=True)
