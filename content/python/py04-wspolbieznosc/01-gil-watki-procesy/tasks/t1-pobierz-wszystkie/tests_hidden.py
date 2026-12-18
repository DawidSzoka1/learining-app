"""Testy ukryte: losowe opóźnienia i błędy porównane z wersją sekwencyjną, limit, kolejność kluczy, brzegi."""
import random
import threading
import time

import pytest

from rozwiazanie import pobierz_wszystkie


class Licznik:
    def __init__(self):
        self.lock = threading.Lock()
        self.teraz = 0
        self.szczyt = 0
        self.wywolania = []

    def wejdz(self, adres):
        with self.lock:
            self.teraz += 1
            self.szczyt = max(self.szczyt, self.teraz)
            self.wywolania.append(adres)

    def wyjdz(self):
        with self.lock:
            self.teraz -= 1


def sekwencyjnie(adresy, plan):
    wyniki, bledy = {}, {}
    for a in adresy:
        if plan[a] is None:
            wyniki[a] = a * 2
        else:
            bledy[a] = plan[a]
    return wyniki, bledy


def test_losowe_porownanie():
    rng = random.Random(4041)
    for _ in range(15):
        n = rng.randint(1, 25)
        adresy = [f"u{i}" for i in rng.sample(range(100), n)]
        plan = {a: rng.choice([None, None, None, KeyError, OSError]) for a in adresy}
        limit = rng.randint(1, 6)
        licznik = Licznik()
        rng_opoznienia = {a: rng.choice([0, 0.001, 0.005, 0.01]) for a in adresy}

        def pobierz(adres):
            licznik.wejdz(adres)
            try:
                time.sleep(rng_opoznienia[adres])
                if plan[adres] is not None:
                    raise plan[adres](adres)
                return adres * 2
            finally:
                licznik.wyjdz()

        wyniki, bledy = pobierz_wszystkie(adresy, pobierz, max_rownolegle=limit)
        oczek_w, oczek_b = sekwencyjnie(adresy, plan)
        assert wyniki == oczek_w
        assert list(wyniki) == list(oczek_w), "kolejność kluczy jak w adresy"
        assert list(bledy) == list(oczek_b), "kolejność kluczy jak w adresy"
        for a, e in bledy.items():
            assert type(e) is plan[a] and e.args == (a,), "w bledy ma być obiekt rzuconego wyjątku"
        assert sorted(licznik.wywolania) == sorted(adresy), "każdy adres pobrany dokładnie raz"
        assert licznik.szczyt <= limit
        assert licznik.teraz == 0, "funkcja wróciła, zanim skończyły się wywołania"


def test_limit_jest_wykorzystany():
    licznik = Licznik()

    def pobierz(adres):
        licznik.wejdz(adres)
        time.sleep(0.05)
        licznik.wyjdz()
        return 1

    start = time.perf_counter()
    pobierz_wszystkie([str(i) for i in range(30)], pobierz, max_rownolegle=6)
    czas = time.perf_counter() - start
    assert licznik.szczyt <= 6
    assert czas < 0.6, f"30 x 0.05 s przy 6 naraz to ok. 0.25 s, a trwało {czas:.2f} s"


def test_limit_jeden_to_po_kolei():
    licznik = Licznik()

    def pobierz(adres):
        licznik.wejdz(adres)
        time.sleep(0.002)
        licznik.wyjdz()
        return adres

    wyniki, _ = pobierz_wszystkie(list("abcdef"), pobierz, max_rownolegle=1)
    assert licznik.szczyt == 1
    assert list(wyniki) == list("abcdef")


def test_pusta_lista():
    assert pobierz_wszystkie([], lambda a: a) == ({}, {})


def test_domyslny_limit_8():
    licznik = Licznik()

    def pobierz(adres):
        licznik.wejdz(adres)
        time.sleep(0.05)
        licznik.wyjdz()

    wyniki, bledy = pobierz_wszystkie([str(i) for i in range(24)], pobierz)
    assert not bledy and all(v is None for v in wyniki.values()) and len(wyniki) == 24
    assert 2 <= licznik.szczyt <= 8


@pytest.mark.parametrize("limit", [0, -3])
def test_walidacja(limit):
    with pytest.raises(ValueError):
        pobierz_wszystkie(["a"], lambda a: a, max_rownolegle=limit)


def test_wszystkie_bledy():
    def pobierz(adres):
        raise RuntimeError(adres)

    wyniki, bledy = pobierz_wszystkie(["x", "y"], pobierz, max_rownolegle=2)
    assert wyniki == {}
    assert [e.args for e in bledy.values()] == [("x",), ("y",)]
