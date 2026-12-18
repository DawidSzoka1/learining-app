"""Wolne rozwiązanie: DFS po wszystkich ciągach najwyżej k + 1 lotów. Poprawne, ale wykładnicze."""


def najtansza_trasa(n, loty, start, cel, k):
    wychodzace = [[] for _ in range(n)]
    for a, b, c in loty:
        wychodzace[a].append((b, c))
    niesk = float("inf")
    najlepsza = niesk

    def idz(u, koszt, zostalo):
        nonlocal najlepsza
        if u == cel and koszt < najlepsza:
            najlepsza = koszt
        if zostalo == 0:
            return
        for v, c in wychodzace[u]:
            idz(v, koszt + c, zostalo - 1)

    idz(start, 0, k + 1)
    return -1 if najlepsza == niesk else najlepsza
