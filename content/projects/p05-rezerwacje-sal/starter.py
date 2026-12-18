"""Rezerwacje sal. Treść: TRESC.md. Testy: learn task test p05-rezerwacje-sal.

Spotkanie to para (start, koniec) oznaczająca przedział półotwarty [start, koniec).
"""


def minimalna_liczba_sal(spotkania):
    """Zwróć najmniejszą liczbę sal, w których zmieszczą się wszystkie spotkania."""
    raise NotImplementedError


def przydziel_sale(spotkania):
    """Zwróć listę numerów sal (dla każdego spotkania w kolejności wejścia) według reguły z treści."""
    raise NotImplementedError


def wolne_okna(spotkania, od, do, min_dlugosc):
    """Zwróć posortowaną listę maksymalnych wolnych przedziałów (a, b) w [od, do) o długości >= min_dlugosc."""
    raise NotImplementedError


class Kalendarz:
    """Rezerwacje jednej sali."""

    def __init__(self):
        raise NotImplementedError

    def rezerwuj(self, start, koniec):
        """Zarezerwuj [start, koniec), jeśli nie koliduje z żadną rezerwacją. Zwróć True/False."""
        raise NotImplementedError

    def anuluj(self, start):
        """Anuluj rezerwację zaczynającą się w start. Zwróć True, jeśli była."""
        raise NotImplementedError

    def ile_kolizji(self, od, do):
        """Zwróć liczbę rezerwacji, które mają wspólną część z [od, do)."""
        raise NotImplementedError
