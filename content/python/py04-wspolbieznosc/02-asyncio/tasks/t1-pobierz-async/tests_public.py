"""Testy publiczne (te same, które widzisz w treści)."""
import asyncio
import time

import pytest

from rozwiazanie import *  # noqa: F403


def test_wyniki_bledy_timeout():
    async def pobierz(adres):
        if adres == "wolny":
            await asyncio.sleep(1)
        if adres == "zly":
            raise KeyError(adres)
        return adres.upper()

    wyniki = asyncio.run(pobierz_async(["a", "wolny", "zly", "b"], pobierz, limit=4, timeout=0.1))
    assert wyniki[0] == "A" and wyniki[3] == "B"
    assert isinstance(wyniki[1], TimeoutError)
    assert isinstance(wyniki[2], KeyError)


def test_limit_i_wspolbieznosc():
    stan = {"teraz": 0, "szczyt": 0}

    async def pobierz(adres):
        stan["teraz"] += 1
        stan["szczyt"] = max(stan["szczyt"], stan["teraz"])
        await asyncio.sleep(0.1)
        stan["teraz"] -= 1
        return adres

    start = time.perf_counter()
    wyniki = asyncio.run(pobierz_async([str(i) for i in range(20)], pobierz, limit=10))
    czas = time.perf_counter() - start
    assert wyniki == [str(i) for i in range(20)]
    assert stan["szczyt"] <= 10
    assert czas < 1.0, f"{czas:.2f} s: wywołania nie czekają równocześnie"


def test_zly_limit():
    with pytest.raises(ValueError):
        asyncio.run(pobierz_async(["a"], None, limit=0))
