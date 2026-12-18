"""Testy ukryte: wielu producentów i konsumentów (multizbiór się zgadza), pojemność, FIFO, czekanie bez CPU."""
import random
import sys
import threading
import time
from collections import Counter

import pytest

import rozwiazanie
from rozwiazanie import OgraniczonaKolejka
from testhelpers import bez_wywolan


def test_nie_uzywa_modulu_queue():
    bez_wywolan(rozwiazanie, "Queue", "SimpleQueue", "LifoQueue", "PriorityQueue")


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_producenci_i_konsumenci(seed):
    rng = random.Random(4042 + seed)
    pojemnosc = rng.randint(1, 4)
    k = OgraniczonaKolejka(pojemnosc)
    n_prod, n_kons, na_producenta = rng.randint(1, 4), rng.randint(1, 4), 300
    stary = sys.getswitchinterval()
    sys.setswitchinterval(1e-5)  # częste przełączanie wątków ujawnia wyścigi
    odebrane, przekroczenia = [], []
    lock = threading.Lock()
    try:
        def producent(p):
            for i in range(na_producenta):
                k.put((p, i))
                if len(k) > pojemnosc:
                    przekroczenia.append(len(k))

        lacznie = n_prod * na_producenta
        podzial = [lacznie // n_kons + (1 if j < lacznie % n_kons else 0) for j in range(n_kons)]

        def konsument(ile):
            moje = [k.get(timeout=10) for _ in range(ile)]
            with lock:
                odebrane.append(moje)

        watki = [threading.Thread(target=producent, args=(p,)) for p in range(n_prod)]
        watki += [threading.Thread(target=konsument, args=(ile,)) for ile in podzial]
        for w in watki:
            w.start()
        for w in watki:
            w.join(timeout=30)
        assert not any(w.is_alive() for w in watki), "zawieszenie (deadlock albo zgubione notify)"
    finally:
        sys.setswitchinterval(stary)
    wszystkie = [x for lista in odebrane for x in lista]
    assert Counter(wszystkie) == Counter((p, i) for p in range(n_prod) for i in range(na_producenta))
    assert not przekroczenia, f"pojemność {pojemnosc} przekroczona: {przekroczenia[:3]}"
    for lista in odebrane:  # elementy jednego producenta wychodzą w kolejności wstawienia
        for p in range(n_prod):
            od_p = [i for q, i in lista if q == p]
            assert od_p == sorted(od_p)
    assert len(k) == 0


def test_fifo_jeden_watek():
    k = OgraniczonaKolejka(100)
    dane = list(range(100))
    for x in dane:
        k.put(x)
    assert [k.get() for _ in range(100)] == dane


def test_timeout_nie_dodaje_elementu():
    k = OgraniczonaKolejka(1)
    k.put("x")
    start = time.perf_counter()
    with pytest.raises(TimeoutError):
        k.put("y", timeout=0.2)
    assert 0.15 <= time.perf_counter() - start < 2
    assert len(k) == 1 and k.get() == "x"
    with pytest.raises(TimeoutError):
        k.get(timeout=0.05)


def test_get_budzi_sie_po_put():
    k = OgraniczonaKolejka(3)
    wynik = []
    w = threading.Thread(target=lambda: wynik.append(k.get()))
    w.start()
    time.sleep(0.15)
    assert not wynik
    k.put(42)
    w.join(timeout=2)
    assert wynik == [42]


def test_czekanie_nie_zuzywa_cpu():
    k = OgraniczonaKolejka(1)
    start_cpu = time.process_time()
    w = threading.Thread(target=lambda: k.get(timeout=5))
    w.start()
    time.sleep(0.5)
    k.put(1)
    w.join(timeout=2)
    zuzyte = time.process_time() - start_cpu
    assert zuzyte < 0.25, f"czekający wątek zużył {zuzyte:.2f} s CPU: aktywne czekanie zamiast Condition.wait"


def test_none_jako_element():
    k = OgraniczonaKolejka(2)
    k.put(None)
    assert len(k) == 1
    assert k.get(timeout=1) is None


@pytest.mark.parametrize("p", [0, -1])
def test_walidacja(p):
    with pytest.raises(ValueError):
        OgraniczonaKolejka(p)
