"""Rozwiązanie wzorcowe: Rezerwacje sal.

Spotkanie to przedział półotwarty [start, koniec): spotkanie kończące się o 10 nie koliduje z tym od 10.
"""

import heapq
from bisect import bisect_left, bisect_right


def minimalna_liczba_sal(spotkania):
    # Idea: zamiatanie. Osobno posortowane początki i końce; idziemy po początkach i dwoma wskaźnikami liczymy,
    # ile spotkań trwa w chwili startu (koniec <= start już się skończył, bo przedziały są półotwarte).
    # Czas O(n log n), pamięć O(n) - niezależnie od zakresu czasu.
    poczatki = sorted(s for s, _ in spotkania)
    konce = sorted(k for _, k in spotkania)
    trwa = najwiecej = 0
    j = 0
    for s in poczatki:
        while konce[j] <= s:
            j += 1
            trwa -= 1
        trwa += 1
        najwiecej = max(najwiecej, trwa)
    return najwiecej


def przydziel_sale(spotkania):
    # Idea: symulacja reguły z treści na dwóch kopcach:
    # - zajete: (koniec, numer_sali) - sale w użyciu, najwcześniej zwalniana na wierzchu,
    # - wolne: numery wolnych sal, najmniejszy na wierzchu.
    # Przed przydziałem przenosimy do wolnych wszystkie sale z koncem <= start.
    # Czas O(n log n), pamięć O(n).
    kolejnosc = sorted(range(len(spotkania)), key=lambda i: (spotkania[i][0], i))
    wynik = [0] * len(spotkania)
    zajete, wolne = [], []
    liczba_sal = 0
    for i in kolejnosc:
        start, koniec = spotkania[i]
        while zajete and zajete[0][0] <= start:
            heapq.heappush(wolne, heapq.heappop(zajete)[1])
        if wolne:
            sala = heapq.heappop(wolne)
        else:
            sala = liczba_sal
            liczba_sal += 1
        wynik[i] = sala
        heapq.heappush(zajete, (koniec, sala))
    return wynik


def wolne_okna(spotkania, od, do, min_dlugosc):
    # Idea: sortowanie po początku i scalanie przedziałów w locie; luki między scalonymi blokami
    # (przycięte do [od, do)) to wolne okna. Czas O(n log n), pamięć O(n).
    wynik = []
    kursor = od  # pierwszy moment, który może być wolny
    for s, k in sorted(spotkania):
        if k <= kursor:
            continue
        if s >= do:
            break
        if s - kursor >= min_dlugosc:
            wynik.append((kursor, s))
        kursor = max(kursor, k)
    if do - kursor >= min_dlugosc:
        wynik.append((kursor, do))
    return wynik


class Kalendarz:
    # Idea: rezerwacje jednej sali nie nachodzą na siebie, więc posortowane po początku są też posortowane
    # po końcu. Trzymamy posortowaną listę początków (bisect) i słownik początek -> koniec.
    # rezerwuj/anuluj: O(log n) wyszukiwania + O(n) przesunięcia w liście (memmove w C, bardzo szybkie),
    # ile_kolizji: O(log n). Pamięć O(n).

    def __init__(self):
        self.poczatki = []
        self.koniec = {}

    def rezerwuj(self, start, koniec):
        p = self.poczatki
        i = bisect_left(p, start)
        if i > 0 and self.koniec[p[i - 1]] > start:
            return False
        if i < len(p) and p[i] < koniec:
            return False
        p.insert(i, start)
        self.koniec[start] = koniec
        return True

    def anuluj(self, start):
        if start not in self.koniec:
            return False
        del self.koniec[start]
        self.poczatki.pop(bisect_left(self.poczatki, start))
        return True

    def ile_kolizji(self, od, do):
        # kolizja: start < do i koniec > od. Liczymy rezerwacje ze startem < do i odejmujemy te,
        # które skończyły się najpóźniej w od (to prefiks listy: wszystkie ze startem <= od poza może ostatnią).
        p = self.poczatki
        przed_do = bisect_left(p, do)
        k = bisect_right(p, od)
        skonczone = 0
        if k:
            skonczone = k - 1 + (self.koniec[p[k - 1]] <= od)
        return przed_do - skonczone
