"""Testy ukryte: porównanie z przeglądem całej kolejki, remisy według kolejności dodania, wydajność."""
import random

from rozwiazanie import obsluz_kolejke
from testhelpers import w_czasie


def wzor(operacje):
    kolejka = []  # (priorytet, numer dodania, nazwa)
    wynik = []
    for nr, op in enumerate(operacje):
        if op[0] == "dodaj":
            kolejka.append((op[2], nr, op[1]))
        elif kolejka:
            najlepszy = min(range(len(kolejka)), key=lambda i: (kolejka[i][0], kolejka[i][1]))
            wynik.append(kolejka.pop(najlepszy)[2])
        else:
            wynik.append(None)
    return wynik


def test_losowe():
    rng = random.Random(104)
    for _ in range(800):
        operacje = []
        for _ in range(rng.randint(0, 15)):
            if rng.random() < 0.6:
                operacje.append(("dodaj", rng.choice("abcde"), rng.randint(0, 3)))
            else:
                operacje.append(("pobierz",))
        assert obsluz_kolejke(operacje) == wzor(operacje), operacje


def test_remis_nie_patrzy_na_nazwy():
    operacje = [("dodaj", n, 7) for n in ["zz", "aa", "mm", "bb"]] + [("pobierz",)] * 4
    assert obsluz_kolejke(operacje) == ["zz", "aa", "mm", "bb"]


def test_priorytety_ujemne_i_ulamkowe():
    operacje = [("dodaj", "a", 0.5), ("dodaj", "b", -1), ("dodaj", "c", 0), ("pobierz",), ("pobierz",),
                ("pobierz",), ("pobierz",)]
    assert obsluz_kolejke(operacje) == ["b", "c", "a", None]


def test_wydajnosc():
    # 500 000 dodań, potem 500 000 pobrań. Każde nowe zadanie jest mniej pilne od poprzednich, więc
    # wstawianie do posortowanej listy (insort) i zdejmowanie z jej początku przesuwa za każdym razem
    # prawie całą listę: O(n) na operację. Szukanie minimum przeglądem też jest O(n).
    rng = random.Random(105)
    n = 500_000
    priorytety = sorted(rng.randint(0, 10**9) for _ in range(n))
    operacje = [("dodaj", f"z{i}", p) for i, p in enumerate(priorytety)] + [("pobierz",)] * n
    wynik = w_czasie(lambda: obsluz_kolejke(operacje), 3.0, "wymagane O(log n) na operację")
    assert wynik == [f"z{i}" for i in range(n)]
