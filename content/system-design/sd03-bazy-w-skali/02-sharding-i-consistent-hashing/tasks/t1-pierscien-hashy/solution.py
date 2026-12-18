"""Rozwiązanie wzorcowe: pierścień consistent hashing z wirtualnymi węzłami."""
import bisect
import hashlib


def pozycja(tekst):
    """Pozycja tekstu na pierścieniu: liczba od 0 do 2**32 - 1."""
    return int(hashlib.md5(tekst.encode()).hexdigest(), 16) % 2**32


class Pierscien:
    # Idea: posortowana lista punktów (pozycja, węzeł). Klucz trafia do pierwszego punktu
    # o pozycji >= pozycja(klucz); jeśli takiego nie ma, do pierwszego punktu na liście (zawinięcie).
    # wezel_dla: O(log p) przez bisect, p = liczba punktów. dodaj/usun: O(p log p) / O(p).
    # Pamięć: O(p).
    def __init__(self, repliki=100):
        self.repliki = repliki
        self.punkty = []
        self.wezly = set()

    def dodaj(self, wezel):
        if wezel in self.wezly:
            return
        self.wezly.add(wezel)
        for i in range(self.repliki):
            self.punkty.append((pozycja(f"{wezel}#{i}"), wezel))
        self.punkty.sort()

    def usun(self, wezel):
        if wezel not in self.wezly:
            return
        self.wezly.remove(wezel)
        self.punkty = [p for p in self.punkty if p[1] != wezel]

    def wezel_dla(self, klucz):
        if not self.punkty:
            return None
        i = bisect.bisect_left(self.punkty, (pozycja(klucz), ""))
        if i == len(self.punkty):
            i = 0
        return self.punkty[i][1]
