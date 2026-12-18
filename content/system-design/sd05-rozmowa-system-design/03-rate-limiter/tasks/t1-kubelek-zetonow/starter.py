"""Rate limiter (token bucket). Treść: TRESC.md. Testy: learn task test <id>."""


class Limiter:
    def __init__(self, pojemnosc, tempo):
        """pojemnosc: maksymalna liczba żetonów w kubełku; tempo: ile żetonów przybywa na sekundę."""
        raise NotImplementedError

    def pozwol(self, klient, teraz):
        """Zwróć True i zużyj żeton, jeśli klient ma co najmniej 1 żeton w chwili `teraz`; inaczej False."""
        raise NotImplementedError
