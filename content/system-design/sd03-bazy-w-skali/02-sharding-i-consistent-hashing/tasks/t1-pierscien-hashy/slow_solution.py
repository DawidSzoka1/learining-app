"""Poprawne, ale wolne: wezel_dla przegląda wszystkie punkty pierścienia, czyli O(p) na zapytanie."""
import hashlib


def pozycja(tekst):
    return int(hashlib.md5(tekst.encode()).hexdigest(), 16) % 2**32


class Pierscien:
    def __init__(self, repliki=100):
        self.repliki = repliki
        self.wezly = set()
        self.punkty = []

    def dodaj(self, wezel):
        if wezel in self.wezly:
            return
        self.wezly.add(wezel)
        for i in range(self.repliki):
            self.punkty.append((pozycja(f"{wezel}#{i}"), wezel))

    def usun(self, wezel):
        self.wezly.discard(wezel)
        self.punkty = [p for p in self.punkty if p[1] != wezel]

    def wezel_dla(self, klucz):
        if not self.punkty:
            return None
        h = pozycja(klucz)
        najlepszy = None
        for p in self.punkty:
            if p[0] >= h and (najlepszy is None or p < najlepszy):
                najlepszy = p
        if najlepszy is None:
            najlepszy = min(self.punkty)
        return najlepszy[1]
