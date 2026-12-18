"""Testy ukryte: losowe scenariusze porównane z symulacją na osi czasu, anulowanie, ExceptionGroup, timeout."""
import asyncio
import random
import time

import pytest

from rozwiazanie import najszybsza


def symulacja(odstep, czasy, bledy):
    """Zwraca (indeks zwycięzcy albo None, zbiór wystartowanych replik)."""
    n = len(czasy)
    starty = [k * odstep for k in range(n)]
    sukcesy = [(starty[k] + czasy[k], k) for k in range(n) if not bledy[k]]
    if not sukcesy:
        return None, set(range(n))
    koniec, zwyciezca = min(sukcesy)
    return zwyciezca, {k for k in range(n) if starty[k] < koniec}


def scenariusz(rng):
    while True:
        n = rng.randint(1, 4)
        odstep = rng.choice([0.0, 0.06])
        czasy = [rng.choice([0.02, 0.05, 0.08, 0.11, 0.14]) for _ in range(n)]
        bledy = [rng.random() < 0.3 for _ in range(n)]
        starty = [k * odstep for k in range(n)]
        konce = sorted(starty[k] + czasy[k] for k in range(n))
        # bez remisów: końce różnią się między sobą i od startów o co najmniej 15 ms
        rozne_konce = all(b - a >= 0.015 for a, b in zip(konce, konce[1:]))
        daleko_od_startow = all(abs(s - e) >= 0.015 for s in starty for e in konce)
        if rozne_konce and daleko_od_startow:
            return odstep, czasy, bledy


def test_losowe_scenariusze():
    rng = random.Random(4044)
    for _ in range(20):
        odstep, czasy, bledy = scenariusz(rng)
        wystartowane, anulowane, zakonczone = set(), set(), set()

        def fabryka(k):
            async def zapytanie():
                wystartowane.add(k)
                try:
                    await asyncio.sleep(czasy[k])
                except asyncio.CancelledError:
                    anulowane.add(k)
                    raise
                zakonczone.add(k)
                if bledy[k]:
                    raise OSError(k)
                return f"r{k}"

            return zapytanie

        zwyciezca, oczek_start = symulacja(odstep, czasy, bledy)

        async def main():
            try:
                wynik = await najszybsza([fabryka(k) for k in range(len(czasy))], odstep=odstep)
            except ExceptionGroup as eg:
                wynik = eg
            # po powrocie nic nie może już działać w tle
            inne = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
            return wynik, inne

        wynik, inne = asyncio.run(main())
        assert not inne, "zostały niezakończone zadania"
        if zwyciezca is None:
            assert isinstance(wynik, ExceptionGroup)
            assert [e.args for e in wynik.exceptions] == [(k,) for k in range(len(czasy))]
        else:
            assert wynik == f"r{zwyciezca}", (odstep, czasy, bledy)
            assert wystartowane == oczek_start, (odstep, czasy, bledy)
            assert anulowane == oczek_start - zakonczone, "trwające zapytania mają zostać anulowane"


def test_nie_startuje_zbednych_replik():
    wywolane_fabryki = []

    def fabryka(k):
        async def z():
            await asyncio.sleep(0.01)
            return k

        wywolane_fabryki.append(k)
        return z()

    async def main():
        return await najszybsza([lambda k=k: fabryka(k) for k in range(5)], odstep=0.1)

    assert asyncio.run(main()) == 0
    assert wywolane_fabryki == [0], "fabryki kolejnych replik nie mogą być wywołane"


def test_timeout_anuluje_wszystko():
    anulowane = []

    async def wolna(k):
        try:
            await asyncio.sleep(5)
        except asyncio.CancelledError:
            anulowane.append(k)
            raise

    async def main():
        start = time.perf_counter()
        with pytest.raises(TimeoutError):
            await najszybsza([lambda: wolna(0), lambda: wolna(1)], timeout=0.1)
        return time.perf_counter() - start

    czas = asyncio.run(main())
    assert czas < 1.0
    assert sorted(anulowane) == [0, 1]


def test_wszystkie_zawiodly_kolejnosc_wyjatkow():
    async def zla(k, czas):
        await asyncio.sleep(czas)
        raise KeyError(k)

    async def main():
        return await najszybsza([lambda: zla(0, 0.05), lambda: zla(1, 0.01)])

    with pytest.raises(ExceptionGroup) as info:
        asyncio.run(main())
    assert [e.args for e in info.value.exceptions] == [(0,), (1,)]


def test_blad_szybciej_niz_odstep_nie_przyspiesza_startu():
    starty = {}

    async def main():
        t0 = time.perf_counter()

        async def zla():
            starty[0] = time.perf_counter() - t0
            raise OSError

        async def dobra():
            starty[1] = time.perf_counter() - t0
            return "ok"

        return await najszybsza([zla, dobra], odstep=0.15)

    assert asyncio.run(main()) == "ok"
    assert starty[1] >= 0.12


def test_jedna_replika():
    async def r():
        return None

    assert asyncio.run(najszybsza([r], odstep=1.0)) is None
