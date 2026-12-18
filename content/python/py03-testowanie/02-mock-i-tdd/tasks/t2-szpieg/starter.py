"""Własny szpieg (mały odpowiednik Mock). Treść: README.md. Testy: learn task test <id>."""


class Szpieg:
    def __init__(self, return_value=None, side_effect=None):
        raise NotImplementedError

    def __call__(self, *args, **kwargs):
        raise NotImplementedError

    @property
    def liczba_wywolan(self):
        raise NotImplementedError

    def sprawdz_ostatnie(self, *args, **kwargs):
        raise NotImplementedError

    def sprawdz_raz(self, *args, **kwargs):
        raise NotImplementedError

    def resetuj(self):
        raise NotImplementedError
