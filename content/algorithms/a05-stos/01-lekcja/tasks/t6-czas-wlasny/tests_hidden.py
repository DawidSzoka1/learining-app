"""Testy ukryte: losowe drzewa wywołań; wzorzec liczy czas jednostka po jednostce (która funkcja jest najgłębiej)."""
import random

from rozwiazanie import czas_wlasny


def generuj(rng, maks_wywolan):
    """Zwraca (log, lista wywołań (nazwa, start, koniec, głębokość))."""
    log, wywolania = [], []
    czas = 0
    licznik = 0

    def wywolaj(glebokosc):
        nonlocal czas, licznik
        licznik += 1
        nazwa = rng.choice("abc")
        start = czas
        log.append((nazwa, "start", czas))
        while licznik < maks_wywolan and glebokosc < 4 and rng.random() < 0.5:
            czas += rng.randint(0, 2)
            wywolaj(glebokosc + 1)
        czas += rng.randint(0, 2)
        log.append((nazwa, "koniec", czas))
        wywolania.append((nazwa, start, czas, glebokosc))

    while licznik < maks_wywolan and rng.random() < 0.8:
        czas += rng.randint(0, 2)
        wywolaj(0)
    return log, wywolania


def wzor(wywolania):
    # Każdą jednostkę czasu [t, t + 1) przypisz najgłębszemu wywołaniu, które wtedy trwało.
    wynik = {nazwa: 0 for nazwa, *_ in wywolania}
    koniec = max((k for _, _, k, _ in wywolania), default=0)
    for t in range(koniec):
        trwajace = [(g, n) for n, s, k, g in wywolania if s <= t < k]
        if trwajace:
            wynik[max(trwajace)[1]] += 1
    return wynik


def test_losowe():
    rng = random.Random(56)
    for _ in range(1500):
        log, wywolania = generuj(rng, rng.randint(1, 10))
        assert czas_wlasny(log) == wzor(wywolania), log


def test_rekurencja_i_zero():
    log = [("f", "start", 0), ("f", "start", 0), ("f", "start", 0), ("f", "koniec", 0), ("f", "koniec", 5), ("f", "koniec", 5)]
    assert czas_wlasny(log) == {"f": 5}
    log = [("a", "start", 1), ("b", "start", 1), ("b", "koniec", 1), ("a", "koniec", 1)]
    assert czas_wlasny(log) == {"a": 0, "b": 0}


def test_gleboko():
    # 3000 zagnieżdżonych wywołań tej samej funkcji: razem trwają od 0 do 2n - 1, a czasy własne się sumują
    n = 3000
    log = [("g", "start", i) for i in range(n)] + [("g", "koniec", n + i) for i in range(n)]
    assert czas_wlasny(log) == {"g": 2 * n - 1}
