"""Testy publiczne (te same, które widzisz w treści)."""
import threading
import time

import pytest

from rozwiazanie import *  # noqa: F403


def test_fifo_i_timeout():
    k = OgraniczonaKolejka(2)
    k.put(1)
    k.put(2)
    assert len(k) == 2
    with pytest.raises(TimeoutError):
        k.put(3, timeout=0.1)
    assert k.get() == 1
    assert k.get() == 2
    with pytest.raises(TimeoutError):
        k.get(timeout=0.1)


def test_put_czeka_na_miejsce():
    k = OgraniczonaKolejka(1)
    k.put("a")
    zrobione = threading.Event()

    def producent():
        k.put("b")
        zrobione.set()

    w = threading.Thread(target=producent)
    w.start()
    time.sleep(0.2)
    assert not zrobione.is_set(), "put na pełnej kolejce nie może wrócić od razu"
    assert k.get() == "a"
    w.join(timeout=2)
    assert zrobione.is_set()
    assert k.get() == "b"


def test_zla_pojemnosc():
    with pytest.raises(ValueError):
        OgraniczonaKolejka(0)
