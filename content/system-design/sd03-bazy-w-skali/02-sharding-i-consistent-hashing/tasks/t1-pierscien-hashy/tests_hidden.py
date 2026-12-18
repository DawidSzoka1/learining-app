"""Testy ukryte: porównanie z przeglądem liniowym, własności consistent hashing, wydajność O(log p)."""
import hashlib
import random

from rozwiazanie import Pierscien
from testhelpers import w_czasie


def poz(tekst):
    return int(hashlib.md5(tekst.encode()).hexdigest(), 16) % 2**32


def wzor(wezly, repliki, klucz):
    """Niezależna, prosta wersja: przegląd wszystkich punktów."""
    punkty = [(poz(f"{w}#{i}"), w) for w in wezly for i in range(repliki)]
    if not punkty:
        return None
    h = poz(klucz)
    nie_mniejsze = [p for p in punkty if p[0] >= h]
    return min(nie_mniejsze)[1] if nie_mniejsze else min(punkty)[1]


def test_losowe_operacje():
    rng = random.Random(301)
    nazwy = [f"srv-{i}" for i in range(12)]
    for _ in range(60):
        repliki = rng.choice([1, 2, 5, 20])
        p = Pierscien(repliki=repliki)
        obecne = set()
        for _ in range(25):
            w = rng.choice(nazwy)
            if rng.random() < 0.6:
                p.dodaj(w)
                obecne.add(w)
            else:
                p.usun(w)
                obecne.discard(w)
            for _ in range(8):
                klucz = f"k{rng.randrange(10**6)}"
                assert p.wezel_dla(klucz) == wzor(obecne, repliki, klucz), (sorted(obecne), repliki, klucz)


def test_pusty_i_jeden_wezel():
    p = Pierscien(repliki=4)
    assert p.wezel_dla("x") is None
    p.dodaj("jedyny")
    assert all(p.wezel_dla(f"k{i}") == "jedyny" for i in range(200))
    p.usun("jedyny")
    assert p.wezel_dla("x") is None


def test_domyslna_liczba_replik():
    p = Pierscien()
    p.dodaj("a")
    p.dodaj("b")
    for i in range(300):
        assert p.wezel_dla(f"k{i}") == wzor({"a", "b"}, 100, f"k{i}")


def test_dodanie_wezla_przenosi_klucze_tylko_do_niego():
    p = Pierscien(repliki=50)
    for i in range(8):
        p.dodaj(f"n{i}")
    klucze = [f"klucz-{i}" for i in range(4000)]
    przed = {k: p.wezel_dla(k) for k in klucze}
    p.dodaj("nowy")
    przeniesione = 0
    for k in klucze:
        teraz = p.wezel_dla(k)
        if teraz != przed[k]:
            assert teraz == "nowy", (k, przed[k], teraz)
            przeniesione += 1
    # Nowy węzeł to 1 z 9, więc powinien przejąć mniej więcej 1/9 kluczy, a nie większość.
    assert 0 < przeniesione < len(klucze) // 3


def test_wydajnosc():
    # 300 węzłów po 100 punktów = 30 tys. punktów, 30 tys. zapytań.
    # O(log p) na zapytanie to ułamek sekundy; przegląd liniowy to ok. miliarda kroków.
    p = Pierscien(repliki=100)
    for i in range(300):
        p.dodaj(f"wezel-{i}")
    klucze = [f"obiekt-{i}" for i in range(30_000)]
    wyniki = w_czasie(lambda: [p.wezel_dla(k) for k in klucze], 2.0, "wezel_dla ma działać w O(log p)")
    assert len(set(wyniki)) > 250
    rng = random.Random(302)
    wezly = {f"wezel-{i}" for i in range(300)}
    for k in rng.sample(klucze, 5):
        assert p.wezel_dla(k) == wzor(wezly, 100, k)
