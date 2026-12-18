"""Testy ukryte: porównanie z BFS po napisach, wydajność O(n · m) i pamięć O(min(n, m))."""
import random
from collections import deque

from rozwiazanie import odleglosc
from testhelpers import szczyt_pamieci, w_czasie

ALFABET = "ab"


def wzor(a, b):
    # BFS po grafie napisów: sąsiad to napis po jednej operacji. Pierwsze dojście do b daje odległość.
    # Napisy dłuższe niż oba wejścia nigdy nie są potrzebne na najkrótszej drodze.
    limit = max(len(a), len(b))
    odl = {a: 0}
    kolejka = deque([a])
    while kolejka:
        s = kolejka.popleft()
        if s == b:
            return odl[s]
        sasiedzi = set()
        for i in range(len(s) + 1):
            for z in ALFABET:
                if len(s) < limit:
                    sasiedzi.add(s[:i] + z + s[i:])
                if i < len(s):
                    sasiedzi.add(s[:i] + z + s[i + 1 :])
            if i < len(s):
                sasiedzi.add(s[:i] + s[i + 1 :])
        for t in sasiedzi:
            if t not in odl:
                odl[t] = odl[s] + 1
                kolejka.append(t)
    raise AssertionError("nieosiągalne")


def test_losowe():
    rng = random.Random(1309)
    for _ in range(150):
        a = "".join(rng.choice(ALFABET) for _ in range(rng.randint(0, 6)))
        b = "".join(rng.choice(ALFABET) for _ in range(rng.randint(0, 6)))
        assert odleglosc(a, b) == wzor(a, b), (a, b)


def test_wlasnosci():
    rng = random.Random(1310)
    for _ in range(200):
        a = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 15)))
        b = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 15)))
        d = odleglosc(a, b)
        assert d == odleglosc(b, a), (a, b)
        assert abs(len(a) - len(b)) <= d <= max(len(a), len(b)), (a, b)
        assert (d == 0) == (a == b), (a, b)


def test_znane_wartosci():
    assert odleglosc("kitten", "sitting") == 3
    assert odleglosc("sunday", "saturday") == 3
    assert odleglosc("a" * 30, "") == 30
    assert odleglosc("abc" * 10, "abc" * 10) == 0
    assert odleglosc("abcdef", "azced") == 3


def test_wydajnosc_czas():
    rng = random.Random(1311)
    a = "".join(rng.choice("abcdefgh") for _ in range(700))
    b = "".join(rng.choice("abcdefgh") for _ in range(700))
    wynik = w_czasie(lambda: odleglosc(a, b), 3.0, "wymagane O(n · m)")
    assert 300 < wynik <= 700


def test_wydajnosc_pamiec():
    # Jeden napis długi, drugi krótki: pamięć ma zależeć od krótszego, w obu kolejnościach argumentów.
    rng = random.Random(1312)
    dlugi = "".join(rng.choice("abcd") for _ in range(30_000))
    krotki = "".join(rng.choice("abcd") for _ in range(12))
    for a, b in ((dlugi, krotki), (krotki, dlugi)):
        wynik, szczyt = szczyt_pamieci(lambda: odleglosc(a, b))
        assert 30_000 - 12 <= wynik <= 30_000
        assert szczyt < 100_000, (
            f"dodatkowa pamięć {szczyt} B: wymagane O(min(n, m)). Trzymaj jeden albo dwa wiersze tabeli, "
            "o długości krótszego napisu."
        )
