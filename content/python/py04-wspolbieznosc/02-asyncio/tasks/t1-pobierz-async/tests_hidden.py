"""Testy ukryte: losowe scenariusze porównane z wersją sekwencyjną, limit, timeout liczony od startu wywołania."""
import asyncio
import random
import time

import pytest

from rozwiazanie import pobierz_async


def test_losowe_scenariusze():
    rng = random.Random(4043)
    for _ in range(12):
        n = rng.randint(0, 15)
        adresy = [f"u{i}" for i in range(n)]
        plan = {a: rng.choice(["ok", "ok", "ok", "blad", "wolny"]) for a in adresy}
        limit = rng.randint(1, 5)
        stan = {"teraz": 0, "szczyt": 0, "wywolania": []}

        async def pobierz(adres):
            stan["teraz"] += 1
            stan["szczyt"] = max(stan["szczyt"], stan["teraz"])
            stan["wywolania"].append(adres)
            try:
                await asyncio.sleep(0.3 if plan[adres] == "wolny" else rng.choice([0, 0.001, 0.005]))
                if plan[adres] == "blad":
                    raise ValueError(adres)
                return adres * 2
            finally:
                stan["teraz"] -= 1

        wyniki = asyncio.run(pobierz_async(adresy, pobierz, limit=limit, timeout=0.05))
        assert len(wyniki) == n
        for a, w in zip(adresy, wyniki):
            if plan[a] == "ok":
                assert w == a * 2
            elif plan[a] == "blad":
                assert type(w) is ValueError and w.args == (a,)
            else:
                assert isinstance(w, TimeoutError), (a, w)
        assert sorted(stan["wywolania"]) == sorted(adresy)
        assert stan["szczyt"] <= limit
        assert stan["teraz"] == 0


def test_timeout_liczony_od_startu_wywolania():
    # limit 1: dziesięć wywołań po 0.05 s idzie po kolei (ok. 0.5 s), timeout 0.2 s dotyczy każdego osobno
    async def pobierz(adres):
        await asyncio.sleep(0.05)
        return adres

    wyniki = asyncio.run(pobierz_async(list(range(10)), pobierz, limit=1, timeout=0.2))
    assert wyniki == list(range(10)), "czekanie w kolejce na semafor nie może zjadać timeoutu"


def test_bez_timeoutu():
    async def pobierz(adres):
        await asyncio.sleep(0.15)
        return adres

    assert asyncio.run(pobierz_async(["x", "y"], pobierz, limit=2)) == ["x", "y"]


def test_wolne_nie_blokuja_szybkich():
    kolejnosc = []

    async def pobierz(adres):
        await asyncio.sleep(0.2 if adres == "wolny" else 0.01)
        kolejnosc.append(adres)
        return adres

    start = time.perf_counter()
    asyncio.run(pobierz_async(["wolny", "a", "b", "c"], pobierz, limit=2))
    assert kolejnosc[-1] == "wolny"
    assert time.perf_counter() - start < 0.6


def test_domyslny_limit_10():
    stan = {"teraz": 0, "szczyt": 0}

    async def pobierz(adres):
        stan["teraz"] += 1
        stan["szczyt"] = max(stan["szczyt"], stan["teraz"])
        await asyncio.sleep(0.02)
        stan["teraz"] -= 1

    wyniki = asyncio.run(pobierz_async(list(range(35)), pobierz))
    assert wyniki == [None] * 35
    assert stan["szczyt"] == 10


def test_pusta_lista():
    async def pobierz(adres):
        raise AssertionError("nie powinno być wywołane")

    assert asyncio.run(pobierz_async([], pobierz)) == []


@pytest.mark.parametrize("limit", [0, -2])
def test_walidacja(limit):
    async def pobierz(adres):
        return adres

    with pytest.raises(ValueError):
        asyncio.run(pobierz_async(["a"], pobierz, limit=limit))
