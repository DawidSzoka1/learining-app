"""Testy ukryte: porównanie z symulacją z każdego startu, wydajność O(n) i pamięć O(1)."""
import random

from rozwiazanie import start_trasy
from testhelpers import szczyt_pamieci, w_czasie


def wzor(energia, koszt):
    n = len(energia)
    for start in range(n):
        bateria = 0
        ok = True
        for krok in range(n):
            i = (start + krok) % n
            bateria += energia[i]
            bateria -= koszt[i]
            if bateria < 0:
                ok = False
                break
        if ok:
            return start
    return -1


def test_losowe():
    rng = random.Random(1512)
    for _ in range(1500):
        n = rng.randint(1, 10)
        energia = [rng.randint(0, 6) for _ in range(n)]
        koszt = [rng.randint(0, 6) for _ in range(n)]
        kopie = (list(energia), list(koszt))
        assert start_trasy(energia, koszt) == wzor(energia, koszt), (energia, koszt)
        assert (energia, koszt) == kopie, "listy wejściowe zostały zmienione"


def test_dokladnie_na_styk():
    assert start_trasy([0, 0, 0], [0, 0, 0]) == 0
    assert start_trasy([1, 0, 2], [1, 1, 1]) == 2
    assert start_trasy([0, 0, 3], [1, 1, 1]) == 2
    assert start_trasy([4, 0, 0], [1, 1, 1]) == 0


def test_wydajnosc_czas():
    # Każdy start przed ostatnią ładowarką przejeżdża prawie całe okrążenie i odpada dopiero
    # na przedostatnim odcinku, więc symulacja z każdego startu robi około n² / 2 kroków.
    n = 12_000
    energia = [1] * n
    koszt = [1] * n
    koszt[n - 2] = 2
    energia[n - 1] = 2
    assert w_czasie(lambda: start_trasy(energia, koszt), 0.5, "wymagane O(n)") == n - 1
    rng = random.Random(1513)
    duze_e = [rng.randint(0, 100) for _ in range(1_000_000)]
    duze_k = [rng.randint(0, 100) for _ in range(1_000_000)]
    w_czasie(lambda: start_trasy(duze_e, duze_k), 2.0, "wymagane O(n)")


def test_wydajnosc_pamiec():
    energia = [2] * 200_000
    koszt = [2] * 200_000
    wynik, szczyt = szczyt_pamieci(lambda: start_trasy(energia, koszt))
    assert wynik == 0
    assert szczyt < 20_000, f"dodatkowa pamięć {szczyt} B: wymagane O(1)"
