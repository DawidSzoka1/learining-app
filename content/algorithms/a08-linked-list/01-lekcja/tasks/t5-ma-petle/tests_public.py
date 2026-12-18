"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403
from pomocnicze import Wezel, do_listy, z_listy


def test_ma_petle():
    def z_petla(wartosci, indeks):
        """Zbuduj listę, której ostatni węzeł wskazuje z powrotem na węzeł o danym indeksie."""
        glowa = z_listy(wartosci)
        cel = glowa
        for _ in range(indeks):
            cel = cel.nastepny
        ostatni = glowa
        while ostatni.nastepny is not None:
            ostatni = ostatni.nastepny
        ostatni.nastepny = cel
        return glowa

    assert ma_petle(z_listy([1, 2, 3])) is False
    assert ma_petle(None) is False
    assert ma_petle(z_listy([1])) is False
    assert ma_petle(z_petla([1, 2, 3, 4], 1)) is True
    assert ma_petle(z_petla([1, 2, 3, 4], 0)) is True
    assert ma_petle(z_petla([1], 0)) is True
    assert ma_petle(z_petla([1, 2], 1)) is True
    assert ma_petle(z_listy([4, 4, 4, 4])) is False
