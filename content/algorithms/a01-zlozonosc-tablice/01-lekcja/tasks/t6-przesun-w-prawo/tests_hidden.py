"""Testy ukryte: losowe porównanie, zmiana w miejscu, pamięć O(1) i czas O(n)."""
import random

from rozwiazanie import przesun_w_prawo
from testhelpers import szczyt_pamieci, w_czasie


def test_losowe():
    rng = random.Random(8)
    for _ in range(500):
        n = rng.randint(0, 10)
        k = rng.randint(0, 25)
        lista = list(range(n))
        oczekiwane = lista[-(k % n):] + lista[:-(k % n)] if n and k % n else list(lista)
        assert przesun_w_prawo(lista, k) is None
        assert lista == oczekiwane, (n, k)


def test_pamiec_o1():
    # Kopia listy 200 000 elementów to ok. 1,6 MB; rozwiązanie w miejscu zużywa najwyżej kilkaset bajtów.
    lista = list(range(200_000))
    _, szczyt = szczyt_pamieci(lambda: przesun_w_prawo(lista, 12_345))
    assert lista[:2] == [200_000 - 12_345, 200_000 - 12_344]
    assert szczyt < 100_000, f"dodatkowa pamięć {szczyt} B: wymagane O(1), bez drugiej listy i wycinków"


def test_wydajnosc():
    lista = list(range(1_000_000))
    w_czasie(lambda: przesun_w_prawo(lista, 333_333), 2.0, "wymagane O(n)")
    assert lista[0] == 1_000_000 - 333_333
