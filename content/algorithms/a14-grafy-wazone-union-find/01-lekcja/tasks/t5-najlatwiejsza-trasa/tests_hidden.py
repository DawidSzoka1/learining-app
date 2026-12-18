"""Testy ukryte: porównanie z przeszukiwaniem „czy da się przy progu t”, wydajność O(P log P)."""
import random

from rozwiazanie import min_wysilek
from testhelpers import w_czasie


def da_sie(h, prog):
    w, k = len(h), len(h[0])
    widziane = {(0, 0)}
    stos = [(0, 0)]
    while stos:
        r, c = stos.pop()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < w and 0 <= nc < k and (nr, nc) not in widziane and abs(h[nr][nc] - h[r][c]) <= prog:
                widziane.add((nr, nc))
                stos.append((nr, nc))
    return (w - 1, k - 1) in widziane


def wzor(h):
    # Najmniejszy próg, przy którym cel jest osiągalny krokami o różnicy najwyżej równej progowi.
    prog = 0
    while not da_sie(h, prog):
        prog += 1
    return prog


def test_losowe():
    rng = random.Random(1411)
    for _ in range(400):
        w, k = rng.randint(1, 6), rng.randint(1, 6)
        h = [[rng.randint(0, 12) for _ in range(k)] for _ in range(w)]
        kopia = [list(r) for r in h]
        assert min_wysilek(h) == wzor(h), h
        assert h == kopia, "siatka została zmieniona"


def test_trasa_w_gore_i_w_lewo():
    # Jedyna łagodna trasa wymaga cofania się w górę i w lewo (wąż).
    h = [
        [0, 0, 0, 0],
        [9, 9, 9, 0],
        [0, 0, 0, 0],
        [0, 9, 9, 9],
        [0, 0, 0, 0],
    ]
    assert min_wysilek(h) == 0
    h2 = [[0, 9, 0, 0, 0], [0, 9, 0, 9, 0], [0, 0, 0, 9, 0]]
    assert min_wysilek(h2) == 0


def test_wydajnosc():
    rng = random.Random(1412)
    h = [[rng.randint(0, 10**6) for _ in range(140)] for _ in range(140)]
    wynik = w_czasie(lambda: min_wysilek(h), 3.0, "wymagane O(P log P)")
    assert wynik > 0
