"""Testy publiczne (te same, które widzisz w treści)."""
import pytest

from rozwiazanie import *  # noqa: F403


def sztuczny_zegar(*wskazania):
    """Zwraca funkcję, która przy kolejnych wywołaniach oddaje kolejne wskazania."""
    it = iter(wskazania)
    return lambda: next(it)


def test_mierzy_czas():
    s = Stoper(zegar=sztuczny_zegar(100.0, 102.5))
    assert s.czas is None
    with s as wynik:
        assert wynik is s
        assert s.czas is None
    assert s.czas == pytest.approx(2.5)


def test_slownik_pomiarow():
    pomiary = {}
    with Stoper("import", pomiary, zegar=sztuczny_zegar(0.0, 1.5)):
        pass
    with Stoper("import", pomiary, zegar=sztuczny_zegar(10.0, 12.0)):
        pass
    assert pomiary == {"import": [pytest.approx(1.5), pytest.approx(2.0)]}


def test_wyjatek_leci_dalej_a_czas_jest_zmierzony():
    s = Stoper(zegar=sztuczny_zegar(1.0, 4.0))
    with pytest.raises(ZeroDivisionError):
        with s:
            1 / 0
    assert s.czas == pytest.approx(3.0)
