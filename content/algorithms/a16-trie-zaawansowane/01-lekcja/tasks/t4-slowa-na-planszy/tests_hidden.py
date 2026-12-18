"""Testy ukryte: porównanie z przeglądem wszystkich ścieżek, wydajność przy wielu słowach."""
import random

from rozwiazanie import znajdz_slowa
from testhelpers import w_czasie


def wszystkie_napisy(plansza, maks):
    # Wypisuje napisy ze wszystkich ścieżek o długości do `maks`, bez powtórzeń pól.
    wiersze, kolumny = len(plansza), len(plansza[0])
    wynik = set()

    def idz(r, c, napis, uzyte):
        napis += plansza[r][c]
        wynik.add(napis)
        if len(napis) == maks:
            return
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < wiersze and 0 <= nc < kolumny and (nr, nc) not in uzyte:
                idz(nr, nc, napis, uzyte | {(nr, nc)})

    for r in range(wiersze):
        for c in range(kolumny):
            idz(r, c, "", {(r, c)})
    return wynik


def test_losowe():
    rng = random.Random(1607)
    for _ in range(150):
        w, k = rng.randint(1, 3), rng.randint(1, 3)
        plansza = [[rng.choice("abc") for _ in range(k)] for _ in range(w)]
        slowa = ["".join(rng.choice("abc") for _ in range(rng.randint(1, 5))) for _ in range(rng.randint(0, 15))]
        kopia_p = [list(r) for r in plansza]
        kopia_s = list(slowa)
        oczekiwane = sorted(set(slowa) & wszystkie_napisy(plansza, 5))
        assert znajdz_slowa(plansza, slowa) == oczekiwane, (plansza, slowa)
        assert plansza == kopia_p, "plansza została zmieniona"
        assert slowa == kopia_s, "lista słów została zmieniona"


def test_wspolne_prefiksy():
    plansza = [["a", "b", "c"], ["f", "e", "d"]]
    slowa = ["abc", "abcd", "abcde", "abcdef", "abf", "ab", "fed", "fa"]
    assert znajdz_slowa(plansza, slowa) == ["ab", "abc", "abcd", "abcde", "abcdef", "fa", "fed"]


def test_wydajnosc():
    rng = random.Random(1608)
    plansza = [[rng.choice("ab") for _ in range(10)] for _ in range(10)]
    # Wiele słów o wspólnych prefiksach. Część kończy się literą „c”, której nie ma na planszy:
    # osobne szukanie takiego słowa przechodzi wszystkie ścieżki pasujące do jego prefiksu i nic nie znajduje.
    slowa = [
        "".join(rng.choice("ab") for _ in range(rng.randint(6, 8))) + rng.choice(["", "c"]) for _ in range(8000)
    ]
    wynik = w_czasie(lambda: znajdz_slowa(plansza, slowa), 1.0, "osobne przeszukiwanie planszy dla każdego słowa")
    assert len(wynik) > 100 and not any(s.endswith("c") for s in wynik)
