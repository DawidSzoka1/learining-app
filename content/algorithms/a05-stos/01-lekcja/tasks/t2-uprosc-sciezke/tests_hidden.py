"""Testy ukryte: porównanie z posixpath.normpath na losowych ścieżkach, przypadki brzegowe."""
import posixpath
import random

from rozwiazanie import uprosc_sciezke


def wzor(sciezka):
    # normpath robi to samo, poza jednym wyjątkiem z POSIX: dokładnie dwa ukośniki na początku zostawia.
    return posixpath.normpath("/" + sciezka.lstrip("/"))


def test_losowe():
    rng = random.Random(52)
    segmenty = ["a", "b", "usr", "..", "..", ".", "", "...", "x.y", ".a", "a..", "..b"]
    for _ in range(3000):
        sciezka = "/" + "/".join(rng.choice(segmenty) for _ in range(rng.randint(0, 8)))
        if rng.random() < 0.3:
            sciezka += "/"
        assert uprosc_sciezke(sciezka) == wzor(sciezka), sciezka


def test_brzegowe():
    assert uprosc_sciezke("//") == "/"
    assert uprosc_sciezke("/.") == "/"
    assert uprosc_sciezke("/..") == "/"
    assert uprosc_sciezke("/../../a") == "/a"
    assert uprosc_sciezke("/a/..b/c..") == "/a/..b/c.."
    assert uprosc_sciezke("/a/b/..") == "/a"
    assert uprosc_sciezke("/.hidden/./") == "/.hidden"
