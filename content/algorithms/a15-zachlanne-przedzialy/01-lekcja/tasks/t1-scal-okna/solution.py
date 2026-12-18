"""Rozwiązanie wzorcowe: Scal okna serwisowe."""


def scal_okna(okna):
    # Po posortowaniu po początku okna, które się łączą, leżą obok siebie. Idę po kolei i albo
    # przedłużam ostatnie scalone okno (koniec to MAKSIMUM obu końców, bo okno może leżeć w środku),
    # albo zaczynam nowe. Czas O(n log n) przez sortowanie, pamięć O(n) na kopię i wynik.
    wynik = []
    for poczatek, koniec in sorted(okna):
        if wynik and poczatek <= wynik[-1][1]:
            if koniec > wynik[-1][1]:
                wynik[-1][1] = koniec
        else:
            wynik.append([poczatek, koniec])
    return [(p, k) for p, k in wynik]
