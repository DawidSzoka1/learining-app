"""Testy ukryte: porównanie z niezależną symulacją na ułamkach, wielu klientów, pojemność, wydajność."""
import random
from fractions import Fraction

from rozwiazanie import Limiter
from testhelpers import w_czasie


class Wzor:
    """Niezależna, prosta wersja na dokładnych ułamkach."""

    def __init__(self, pojemnosc, tempo):
        self.poj = Fraction(pojemnosc)
        self.tempo = Fraction(tempo)
        self.kubelki = {}

    def pozwol(self, klient, teraz):
        teraz = Fraction(teraz)
        if klient not in self.kubelki:
            self.kubelki[klient] = [self.poj, teraz]
        k = self.kubelki[klient]
        k[0] = min(self.poj, k[0] + (teraz - k[1]) * self.tempo)
        k[1] = teraz
        if k[0] >= 1:
            k[0] -= 1
            return True
        return False


def test_losowe_z_wieloma_klientami():
    rng = random.Random(511)
    for _ in range(300):
        pojemnosc = rng.randint(1, 6)
        tempo = rng.choice([0.25, 0.5, 1, 2, 4])
        lim, wzor = Limiter(pojemnosc, tempo), Wzor(pojemnosc, tempo)
        teraz = rng.choice([0, 3, 100.5])
        historia = []
        for _ in range(60):
            # Czasy to wielokrotności 0,25 s, więc obliczenia na float są dokładne.
            teraz += rng.choice([0, 0, 0, 0.25, 0.5, 1, 3, 20])
            klient = rng.choice(["a", "b", "c"])
            historia.append((klient, teraz))
            assert lim.pozwol(klient, teraz) == wzor.pozwol(klient, teraz), (pojemnosc, tempo, historia)


def test_kubelek_nie_przekracza_pojemnosci():
    lim = Limiter(5, 10)
    assert lim.pozwol("k", 0) is True
    # Po bardzo długiej przerwie nadal najwyżej 5 zapytań naraz.
    assert [lim.pozwol("k", 1_000_000) for _ in range(7)] == [True] * 5 + [False] * 2


def test_odmowa_nie_zuzywa_zetonu():
    lim = Limiter(1, 0.5)
    assert lim.pozwol("k", 0) is True
    # Odmowy w chwilach 0,5, 1 i 1,5 nie mogą opóźnić odzyskania żetonu w chwili 2.
    assert [lim.pozwol("k", t) for t in [0.5, 1, 1.5]] == [False, False, False]
    assert lim.pozwol("k", 2) is True


def test_stale_tempo_przepuszcza_tyle_ile_trzeba():
    # 2 żetony na sekundę, zapytania co 0,25 s przez 100 s: po wyczerpaniu zapasu przechodzi co drugie.
    lim = Limiter(4, 2)
    wyniki = [lim.pozwol("k", i * 0.25) for i in range(400)]
    # 4 żetony zapasu + 2 na sekundę przez 99,75 s (ostatnie zapytanie jest w chwili 99,75).
    assert sum(wyniki) == 4 + int(99.75 * 2)


def test_wydajnosc():
    # 200 tys. zapytań od 2 tys. klientów: O(1) na zapytanie to ułamek sekundy.
    lim = Limiter(10, 5)
    rng = random.Random(512)
    zapytania = [(f"klient-{rng.randrange(2000)}", i * 0.25) for i in range(200_000)]
    wyniki = w_czasie(lambda: [lim.pozwol(k, t) for k, t in zapytania], 3.0, "wymagane O(1) na zapytanie")
    assert any(wyniki)
