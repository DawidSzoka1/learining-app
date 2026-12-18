"""Testy publiczne (te same, które widzisz w treści)."""
import itertools

import pytest

from rozwiazanie import *  # noqa: F403


def test_przyklady():
    assert list(okna([1, 2, 3, 4], 2)) == [(1, 2), (2, 3), (3, 4)]
    assert list(okna("abcd", 3)) == [("a", "b", "c"), ("b", "c", "d")]
    assert list(okna([1, 2], 3)) == []


def test_strumien_bez_konca():
    g = okna(itertools.count(1), 3)
    assert next(g) == (1, 2, 3)
    assert next(g) == (2, 3, 4)


def test_zle_n():
    with pytest.raises(ValueError):
        list(okna([1, 2, 3], 0))
