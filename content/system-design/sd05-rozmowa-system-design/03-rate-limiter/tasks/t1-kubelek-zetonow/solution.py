"""Rozwiązanie wzorcowe: rate limiter typu token bucket dla wielu klientów."""


class Limiter:
    # Idea: dla każdego klienta pamiętamy (liczba żetonów, czas ostatniej aktualizacji).
    # Żetonów nie dosypujemy w tle: przy każdym zapytaniu doliczamy tyle, ile przybyło od ostatniego razu.
    # Czas O(1) na zapytanie, pamięć O(liczba klientów).
    def __init__(self, pojemnosc, tempo):
        self.pojemnosc = pojemnosc
        self.tempo = tempo
        self.stan = {}

    def pozwol(self, klient, teraz):
        zetony, ostatnio = self.stan.get(klient, (self.pojemnosc, teraz))
        zetony = min(self.pojemnosc, zetony + (teraz - ostatnio) * self.tempo)
        if zetony >= 1:
            self.stan[klient] = (zetony - 1, teraz)
            return True
        self.stan[klient] = (zetony, teraz)
        return False
