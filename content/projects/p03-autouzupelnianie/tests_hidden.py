"""Testy ukryte: losowe porównanie z prostą wersją wzorcową, przypadki brzegowe, czas."""

import random

from rozwiazanie import Autouzupelnianie
from testhelpers import szczyt_pamieci, w_czasie


class Wzor:
    """Prosta wersja wzorcowa: słownik częstości i pełne sortowanie przy każdym zapytaniu."""

    def __init__(self):
        self.c = {}

    def dodaj(self, fraza, ile=1):
        self.c[fraza] = self.c.get(fraza, 0) + ile

    def usun(self, fraza):
        if fraza in self.c:
            del self.c[fraza]

    def podpowiedzi(self, prefiks):
        pasujace = sorted((f for f in self.c if f[: len(prefiks)] == prefiks), key=lambda f: (-self.c[f], f))
        return pasujace[:3]


SLOWA = ["python", "pandas", "pytest", "pip", "list", "dict", "sort", "heap", "graf", "drzewo", "jak", "co",
         "dlaczego", "błąd", "kurs", "docker", "git", "linux", "sql", "api"]


def fraza_z_slow(rng):
    return " ".join(rng.choice(SLOWA) for _ in range(rng.randint(1, 3)))[:20]


def losowa_fraza(rng, alfabet, maks):
    return "".join(rng.choice(alfabet) for _ in range(rng.randint(1, maks)))


def test_losowe_male_alfabety():
    rng = random.Random(301)
    for _ in range(150):
        a, w = Autouzupelnianie(), Wzor()
        alfabet = rng.choice(["ab", "abc", "a b"])
        frazy = [losowa_fraza(rng, alfabet, 5) for _ in range(rng.randint(1, 12))]
        for _ in range(60):
            r = rng.random()
            if r < 0.45:
                f, ile = rng.choice(frazy), rng.randint(1, 4)
                a.dodaj(f, ile)
                w.dodaj(f, ile)
            elif r < 0.6:
                f = rng.choice(frazy)
                a.usun(f)
                w.usun(f)
            else:
                p = losowa_fraza(rng, alfabet, 4)[: rng.randint(0, 4)]
                assert a.podpowiedzi(p) == w.podpowiedzi(p), p


def test_losowe_frazy_ze_slow():
    rng = random.Random(302)
    frazy = list({fraza_z_slow(rng) for _ in range(300)})
    a, w = Autouzupelnianie(), Wzor()
    for _ in range(4_000):
        r = rng.random()
        if r < 0.5:
            f, ile = rng.choice(frazy), rng.choice([1, 1, 1, 7, 100])
            a.dodaj(f, ile)
            w.dodaj(f, ile)
        elif r < 0.58:
            f = rng.choice(frazy)
            a.usun(f)
            w.usun(f)
        else:
            f = rng.choice(frazy)
            p = f[: rng.randint(0, len(f))]
            assert a.podpowiedzi(p) == w.podpowiedzi(p), p


def test_brzegowe():
    a = Autouzupelnianie()
    assert a.podpowiedzi("") == []
    assert a.podpowiedzi("a") == []
    a.usun("a")
    a.dodaj("a")
    assert a.podpowiedzi("") == ["a"]
    assert a.podpowiedzi("a") == ["a"]
    assert a.podpowiedzi("ab") == []
    a.usun("a")
    assert a.podpowiedzi("") == []
    # domyślne ile = 1 i duże częstości
    a.dodaj("x", 10**9)
    a.dodaj("y")
    a.dodaj("y", 10**9)
    assert a.podpowiedzi("") == ["y", "x"]
    # zwrócona lista to kopia: zmiana jej nie psuje struktury
    wynik = a.podpowiedzi("")
    wynik.append("zepsute")
    wynik[0] = "zepsute"
    assert a.podpowiedzi("") == ["y", "x"]
    # usunięcie frazy krótszej nie usuwa dłuższych
    b = Autouzupelnianie()
    for f in ["ab", "abc", "abcd", "abd"]:
        b.dodaj(f, 2)
    b.usun("abc")
    assert b.podpowiedzi("abc") == ["abcd"]
    assert b.podpowiedzi("ab") == ["ab", "abcd", "abd"]
    b.usun("ab")
    assert b.podpowiedzi("a") == ["abcd", "abd"]


# ----------------------------------------------------------------------------- wydajność


def przygotuj_operacje(rng, ile_fraz, ile_dodan, ile_zapytan, ile_usuniec):
    frazy = list({fraza_z_slow(rng) + losowa_fraza(rng, "abcdefghij", 6) for _ in range(ile_fraz)})
    popularne = frazy[:50]
    ops = [("d", f, 1) for f in frazy]
    for _ in range(ile_dodan):
        f = rng.choice(popularne) if rng.random() < 0.3 else rng.choice(frazy)
        ops.append(("d", f, rng.randint(1, 20)))
    for _ in range(ile_usuniec):
        ops.append(("u", rng.choice(popularne), 0))
    for _ in range(ile_zapytan):
        f = rng.choice(frazy)
        ops.append(("p", f[: rng.randint(0, 3)], 0))
    rng.shuffle(ops)
    return ops


def wykonaj(ops):
    a = Autouzupelnianie()
    wyniki = []
    for op, f, ile in ops:
        if op == "d":
            a.dodaj(f, ile)
        elif op == "u":
            a.usun(f)
        else:
            wyniki.append(a.podpowiedzi(f))
    return wyniki


def test_wydajnosc_krotkie_prefiksy():
    rng = random.Random(304)
    ops = przygotuj_operacje(rng, 10_000, 5_000, 60_000, 200)
    wyniki = w_czasie(lambda: wykonaj(ops), 1.5, "75 000 operacji, 10 000 fraz, krótkie prefiksy")
    assert len(wyniki) == 60_000


def test_wydajnosc_maksymalne_dane():
    rng = random.Random(305)
    ops = przygotuj_operacje(rng, 20_000, 30_000, 50_000, 1_000)
    assert len(ops) <= 101_000
    wyniki = w_czasie(lambda: wykonaj(ops), 4.0, "100 000 operacji, 20 000 fraz")
    assert len(wyniki) == 50_000


def test_wydajnosc_pamiec_nie_rosnie_z_liczba_operacji():
    # wymaganie: pamięć zależy od liczby i długości różnych fraz, a nie od liczby wywołań dodaj
    rng = random.Random(306)
    frazy = list({fraza_z_slow(rng) + losowa_fraza(rng, "abcdefghij", 6) for _ in range(3_000)})
    popularne = frazy[:100]
    aktualizacje = [(rng.choice(popularne), rng.randint(1, 5)) for _ in range(60_000)]

    def scenariusz():
        a = Autouzupelnianie()
        for f in frazy:
            a.dodaj(f)
        for f, ile in aktualizacje:
            a.dodaj(f, ile)
        return a.podpowiedzi("")

    wynik, bajty = szczyt_pamieci(scenariusz)
    assert len(wynik) == 3
    assert bajty < 25_000_000, f"struktura zajmuje {bajty} B przy 3000 frazach; pamięć rośnie z liczbą operacji?"
