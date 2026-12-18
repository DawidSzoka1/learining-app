"""Testy ukryte: losowe listy z pętlą i bez, lista bez zmian, pamięć O(1)."""
import random

from pomocnicze import z_listy
from rozwiazanie import ma_petle
from testhelpers import szczyt_pamieci


def zbuduj(wartosci, indeks):
    """Lista węzłów; jeśli indeks nie jest None, ostatni węzeł wskazuje na węzeł o tym indeksie."""
    glowa = z_listy(wartosci)
    wezly = []
    w = glowa
    while w is not None:
        wezly.append(w)
        w = w.nastepny
    if indeks is not None:
        wezly[-1].nastepny = wezly[indeks]
    return glowa, wezly


def stan(wezly):
    return [(id(w), w.wartosc, id(w.nastepny), sorted(vars(w))) for w in wezly]


def test_losowe():
    rng = random.Random(84)
    for _ in range(3000):
        wartosci = [rng.randint(0, 2) for _ in range(rng.randint(0, 12))]
        indeks = rng.randrange(len(wartosci)) if wartosci and rng.random() < 0.5 else None
        glowa, wezly = zbuduj(wartosci, indeks)
        przed = stan(wezly)
        assert ma_petle(glowa) is (indeks is not None), (wartosci, indeks)
        assert stan(wezly) == przed, "lista została zmieniona (przepięte węzły, inne wartości albo nowe pola)"


def test_dlugie():
    n = 100_000
    glowa, _ = zbuduj([1] * n, None)
    assert ma_petle(glowa) is False
    glowa, _ = zbuduj(list(range(n)), n // 2)
    assert ma_petle(glowa) is True
    glowa, _ = zbuduj(list(range(n)), n - 1)  # ostatni wskazuje sam na siebie
    assert ma_petle(glowa) is True


def test_wydajnosc_pamiec():
    n = 100_000
    z_petla, _ = zbuduj(list(range(n)), 10)
    bez_petli, _ = zbuduj(list(range(n)), None)
    wynik, szczyt = szczyt_pamieci(lambda: ma_petle(z_petla))
    assert wynik is True
    assert szczyt < 50_000, f"dodatkowa pamięć {szczyt} B: cel to O(1) (bez zbioru odwiedzonych węzłów)"
    wynik, szczyt = szczyt_pamieci(lambda: ma_petle(bez_petli))
    assert wynik is False
    assert szczyt < 50_000, f"dodatkowa pamięć {szczyt} B: cel to O(1) (bez zbioru odwiedzonych węzłów)"
