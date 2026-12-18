"""Testy publiczne (te same, które widzisz w treści)."""
import pytest

from rozwiazanie import *  # noqa: F403


def test_przyklad_z_tresci():
    czas = [0.0]
    ogr = Ogranicznik(limit=2, okno_s=10, zegar=lambda: czas[0])
    assert ogr.pozwol("ala") is True
    assert ogr.pozwol("ala") is True
    assert ogr.pozwol("ala") is False
    assert ogr.pozwol("ola") is True
    czas[0] = 10.0
    assert ogr.pozwol("ala") is True


def test_pozostalo():
    czas = [100.0]
    ogr = Ogranicznik(limit=3, okno_s=60, zegar=lambda: czas[0])
    assert ogr.pozostalo("k") == 3
    ogr.pozwol("k")
    czas[0] = 130.0
    ogr.pozwol("k")
    assert ogr.pozostalo("k") == 1
    czas[0] = 160.0
    assert ogr.pozostalo("k") == 2


def test_zle_parametry():
    with pytest.raises(ValueError):
        Ogranicznik(limit=0, okno_s=1)
    with pytest.raises(ValueError):
        Ogranicznik(limit=5, okno_s=0)
