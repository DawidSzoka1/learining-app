"""Testy publiczne (te same, które widzisz w treści)."""
import threading
import time

import pytest

from rozwiazanie import *  # noqa: F403


def test_wyniki_i_bledy():
    def pobierz(adres):
        if adres == "b":
            raise TimeoutError("za długo")
        return adres.upper()

    wyniki, bledy = pobierz_wszystkie(["a", "b", "c"], pobierz, max_rownolegle=2)
    assert wyniki == {"a": "A", "c": "C"}
    assert list(bledy) == ["b"] and isinstance(bledy["b"], TimeoutError)


def test_wspolbieznie_i_z_limitem():
    lock = threading.Lock()
    teraz, szczyt = [0], [0]

    def pobierz(adres):
        with lock:
            teraz[0] += 1
            szczyt[0] = max(szczyt[0], teraz[0])
        time.sleep(0.1)
        with lock:
            teraz[0] -= 1
        return adres

    start = time.perf_counter()
    wyniki, bledy = pobierz_wszystkie([str(i) for i in range(20)], pobierz, max_rownolegle=10)
    czas = time.perf_counter() - start
    assert len(wyniki) == 20 and not bledy
    assert szczyt[0] <= 10, f"naraz trwało {szczyt[0]} wywołań"
    assert czas < 1.0, f"{czas:.2f} s: wywołania nie są współbieżne"


def test_zly_limit():
    with pytest.raises(ValueError):
        pobierz_wszystkie(["a"], lambda a: a, max_rownolegle=0)
