"""Testy ukryte: zmiana w miejscu, losowe porównanie, wydajność O(n)."""
import random

from rozwiazanie import usun_duplikaty
from testhelpers import w_czasie


def test_w_miejscu_ten_sam_obiekt():
    lista = [1, 1, 2]
    oryginal = lista
    k = usun_duplikaty(lista)
    assert lista is oryginal and lista[:k] == [1, 2]


def test_losowe():
    rng = random.Random(4)
    for _ in range(500):
        lista = sorted(rng.randint(-5, 5) for _ in range(rng.randint(0, 15)))
        oczekiwane = sorted(set(lista))
        k = usun_duplikaty(lista)
        assert k == len(oczekiwane) and lista[:k] == oczekiwane


def test_wydajnosc():
    # 300 000 elementów, każda wartość dwa razy. Usuwanie przez pop(i) przesuwa resztę listy: O(n²).
    lista = [i // 2 for i in range(300_000)]
    k = w_czasie(lambda: usun_duplikaty(lista), 1.5, "wymagane O(n)")
    assert k == 150_000 and lista[:5] == [0, 1, 2, 3, 4] and lista[k - 1] == 149_999
