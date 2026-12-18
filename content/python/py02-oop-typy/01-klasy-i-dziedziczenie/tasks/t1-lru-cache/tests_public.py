"""Testy publiczne (te same, które widzisz w treści)."""
import pytest

from rozwiazanie import *  # noqa: F403


def test_przyklad_z_tresci():
    c = LRUCache(2)
    c.put("a", 1)
    c.put("b", 2)
    assert c.get("a") == 1
    c.put("c", 3)
    assert c.get("b") is None
    assert c.get("b", -1) == -1
    assert "a" in c
    assert "b" not in c
    assert len(c) == 2


def test_nadpisanie_nie_usuwa():
    c = LRUCache(2)
    c.put("a", 1)
    c.put("b", 2)
    c.put("a", 10)
    assert len(c) == 2
    assert c.get("a") == 10
    assert c.get("b") == 2


def test_zla_pojemnosc():
    with pytest.raises(ValueError):
        LRUCache(0)
