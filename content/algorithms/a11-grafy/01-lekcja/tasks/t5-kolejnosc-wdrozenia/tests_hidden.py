"""Testy ukryte: sprawdzenie poprawności kolejności, wykrywanie cyklu przez przegląd, wydajność O(V + E)."""
import random

from rozwiazanie import kolejnosc_wdrozenia

import sys

# Drzewa/grafy w testach mają do ~700 poziomów; zapas dla rekurencji z generatorami (np. any(f(x) for ...)).
sys.setrecursionlimit(10_000)
from testhelpers import w_czasie


def poprawna(zaleznosci, wynik):
    if len(wynik) != len(zaleznosci) or set(wynik) != set(zaleznosci):
        return False
    pozycja = {u: i for i, u in enumerate(wynik)}
    return all(pozycja[w] < pozycja[u] for u, lista in zaleznosci.items() for w in lista)


def da_sie(zaleznosci):
    # Powtarzaj: zdejmij wszystkie usługi, których zależności są już wdrożone. Brak postępu = cykl.
    wdrozone = set()
    while len(wdrozone) < len(zaleznosci):
        gotowe = [u for u, lista in zaleznosci.items() if u not in wdrozone and all(w in wdrozone for w in lista)]
        if not gotowe:
            return False
        wdrozone.update(gotowe)
    return True


def losowe(rng):
    n = rng.randint(0, 8)
    nazwy = [f"s{i}" for i in range(n)]
    rng.shuffle(nazwy)
    zaleznosci = {}
    for i, u in enumerate(nazwy):
        # Zależności głównie od usług „wcześniejszych” (DAG), czasem dowolne (możliwy cykl).
        pula = nazwy if rng.random() < 0.15 else nazwy[:i]
        zaleznosci[u] = rng.sample(pula, rng.randint(0, min(3, len(pula))))
    klucze = list(zaleznosci)
    rng.shuffle(klucze)
    return {u: zaleznosci[u] for u in klucze}


def test_losowe():
    rng = random.Random(118)
    z_cyklem = 0
    for _ in range(1000):
        zaleznosci = losowe(rng)
        kopia = {u: list(v) for u, v in zaleznosci.items()}
        wynik = kolejnosc_wdrozenia(zaleznosci)
        if da_sie(zaleznosci):
            assert poprawna(zaleznosci, wynik), (zaleznosci, wynik)
        else:
            z_cyklem += 1
            assert wynik == [], (zaleznosci, wynik)
        assert zaleznosci == kopia, "słownik zależności został zmieniony"
    assert z_cyklem > 50


def test_cykl_w_jednej_czesci():
    zaleznosci = {"a": [], "b": ["a"], "c": ["b", "e"], "d": ["c"], "e": ["d"], "f": ["a"]}
    assert kolejnosc_wdrozenia(zaleznosci) == []
    zaleznosci = {"a": ["b"], "b": []}
    assert kolejnosc_wdrozenia(zaleznosci) == ["b", "a"]


def test_wydajnosc():
    # 200 000 usług w 400 warstwach po 500; każda zależy od 2 usług z wcześniejszych warstw. Do tego
    # łańcuch 600 usług, w którym każda czeka na poprzednią, a w słowniku stoją od końca. Przeglądanie
    # całego słownika w kółko w poszukiwaniu gotowej usługi to O(V · długość łańcucha).
    # Najdłuższa droga zależności ma 600 kroków, więc rekurencyjny DFS też się zmieści.
    rng = random.Random(119)
    warstwy = [[f"u{w}_{i}" for i in range(500)] for w in range(400)]
    zaleznosci = {}
    for w, warstwa in enumerate(warstwy):
        for u in warstwa:
            zaleznosci[u] = [rng.choice(warstwy[rng.randrange(w)]) for _ in range(2)] if w else []
    klucze = list(zaleznosci)
    rng.shuffle(klucze)
    lancuch = {f"c{i}": [f"c{i - 1}"] if i else [] for i in range(599, -1, -1)}
    zaleznosci = {**lancuch, **{u: zaleznosci[u] for u in klucze}}
    wynik = w_czasie(lambda: kolejnosc_wdrozenia(zaleznosci), 4.0, "wymagane O(V + E)")
    assert poprawna(zaleznosci, wynik)
    # Ta sama sieć z jednym cyklem na samym dole.
    zaleznosci[warstwy[0][0]] = [warstwy[399][0]]
    zaleznosci[warstwy[399][0]] = [warstwy[0][0]]
    assert w_czasie(lambda: kolejnosc_wdrozenia(zaleznosci), 4.0, "wymagane O(V + E)") == []
