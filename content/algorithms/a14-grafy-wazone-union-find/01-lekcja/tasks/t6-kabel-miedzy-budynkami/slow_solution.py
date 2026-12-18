"""Wolne rozwiązanie: Prim, który w każdym kroku przegląda wszystkie pary (punkt w drzewie, punkt poza), O(n^3)."""


def min_dlugosc_kabla(punkty):
    n = len(punkty)
    w_drzewie = [0]
    poza = list(range(1, n))
    suma = 0
    while poza:
        najlepsza, kto = None, -1
        for u in w_drzewie:
            ux, uy = punkty[u]
            for v in poza:
                d = abs(ux - punkty[v][0]) + abs(uy - punkty[v][1])
                if najlepsza is None or d < najlepsza:
                    najlepsza, kto = d, v
        suma += najlepsza
        poza.remove(kto)
        w_drzewie.append(kto)
    return suma
