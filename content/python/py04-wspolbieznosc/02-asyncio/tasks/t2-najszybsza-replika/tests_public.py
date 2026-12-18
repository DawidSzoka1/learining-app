"""Testy publiczne (te same, które widzisz w treści)."""
import asyncio

import pytest

from rozwiazanie import *  # noqa: F403


def test_przyklad_z_tresci():
    anulowane = []

    async def replika(nazwa, czas):
        try:
            await asyncio.sleep(czas)
        except asyncio.CancelledError:
            anulowane.append(nazwa)
            raise
        return nazwa

    async def main():
        wynik = await najszybsza([lambda: replika("A", 1.0), lambda: replika("B", 0.1)], odstep=0.2)
        return wynik, list(anulowane)

    assert asyncio.run(main()) == ("B", ["A"])


def test_bledy_sa_pomijane():
    async def zla():
        raise ConnectionError("padła")

    async def dobra():
        await asyncio.sleep(0.05)
        return 7

    assert asyncio.run(najszybsza([zla, dobra])) == 7


def test_pusta_lista():
    with pytest.raises(ValueError):
        asyncio.run(najszybsza([]))
