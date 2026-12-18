"""Testy publiczne (te same, które widzisz w treści)."""
import pytest

from rozwiazanie import *  # noqa: F403


def test_sukces_zostawia_zmiany():
    konfig = {"porty": [80], "tryb": "prod"}
    with transakcja(konfig) as k:
        assert k is konfig
        k["tryb"] = "test"
        k["porty"].append(8080)
    assert konfig == {"porty": [80, 8080], "tryb": "test"}


def test_wyjatek_wycofuje_zmiany():
    konfig = {"porty": [80, 8080], "tryb": "test"}
    with pytest.raises(RuntimeError):
        with transakcja(konfig):
            konfig["tryb"] = "debug"
            konfig["porty"].append(9999)
            del konfig["porty"]
            raise RuntimeError("walidacja nie przeszła")
    assert konfig == {"porty": [80, 8080], "tryb": "test"}
