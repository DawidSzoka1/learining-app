"""Testy ukryte: porównanie z prawdziwym unittest.mock.Mock na losowych scenariuszach oraz przypadki brzegowe."""
import random
from unittest.mock import Mock, call

import pytest

from rozwiazanie import Szpieg


def _wynik(f, *a, **k):
    try:
        return ("ok", f(*a, **k))
    except BaseException as e:  # noqa: BLE001
        return ("wyjatek", type(e))


def test_losowo_tak_jak_mock():
    rng = random.Random(3032)
    for _ in range(300):
        rodzaj = rng.choice(["none", "lista", "funkcja", "wyjatek", "instancja"])
        if rodzaj == "none":
            se = None
        elif rodzaj == "lista":
            se = [rng.choice([1, "a", None, KeyError, ValueError("v")]) for _ in range(rng.randint(0, 5))]
        elif rodzaj == "funkcja":
            se = lambda *a, **k: (len(a), sorted(k))  # noqa: E731
        elif rodzaj == "wyjatek":
            se = rng.choice([OSError, KeyError, RuntimeError])
        else:
            se = ValueError("zle")
        rv = rng.choice([0, "rv", None])
        moj, wzor = Szpieg(return_value=rv, side_effect=se), Mock(return_value=rv, side_effect=se)
        wywolania = []
        for _ in range(rng.randint(0, 7)):
            a = tuple(rng.randint(0, 3) for _ in range(rng.randint(0, 2)))
            k = {rng.choice("xyz"): rng.randint(0, 3) for _ in range(rng.randint(0, 2))}
            assert _wynik(moj, *a, **k) == _wynik(wzor, *a, **k), (rodzaj, se)
            wywolania.append((a, k))
        assert moj.liczba_wywolan == wzor.call_count
        assert moj.wywolania == wywolania
        assert wzor.call_args_list == [call(*a, **k) for a, k in wywolania]


def test_zapisuje_przed_wyjatkiem():
    s = Szpieg(side_effect=ConnectionError)
    for i in range(3):
        with pytest.raises(ConnectionError):
            s(i)
    assert s.wywolania == [((0,), {}), ((1,), {}), ((2,), {})]


def test_kopia_kwargs():
    s = Szpieg()
    d = {"a": 1}
    s(**d)
    d["a"] = 2
    assert s.wywolania == [((), {"a": 1})]


def test_iterator_tworzony_raz_i_generator():
    s = Szpieg(side_effect=(x * x for x in range(3)))
    assert [s(), s(), s()] == [0, 1, 4]
    with pytest.raises(StopIteration):
        s()
    s2 = Szpieg(side_effect=[1, 2])
    assert s2() == 1 and s2() == 2


def test_nowy_side_effect_zaczyna_od_poczatku():
    s = Szpieg(side_effect=[1, 2, 3])
    assert s() == 1
    s.side_effect = [10, 20]
    assert s() == 10
    s.side_effect = None
    s.return_value = "rv"
    assert s() == "rv"


def test_funkcja_dostaje_argumenty():
    s = Szpieg(side_effect=lambda a, b=0: a - b)
    assert s(10, b=3) == 7
    s.sprawdz_raz(10, b=3)


def test_klasa_jako_side_effect_to_nie_zwykle_wywolanie():
    # klasa wyjątku jest wywoływalna, ale ma zostać RZUCONA, a nie utworzona i zwrócona
    s = Szpieg(side_effect=KeyError)
    with pytest.raises(KeyError):
        s()


def test_sprawdz_ostatnie_rozroznia_pozycyjne_i_nazwane():
    s = Szpieg()
    s(1, b=2)
    with pytest.raises(AssertionError):
        s.sprawdz_ostatnie(1, 2)
    with pytest.raises(AssertionError):
        s.sprawdz_ostatnie(a=1, b=2)
    s.sprawdz_ostatnie(1, b=2)


def test_brak_wywolan():
    s = Szpieg()
    with pytest.raises(AssertionError):
        s.sprawdz_ostatnie()
    assert s.liczba_wywolan == 0


def test_resetuj():
    s = Szpieg(return_value=5, side_effect=None)
    s(1)
    s(2)
    s.resetuj()
    assert s.liczba_wywolan == 0 and s.wywolania == []
    assert s() == 5
    s.sprawdz_raz()


def test_liczba_wywolan_tylko_do_odczytu():
    s = Szpieg()
    with pytest.raises(AttributeError):
        s.liczba_wywolan = 10
