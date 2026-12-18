"""Autouzupełnianie zapytań. Treść: TRESC.md. Testy: learn task test p03-autouzupelnianie."""


class Autouzupelnianie:
    def __init__(self):
        """Pusta wyszukiwarka: żadnej frazy."""
        raise NotImplementedError

    def dodaj(self, fraza, ile=1):
        """Zwiększ częstość frazy o ile (fraza mogła wcześniej nie istnieć)."""
        raise NotImplementedError

    def usun(self, fraza):
        """Usuń frazę całkowicie (jej częstość wraca do 0). Brak frazy: nic się nie dzieje."""
        raise NotImplementedError

    def podpowiedzi(self, prefiks):
        """Zwróć najwyżej 3 frazy zaczynające się od prefiksu: najczęstsze pierwsze, remis alfabetycznie."""
        raise NotImplementedError
