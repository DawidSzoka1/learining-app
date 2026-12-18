"""Rozwiązanie wzorcowe: Sumy na przedziałach ze zmianami."""


class SumyPrzedzialow:
    # Drzewo Fenwicka (binary indexed tree), indeksy od 1. Pole drzewo[i] trzyma sumę elementów
    # z przedziału (i - lowbit(i), i], gdzie lowbit(i) = i & -i to najmłodszy zapalony bit.
    # Suma prefiksu idzie w dół przez i -= i & -i, zmiana w górę przez i += i & -i: po O(log n) kroków.
    # Suma przedziału to różnica dwóch prefiksów. Budowa w O(n). Pamięć O(n).

    def __init__(self, liczby):
        self.n = len(liczby)
        self.wartosci = list(liczby)
        self.drzewo = [0] + list(liczby)
        for i in range(1, self.n + 1):
            rodzic = i + (i & -i)
            if rodzic <= self.n:
                self.drzewo[rodzic] += self.drzewo[i]

    def _dodaj(self, i, delta):
        i += 1
        while i <= self.n:
            self.drzewo[i] += delta
            i += i & -i

    def _prefiks(self, i):
        # suma elementów o indeksach 0..i-1
        wynik = 0
        while i > 0:
            wynik += self.drzewo[i]
            i -= i & -i
        return wynik

    def zmien(self, i, wartosc):
        self._dodaj(i, wartosc - self.wartosci[i])
        self.wartosci[i] = wartosc

    def suma(self, lewy, prawy):
        return self._prefiks(prawy + 1) - self._prefiks(lewy)
