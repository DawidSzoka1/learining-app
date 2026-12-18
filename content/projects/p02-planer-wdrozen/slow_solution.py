"""Rozwiązanie naiwne (poprawne, ale za wolne): w każdym kroku przegląda wszystkie usługi od nowa."""


def _poprzednicy(n, zaleznosci):
    poprz = [[] for _ in range(n)]
    for a, b in zaleznosci:
        poprz[b].append(a)
    return poprz


def kolejnosc(n, zaleznosci):
    poprz = _poprzednicy(n, zaleznosci)
    zrobione = [False] * n
    wynik = []
    for _ in range(n):  # n razy szukanie najmniejszej gotowej usługi: O(n * (n + m))
        for v in range(n):
            if not zrobione[v] and all(zrobione[a] for a in poprz[v]):
                break
        else:
            return None
        zrobione[v] = True
        wynik.append(v)
    return wynik


def czas_minimalny(n, czasy, zaleznosci):
    if kolejnosc(n, zaleznosci) is None:
        return None
    start = [0] * n
    zmiana = True
    while zmiana:  # relaksacja aż do ustalenia: O(n * m)
        zmiana = False
        for a, b in zaleznosci:
            if start[a] + czasy[a] > start[b]:
                start[b] = start[a] + czasy[a]
                zmiana = True
    return max(start[v] + czasy[v] for v in range(n))


def harmonogram(n, czasy, zaleznosci, workery):
    if kolejnosc(n, zaleznosci) is None:
        return None
    poprz = _poprzednicy(n, zaleznosci)
    start = [-1] * n
    koniec = [None] * n
    teraz = 0
    while True:
        zajeci = sum(1 for v in range(n) if start[v] >= 0 and koniec[v] > teraz)
        for v in range(n):  # pełny przegląd przy każdym zdarzeniu: O(n * (n + m))
            if zajeci == workery:
                break
            if start[v] < 0 and all(koniec[a] is not None and koniec[a] <= teraz for a in poprz[v]):
                start[v] = teraz
                koniec[v] = teraz + czasy[v]
                zajeci += 1
        przyszle = [k for k in koniec if k is not None and k > teraz]
        if not przyszle:
            return start
        teraz = min(przyszle)


def znajdz_cykl(n, zaleznosci):
    # dla każdej krawędzi a -> b: czy z b da się wrócić do a? O(m * (n + m))
    nast = [[] for _ in range(n)]
    for a, b in zaleznosci:
        nast[a].append(b)
    for a, b in zaleznosci:
        rodzic = {b: None}
        stos = [b]
        while stos:
            v = stos.pop()
            if v == a:
                sciezka = []
                while v is not None:
                    sciezka.append(v)
                    v = rodzic[v]
                return sciezka[::-1]  # b, ..., a, a krawędź a -> b zamyka cykl
            for u in nast[v]:
                if u not in rodzic:
                    rodzic[u] = v
                    stos.append(u)
    return None
