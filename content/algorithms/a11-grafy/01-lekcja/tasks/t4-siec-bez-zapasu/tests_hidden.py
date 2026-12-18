"""Testy ukryte: porównanie z definicją (spójność i usuwanie każdego połączenia po kolei)."""
import random

from rozwiazanie import siec_bez_zapasu

import sys

# Drzewa/grafy w testach mają do ~700 poziomów; zapas dla rekurencji z generatorami (np. any(f(x) for ...)).
sys.setrecursionlimit(10_000)


def spojna(n, polaczenia):
    rodzic = list(range(n))

    def znajdz(x):
        while rodzic[x] != x:
            x = rodzic[x]
        return x

    for a, b in polaczenia:
        rodzic[znajdz(a)] = znajdz(b)
    return len({znajdz(x) for x in range(n)}) == 1


def wzor(n, polaczenia):
    # Wprost z treści: sieć spójna, a po usunięciu dowolnego połączenia już nie.
    if not spojna(n, polaczenia):
        return False
    return all(not spojna(n, polaczenia[:i] + polaczenia[i + 1 :]) for i in range(len(polaczenia)))


def losowa_siec(rng, n):
    wszystkie = [(a, b) for a in range(n) for b in range(a + 1, n)]
    if rng.random() < 0.5:
        # Losowe drzewo, czasem z jednym połączeniem więcej albo mniej.
        polaczenia = [(rng.randrange(i), i) for i in range(1, n)]
        zmiana = rng.random()
        if zmiana < 0.25 and polaczenia:
            polaczenia.pop(rng.randrange(len(polaczenia)))
        elif zmiana < 0.5:
            wolne = [p for p in wszystkie if p not in polaczenia]
            if wolne:
                polaczenia.append(rng.choice(wolne))
    else:
        polaczenia = rng.sample(wszystkie, rng.randint(0, len(wszystkie)))
    polaczenia = [(b, a) if rng.random() < 0.5 else (a, b) for a, b in polaczenia]
    rng.shuffle(polaczenia)
    return polaczenia


def test_losowe():
    rng = random.Random(116)
    prawdziwych = 0
    for _ in range(1000):
        n = rng.randint(1, 7)
        polaczenia = losowa_siec(rng, n)
        kopia = list(polaczenia)
        oczekiwane = wzor(n, polaczenia)
        prawdziwych += oczekiwane
        assert siec_bez_zapasu(n, polaczenia) is oczekiwane, (n, polaczenia)
        assert polaczenia == kopia, "lista połączeń została zmieniona"
    assert 150 < prawdziwych < 850


def test_dobra_liczba_polaczen_to_za_malo():
    # n - 1 połączeń, ale jest cykl i jeden serwer odcięty.
    assert siec_bez_zapasu(4, [(0, 1), (1, 2), (2, 0)]) is False
    assert siec_bez_zapasu(5, [(1, 2), (2, 3), (3, 1), (0, 4)]) is False
    # Serwer 0 nie ma połączeń, reszta to poprawne drzewo.
    assert siec_bez_zapasu(4, [(1, 2), (2, 3), (1, 3)]) is False
    assert siec_bez_zapasu(2, [(1, 0)]) is True


def test_duza_siec():
    rng = random.Random(117)
    n = 50_000
    polaczenia = [(rng.randrange(i), i) for i in range(1, n)]
    assert siec_bez_zapasu(n, polaczenia) is True
    # Serwer n - 1 jest liściem: odcinamy go i w zamian dodajemy połączenie, które zamyka cykl.
    polaczenia.pop()
    istniejace = set(polaczenia)
    nowe = next((a, b) for a in range(n) for b in range(a + 1, n - 1) if (a, b) not in istniejace)
    polaczenia.append(nowe)
    assert siec_bez_zapasu(n, polaczenia) is False
