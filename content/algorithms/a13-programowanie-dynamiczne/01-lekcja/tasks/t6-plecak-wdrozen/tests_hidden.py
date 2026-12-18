"""Testy ukryte: porównanie z przeglądem wszystkich podzbiorów, wydajność O(n · pojemnosc), pamięć O(pojemnosc)."""
import random

from rozwiazanie import max_wartosc
from testhelpers import szczyt_pamieci, w_czasie


def wzor(czasy, wartosci, pojemnosc):
    n = len(czasy)
    najlepsza = 0
    for maska in range(1 << n):
        czas = sum(czasy[i] for i in range(n) if maska >> i & 1)
        if czas <= pojemnosc:
            najlepsza = max(najlepsza, sum(wartosci[i] for i in range(n) if maska >> i & 1))
    return najlepsza


def test_losowe():
    rng = random.Random(1313)
    for _ in range(400):
        n = rng.randint(0, 10)
        czasy = [rng.randint(1, 9) for _ in range(n)]
        wartosci = [rng.randint(0, 20) for _ in range(n)]
        pojemnosc = rng.randint(0, 30)
        kc, kw = list(czasy), list(wartosci)
        assert max_wartosc(czasy, wartosci, pojemnosc) == wzor(czasy, wartosci, pojemnosc), (czasy, wartosci, pojemnosc)
        assert (czasy, wartosci) == (kc, kw), "listy wejściowe zostały zmienione"


def test_kazda_zmiana_najwyzej_raz():
    # Jedna świetna zmiana nie może zostać policzona kilka razy.
    assert max_wartosc([2], [10], 9) == 10
    assert max_wartosc([2, 3], [10, 1], 9) == 11
    assert max_wartosc([1, 1, 1], [5, 5, 5], 10) == 15


def test_wydajnosc_czas():
    rng = random.Random(1314)
    # Rozmiar, na którym przegląd wszystkich podzbiorów (2^n) trwa wiele sekund.
    czasy = [rng.randint(1, 5) for _ in range(25)]
    wartosci = [rng.randint(1, 50) for _ in range(25)]
    w_czasie(lambda: max_wartosc(czasy, wartosci, 1000), 1.0, "przegląd wszystkich podzbiorów jest wykładniczy")
    czasy = [rng.randint(1, 60) for _ in range(150)]
    wartosci = [rng.randint(1, 1000) for _ in range(150)]
    w_czasie(lambda: max_wartosc(czasy, wartosci, 4000), 3.0, "wymagane O(n · pojemnosc)")


def test_wydajnosc_pamiec():
    rng = random.Random(1315)
    czasy = [rng.randint(1, 60) for _ in range(120)]
    wartosci = [rng.randint(1, 1000) for _ in range(120)]
    _, szczyt = szczyt_pamieci(lambda: max_wartosc(czasy, wartosci, 3000))
    assert szczyt < 600_000, (
        f"dodatkowa pamięć {szczyt} B: wymagane O(pojemnosc). Pełna tabela n × pojemnosc jest za duża, "
        "wystarczy jeden wiersz."
    )
