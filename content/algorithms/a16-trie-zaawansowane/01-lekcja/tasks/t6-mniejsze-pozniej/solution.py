"""Rozwiązanie wzorcowe: Ile później było mniejszych."""


def ile_mniejszych_pozniej(czasy):
    # Kompresja wartości do rang 1..m (po posortowaniu różnych wartości), potem przejście od końca
    # z drzewem Fenwicka zliczającym, ile razy wystąpiła każda ranga. Dla czasy[i] pytam o sumę
    # prefiksu rang ściśle mniejszych, a potem dokładam własną rangę. Czas O(n log n), pamięć O(n).
    rangi = {v: r for r, v in enumerate(sorted(set(czasy)), start=1)}
    m = len(rangi)
    drzewo = [0] * (m + 1)
    wynik = [0] * len(czasy)
    for i in range(len(czasy) - 1, -1, -1):
        r = rangi[czasy[i]]
        j, ile = r - 1, 0
        while j > 0:
            ile += drzewo[j]
            j -= j & -j
        wynik[i] = ile
        j = r
        while j <= m:
            drzewo[j] += 1
            j += j & -j
    return wynik
