"""Testy publiczne (te same, które widzisz w treści)."""
import pytest

from rozwiazanie import *  # noqa: F403


def test_koduj():
    assert koduj(0) == "0"
    assert koduj(61) == "Z"
    assert koduj(62) == "10"
    assert koduj(125) == "21"
    assert koduj(1000000) == "4c92"


def test_dekoduj():
    assert dekoduj("4c92") == 1000000
    assert dekoduj("00a") == 10
    assert dekoduj("Z") == 61


def test_bledy():
    with pytest.raises(ValueError):
        koduj(-1)
    with pytest.raises(ValueError):
        dekoduj("")
    with pytest.raises(ValueError):
        dekoduj("ab-c")
