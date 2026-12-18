"""Testy ukryte: losowe teksty, zakaz int()/float()."""
import random
import re

import rozwiazanie
from rozwiazanie import liczba_z_tekstu
from testhelpers import bez_wywolan


def wzor(t):
    m = re.match(r" *([+-]?)([0-9]+)", t)
    if not m:
        return None
    return int(m.group(1) + m.group(2))


def test_losowe():
    rng = random.Random(25)
    for _ in range(3000):
        t = "".join(rng.choice("  +-0123x.9") for _ in range(rng.randint(0, 7)))
        assert liczba_z_tekstu(t) == wzor(t), repr(t)


def test_duza_liczba():
    assert liczba_z_tekstu("  -" + "9" * 30) == -int("9" * 30)


def test_bez_int_i_float():
    bez_wywolan(rozwiazanie, "int", "float", "eval")
