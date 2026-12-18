"""Testy ukryte: porównanie z BFS po polach, wydajność O(n) i pamięć O(1)."""
import random
from collections import deque

from rozwiazanie import najmniej_skokow
from testhelpers import szczyt_pamieci, w_czasie


def wzor(skoki):
    n = len(skoki)
    odl = {0: 0}
    kolejka = deque([0])
    while kolejka:
        i = kolejka.popleft()
        for j in range(i + 1, min(n, i + skoki[i] + 1)):
            if j not in odl:
                odl[j] = odl[i] + 1
                kolejka.append(j)
    return odl.get(n - 1)


def losowe_osiagalne(rng, n):
    # Losuje listę, w której z każdego pola poza ostatnim da się zrobić skok o co najmniej 1.
    return [rng.randint(1, 5) for _ in range(n - 1)] + [rng.randint(0, 5)]


def test_losowe():
    rng = random.Random(1509)
    for _ in range(1500):
        skoki = losowe_osiagalne(rng, rng.randint(1, 20))
        kopia = list(skoki)
        assert najmniej_skokow(skoki) == wzor(skoki), skoki
        assert skoki == kopia, "lista wejściowa została zmieniona"


def test_zera_po_drodze():
    rng = random.Random(1510)
    sprawdzone = 0
    while sprawdzone < 500:
        skoki = [rng.choice([0, 1, 2, 3, 4]) for _ in range(rng.randint(1, 15))]
        if wzor(skoki) is None:
            continue
        assert najmniej_skokow(skoki) == wzor(skoki), skoki
        sprawdzone += 1


def test_wydajnosc_czas():
    # Długie skoki z każdego pola: DP po wszystkich parach pól wykonuje około n² / 2 kroków.
    n = 20_000
    dalekie = [n] * n
    dalekie[0] = 1
    assert w_czasie(lambda: najmniej_skokow(dalekie), 0.5, "wymagane O(n)") == 2
    rng = random.Random(1511)
    duze = losowe_osiagalne(rng, 1_000_000)
    wynik = w_czasie(lambda: najmniej_skokow(duze), 2.0, "wymagane O(n)")
    assert 200_000 < wynik < 1_000_000


def test_wydajnosc_pamiec():
    skoki = [1] * 300_000
    wynik, szczyt = szczyt_pamieci(lambda: najmniej_skokow(skoki))
    assert wynik == 299_999
    assert szczyt < 20_000, f"dodatkowa pamięć {szczyt} B: wymagane O(1), wystarczą trzy liczby"
