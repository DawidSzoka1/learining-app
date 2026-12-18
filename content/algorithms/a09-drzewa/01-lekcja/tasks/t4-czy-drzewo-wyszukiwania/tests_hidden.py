"""Testy ukryte: losowe BST (poprawne i zepsute) porównane z przejściem inorder, wydajność O(n)."""
import random

from pomocnicze import Wezel, z_poziomow
from rozwiazanie import czy_drzewo_wyszukiwania

import sys

# Drzewa/grafy w testach mają do ~700 poziomów; zapas dla rekurencji z generatorami (np. any(f(x) for ...)).
sys.setrecursionlimit(10_000)
from testhelpers import w_czasie


def wszystkie_wezly(korzen):
    out, stos = [], [korzen] if korzen is not None else []
    while stos:
        w = stos.pop()
        out.append(w)
        stos += [d for d in (w.lewy, w.prawy) if d is not None]
    return out


def bst_z_wstawiania(rng, n):
    korzen = None
    for x in rng.sample(range(-20, 21), n):
        if korzen is None:
            korzen = Wezel(x)
            continue
        w = korzen
        while True:
            strona = "lewy" if x < w.wartosc else "prawy"
            if getattr(w, strona) is None:
                setattr(w, strona, Wezel(x))
                break
            w = getattr(w, strona)
    return korzen


def wzor(korzen):
    # Inorder (iteracyjnie) musi dać ciąg ściśle rosnący.
    poprzednia = None
    stos, w = [], korzen
    while stos or w is not None:
        while w is not None:
            stos.append(w)
            w = w.lewy
        w = stos.pop()
        if poprzednia is not None and w.wartosc <= poprzednia:
            return False
        poprzednia = w.wartosc
        w = w.prawy
    return True


def test_losowe():
    rng = random.Random(93)
    poprawnych = 0
    for _ in range(1500):
        korzen = bst_z_wstawiania(rng, rng.randint(0, 15))
        wezly = wszystkie_wezly(korzen)
        zmiana = rng.random()
        if wezly and zmiana < 0.4:
            rng.choice(wezly).wartosc = rng.randint(-21, 21)
        elif len(wezly) >= 2 and zmiana < 0.7:
            a, b = rng.sample(wezly, 2)
            a.wartosc, b.wartosc = b.wartosc, a.wartosc
        oczekiwane = wzor(korzen)
        poprawnych += oczekiwane
        assert czy_drzewo_wyszukiwania(korzen) is oczekiwane
    assert 300 < poprawnych < 1200


def test_wnuk_lamie_regule():
    # 12 jest w lewym poddrzewie 10, choć to prawe dziecko 5: porównanie tylko z rodzicem tego nie wykryje.
    assert czy_drzewo_wyszukiwania(z_poziomow([10, 5, 15, None, 12])) is False
    assert czy_drzewo_wyszukiwania(z_poziomow([10, 5, 15, None, None, 8, 20])) is False
    assert czy_drzewo_wyszukiwania(z_poziomow([10, 5, 15, None, 7, 11, 20])) is True


def test_powtorzenia_i_zera():
    assert czy_drzewo_wyszukiwania(z_poziomow([2, None, 2])) is False
    assert czy_drzewo_wyszukiwania(z_poziomow([5, 3, 7, None, 5])) is False
    assert czy_drzewo_wyszukiwania(z_poziomow([0, None, 1])) is True
    assert czy_drzewo_wyszukiwania(z_poziomow([1, 0])) is True


def gasienica(dlugosc, krzak):
    """Ścieżka `dlugosc` węzłów w lewo, z każdego w prawo pełne drzewo o `krzak` węzłach.
    Wartości: numery węzłów w kolejności inorder, więc to poprawne BST."""
    korzen = None
    for _ in range(dlugosc):
        korzen = Wezel(0, korzen, z_poziomow([0] * krzak))
    licznik, stos, w = 0, [], korzen
    while stos or w is not None:
        while w is not None:
            stos.append(w)
            w = w.lewy
        w = stos.pop()
        w.wartosc = licznik
        licznik += 1
        w = w.prawy
    return korzen


def test_wydajnosc():
    # n ≈ 90 000, wysokość ok. 700. Liczenie minimum i maksimum poddrzewa osobno dla każdego węzła to O(n·h).
    korzen = gasienica(700, 127)
    assert w_czasie(lambda: czy_drzewo_wyszukiwania(korzen), 1.5, "wymagane O(n)") is True
    korzen.lewy.prawy.wartosc = -1  # pierwszy krzak ścieżki dostaje zbyt małą wartość: drzewo niepoprawne
    assert czy_drzewo_wyszukiwania(korzen) is False
