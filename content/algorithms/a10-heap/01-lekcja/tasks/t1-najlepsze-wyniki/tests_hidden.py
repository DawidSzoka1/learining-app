"""Testy ukryte: porównanie z wybieraniem maksimum k razy, wejście bez zmian, pamięć O(k), czas O(n log k)."""
import random

import rozwiazanie
from rozwiazanie import najlepsze_wyniki
from testhelpers import bez_wywolan, szczyt_pamieci, w_czasie


def wzor(oceny, k):
    reszta = list(oceny)
    wynik = []
    while reszta and len(wynik) < k:
        m = max(reszta)
        reszta.remove(m)
        wynik.append(m)
    return wynik


def test_losowe():
    rng = random.Random(100)
    for _ in range(800):
        oceny = [rng.randint(-5, 15) for _ in range(rng.randint(0, 12))]
        k = rng.randint(0, 14)
        kopia = list(oceny)
        assert najlepsze_wyniki(oceny, k) == wzor(oceny, k), (oceny, k)
        assert oceny == kopia, "lista ocen została zmieniona"


def test_ulamki_i_remisy():
    assert najlepsze_wyniki([0.5, 0.25, 0.5, 0.75], 3) == [0.75, 0.5, 0.5]
    assert najlepsze_wyniki([7, 7, 7, 7], 2) == [7, 7]
    assert najlepsze_wyniki([1, 2, 3], 3) == [3, 2, 1]


def test_bez_nlargest():
    bez_wywolan(rozwiazanie, "nlargest")


def test_wydajnosc_pamiec_o_k():
    # Kopia albo posortowana kopia miliona ocen to ok. 8 MB; kopiec o rozmiarze k = 50 to kilkaset bajtów.
    rng = random.Random(101)
    oceny = [rng.randint(0, 10**9) for _ in range(1_000_000)]
    kopia = list(oceny)
    oczekiwane = sorted(oceny, reverse=True)[:50]
    wynik, szczyt = szczyt_pamieci(lambda: najlepsze_wyniki(oceny, 50))
    assert wynik == oczekiwane
    assert oceny == kopia, "lista ocen została zmieniona (np. przez sort)"
    assert szczyt < 300_000, f"dodatkowa pamięć {szczyt} B: wymagane O(k), bez kopii i sortowania wszystkich ocen"
    assert w_czasie(lambda: najlepsze_wyniki(oceny, 50), 2.0, "wymagane O(n log k)") == oczekiwane
