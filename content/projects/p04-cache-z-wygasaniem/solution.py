"""Rozwiązanie wzorcowe: Cache z limitem pamięci i wygasaniem.

Idea:
- słownik klucz -> węzeł listy dwukierunkowej; lista trzyma wpisy od najdawniej do najświeżej użytego
  (wartownik `glowa`: glowa.nast = najstarszy, glowa.poprz = najświeższy). Przeniesienie na koniec i usunięcie
  dowolnego węzła to O(1);
- kopiec min (czas_wygaśnięcia, numer_wersji, klucz) dla wpisów z ttl. Wpisy nadpisane lub usunięte zostają
  w kopcu jako „nieaktualne” (usuwanie leniwe) i są pomijane przy zdejmowaniu. Żeby pamięć nie rosła
  z liczbą operacji, kopiec jest przebudowywany, gdy nieaktualnych wpisów jest więcej niż aktualnych.

Czas: każda operacja O(1) średnio + O(log n) na każdy wpis w kopcu (zamortyzowane: każdy wpis trafia do kopca
i jest z niego zdejmowany najwyżej raz; przebudowa O(n) co najmniej n operacji).
Pamięć: O(n), n = liczba żywych wpisów.
"""

import heapq


class _Wezel:
    __slots__ = ("klucz", "wartosc", "rozmiar", "wygasa", "wersja", "poprz", "nast")

    def __init__(self, klucz=None, wartosc=None, rozmiar=0, wygasa=None, wersja=0):
        self.klucz = klucz
        self.wartosc = wartosc
        self.rozmiar = rozmiar
        self.wygasa = wygasa
        self.wersja = wersja
        self.poprz = self.nast = self


class Cache:
    def __init__(self, pojemnosc):
        self.pojemnosc = pojemnosc
        self.wpisy = {}
        self.glowa = _Wezel()
        self.kopiec = []
        self.wersja = 0
        self._zajete = 0

    # ---------------------------------------------------------------- lista dwukierunkowa
    def _odepnij(self, w):
        w.poprz.nast = w.nast
        w.nast.poprz = w.poprz

    def _na_koniec(self, w):
        ostatni = self.glowa.poprz
        ostatni.nast = w
        w.poprz = ostatni
        w.nast = self.glowa
        self.glowa.poprz = w

    def _usun_wpis(self, w):
        self._odepnij(w)
        del self.wpisy[w.klucz]
        self._zajete -= w.rozmiar

    # ---------------------------------------------------------------- wygasanie
    def _wygas(self, teraz):
        kopiec = self.kopiec
        while kopiec and kopiec[0][0] <= teraz:
            _, wersja, klucz = heapq.heappop(kopiec)
            w = self.wpisy.get(klucz)
            if w is not None and w.wersja == wersja:
                self._usun_wpis(w)

    def _przebuduj_kopiec(self):
        if len(self.kopiec) > 2 * len(self.wpisy) + 32:
            self.kopiec = [(w.wygasa, w.wersja, w.klucz) for w in self.wpisy.values() if w.wygasa is not None]
            heapq.heapify(self.kopiec)

    # ---------------------------------------------------------------- API
    def put(self, klucz, wartosc, rozmiar, teraz, ttl=None):
        self._wygas(teraz)
        stary = self.wpisy.get(klucz)
        if stary is not None:
            self._usun_wpis(stary)
        if rozmiar > self.pojemnosc:
            self._przebuduj_kopiec()
            return False
        self.wersja += 1
        wygasa = None if ttl is None else teraz + ttl
        w = _Wezel(klucz, wartosc, rozmiar, wygasa, self.wersja)
        self.wpisy[klucz] = w
        self._na_koniec(w)
        self._zajete += rozmiar
        if wygasa is not None:
            heapq.heappush(self.kopiec, (wygasa, self.wersja, klucz))
        while self._zajete > self.pojemnosc:  # nowy wpis jest najświeższy i sam się mieści
            self._usun_wpis(self.glowa.nast)
        self._przebuduj_kopiec()
        return True

    def get(self, klucz, teraz):
        self._wygas(teraz)
        w = self.wpisy.get(klucz)
        if w is None:
            return None
        self._odepnij(w)
        self._na_koniec(w)
        return w.wartosc

    def usun(self, klucz, teraz):
        self._wygas(teraz)
        w = self.wpisy.get(klucz)
        if w is None:
            return False
        self._usun_wpis(w)
        self._przebuduj_kopiec()
        return True

    def zajete(self, teraz):
        self._wygas(teraz)
        return self._zajete

    def liczba(self, teraz):
        self._wygas(teraz)
        return len(self.wpisy)
