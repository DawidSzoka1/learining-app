"""Rozwiązanie wzorcowe: Porządkowanie ścieżki."""


def uprosc_sciezke(sciezka):
    # split("/") daje puste segmenty dla powtórzonych ukośników; je i "." pomijamy.
    # ".." zdejmuje ostatni segment ze stosu (jeśli jakiś jest).
    # Czas O(n), pamięć O(n).
    stos = []
    for segment in sciezka.split("/"):
        if segment == "" or segment == ".":
            continue
        if segment == "..":
            if stos:
                stos.pop()
        else:
            stos.append(segment)
    return "/" + "/".join(stos)
