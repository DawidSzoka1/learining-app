"""Testy ukryte: porównanie z przeglądem wszystkich podzbiorów, wydajność O(n) i pamięć O(1)."""
import random

from rozwiazanie import najlepszy_zysk
from testhelpers import szczyt_pamieci, w_czasie


def wzor(zyski):
    # Każda maska bitowa to wybór slotów. Maska jest dozwolona, gdy nie ma dwóch sąsiednich jedynek.
    n = len(zyski)
    najlepszy = 0
    for maska in range(1 << n):
        if maska & (maska >> 1):
            continue
        najlepszy = max(najlepszy, sum(zyski[i] for i in range(n) if maska >> i & 1))
    return najlepszy


def test_losowe():
    rng = random.Random(1302)
    for _ in range(500):
        zyski = [rng.randint(0, 20) for _ in range(rng.randint(0, 12))]
        kopia = list(zyski)
        assert najlepszy_zysk(zyski) == wzor(zyski), zyski
        assert zyski == kopia, "lista wejściowa została zmieniona"


def test_nie_co_drugi():
    assert najlepszy_zysk([10, 1, 1, 10, 1, 1, 10]) == 30
    assert najlepszy_zysk([1, 100, 1, 1, 100, 1]) == 200
    assert najlepszy_zysk([6, 6, 6, 6]) == 12


def test_wydajnosc_czas():
    # Rozmiar, na którym rekurencja bez zapamiętywania robi kilkanaście milionów wywołań.
    rng = random.Random(1303)
    sredni = [rng.randint(1, 100) for _ in range(37)]
    w_czasie(lambda: najlepszy_zysk(sredni), 1.0, "rekurencja bez zapamiętywania jest wykładnicza")
    duzy = [rng.randint(0, 1000) for _ in range(300_000)]
    w_czasie(lambda: najlepszy_zysk(duzy), 2.0, "wymagane O(n)")


def test_wydajnosc_pamiec():
    rng = random.Random(1304)
    zyski = [rng.randint(0, 1000) for _ in range(100_000)]
    _, szczyt = szczyt_pamieci(lambda: najlepszy_zysk(zyski))
    assert szczyt < 20_000, f"dodatkowa pamięć {szczyt} B: wymagane O(1), wystarczą dwie zmienne zamiast listy dp"
