"""Testy ukryte: porównanie z przeglądem liczby sztuk każdego typu, zestawy rosnąco i bez powtórzeń."""
import itertools
import random

from rozwiazanie import dobor_maszyn


def wzor(moce, cel):
    # Dla każdego typu liczba sztuk od 0 do cel // moc; zostają kombinacje o sumie dokładnie cel.
    moce = sorted(moce)
    wynik = []
    for ile in itertools.product(*[range(cel // m + 1) for m in moce]):
        if sum(k * m for k, m in zip(ile, moce)) == cel:
            wynik.append([m for k, m in zip(ile, moce) for _ in range(k)])
    return sorted(wynik)


def test_losowe():
    rng = random.Random(122)
    for _ in range(400):
        moce = rng.sample(range(1, 13), rng.randint(0, 4))
        cel = rng.randint(0, 20)
        kopia = list(moce)
        wynik = dobor_maszyn(moce, cel)
        assert all(z == sorted(z) for z in wynik), "każdy zestaw ma być posortowany rosnąco"
        assert len(wynik) == len({tuple(z) for z in wynik}), "zestaw powtórzony w wyniku"
        assert sorted(wynik) == wzor(moce, cel), (moce, cel)
        assert moce == kopia, "lista mocy została zmieniona"


def test_nieposortowane_moce():
    assert sorted(dobor_maszyn([7, 3, 2, 6], 7)) == [[2, 2, 3], [7]]
    assert sorted(dobor_maszyn([5, 3], 11)) == [[3, 3, 5]]
    assert dobor_maszyn([4, 6], 7) == []


def test_wiecej_wynikow():
    wynik = dobor_maszyn([1, 2, 3], 12)
    assert len(wynik) == 19 and sorted(wynik) == wzor([1, 2, 3], 12)
