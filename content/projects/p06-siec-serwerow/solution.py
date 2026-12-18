"""Rozwiązanie wzorcowe: Sieć serwerów - opóźnienia i awarie łączy.

Łącze (a, b, w) jest dwukierunkowe, w to opóźnienie w mikrosekundach (dodatnie).
"""

import heapq


def _sasiedzi(n, lacza):
    graf = [[] for _ in range(n)]
    for a, b, w in lacza:
        graf[a].append((b, w))
        graf[b].append((a, w))
    return graf


def _dijkstra(n, lacza, zrodlo, cel=None):
    # Algorytm Dijkstry z kopcem i leniwym pomijaniem nieaktualnych wpisów (zamiast „decrease-key”).
    # Wagi są dodatnie, więc wierzchołek zdjęty z kopca pierwszy raz ma już ostateczną odległość.
    # Czas O((n + m) log m), pamięć O(n + m). Odległość -1 oznacza „jeszcze nieosiągnięty”.
    graf = _sasiedzi(n, lacza)
    pop, push = heapq.heappop, heapq.heappush  # lokalne nazwy: mniej wyszukiwań w pętli
    dist = [-1] * n
    rodzic = [-1] * n
    dist[zrodlo] = 0
    kopiec = [(0, zrodlo)]
    while kopiec:
        d, v = pop(kopiec)
        if d > dist[v]:
            continue  # nieaktualny wpis
        if v == cel:
            break
        for u, w in graf[v]:
            nd = d + w
            du = dist[u]
            if du < 0 or nd < du:
                dist[u] = nd
                rodzic[u] = v
                push(kopiec, (nd, u))
    return dist, rodzic


def opoznienia(n, lacza, zrodlo):
    return _dijkstra(n, lacza, zrodlo)[0]


def trasa(n, lacza, a, b):
    # Dijkstra z zapamiętanym poprzednikiem; zatrzymujemy się, gdy zdejmiemy b. Ścieżkę odtwarzamy od końca.
    dist, rodzic = _dijkstra(n, lacza, a, cel=b)
    if dist[b] < 0:
        return None
    sciezka = [b]
    while sciezka[-1] != a:
        sciezka.append(rodzic[sciezka[-1]])
    sciezka.reverse()
    return dist[b], sciezka


class _Zbiory:
    """Zbiory rozłączne (union-find): łączenie według rozmiaru + skracanie ścieżek. Prawie O(1) na operację."""

    def __init__(self, n):
        self.rodzic = list(range(n))
        self.rozmiar = [1] * n
        self.ile = n  # liczba zbiorów (spójnych składowych)

    def znajdz(self, x):
        rodzic = self.rodzic
        while rodzic[x] != x:
            rodzic[x] = rodzic[rodzic[x]]  # połowienie ścieżki, iteracyjnie (bez rekursji)
            x = rodzic[x]
        return x

    def polacz(self, a, b):
        a, b = self.znajdz(a), self.znajdz(b)
        if a == b:
            return False
        if self.rozmiar[a] < self.rozmiar[b]:
            a, b = b, a
        self.rodzic[b] = a
        self.rozmiar[a] += self.rozmiar[b]
        self.ile -= 1
        return True


def skladowe_po_awariach(n, lacza, awarie):
    # Idea: usuwanie krawędzi jest trudne, dodawanie łatwe. Przetwarzamy awarie od końca (offline):
    # zaczynamy od sieci po wszystkich awariach i dokładamy łącza w odwrotnej kolejności.
    # Liczba składowych PRZED dołożeniem awarie[i] to wynik po awarii i.
    # Czas O((n + m) α(n)), pamięć O(n + m).
    zepsute = set(awarie)
    zbiory = _Zbiory(n)
    for i, (a, b, _) in enumerate(lacza):
        if i not in zepsute:
            zbiory.polacz(a, b)
    wynik = [0] * len(awarie)
    for j in range(len(awarie) - 1, -1, -1):
        wynik[j] = zbiory.ile
        a, b, _ = lacza[awarie[j]]
        zbiory.polacz(a, b)
    return wynik


def koszt_szkieletu(n, lacza):
    # Algorytm Kruskala: łącza od najtańszego; bierzemy łącze, jeśli łączy dwie różne składowe.
    # Czas O(m log m), pamięć O(n + m).
    zbiory = _Zbiory(n)
    koszt = 0
    for a, b, w in sorted(lacza, key=lambda e: e[2]):
        if zbiory.polacz(a, b):
            koszt += w
            if zbiory.ile == 1:
                break
    return koszt if zbiory.ile == 1 else -1
