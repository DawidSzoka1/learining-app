"""Rozwiązanie naiwne (poprawne, ale za wolne): wszystko przez pełne przeglądy list."""


def minimalna_liczba_sal(spotkania):
    # O(n^2): dla każdego startu liczymy trwające spotkania
    najwiecej = 0
    for s, _ in spotkania:
        najwiecej = max(najwiecej, sum(1 for a, b in spotkania if a <= s < b))
    return najwiecej


def przydziel_sale(spotkania):
    # O(n * liczba sal): przegląd wszystkich sal przy każdym spotkaniu
    kolejnosc = sorted(range(len(spotkania)), key=lambda i: (spotkania[i][0], i))
    koniec_sali = []
    wynik = [0] * len(spotkania)
    for i in kolejnosc:
        start, koniec = spotkania[i]
        for sala, k in enumerate(koniec_sali):
            if k <= start:
                break
        else:
            sala = len(koniec_sali)
            koniec_sali.append(0)
        koniec_sali[sala] = koniec
        wynik[i] = sala
    return wynik


def wolne_okna(spotkania, od, do, min_dlugosc):
    # O(n^2): wstawianie każdego spotkania do listy rozłącznych bloków z pełnym scalaniem
    bloki = []
    for s, k in spotkania:
        nowe = []
        for a, b in bloki:
            if b < s or a > k:
                nowe.append((a, b))
            else:
                s, k = min(s, a), max(k, b)
        nowe.append((s, k))
        bloki = nowe
    bloki.sort()
    wynik = []
    kursor = od
    for a, b in bloki:
        if b <= kursor:
            continue
        if a >= do:
            break
        if a - kursor >= min_dlugosc:
            wynik.append((kursor, a))
        kursor = max(kursor, b)
    if do - kursor >= min_dlugosc:
        wynik.append((kursor, do))
    return wynik


class Kalendarz:
    def __init__(self):
        self.rez = []  # nieposortowana lista (start, koniec)

    def rezerwuj(self, start, koniec):
        if any(s < koniec and start < k for s, k in self.rez):  # O(n)
            return False
        self.rez.append((start, koniec))
        return True

    def anuluj(self, start):
        for i, (s, _) in enumerate(self.rez):  # O(n)
            if s == start:
                self.rez.pop(i)
                return True
        return False

    def ile_kolizji(self, od, do):
        return sum(1 for s, k in self.rez if s < do and od < k)  # O(n)
