"""Rozwiązanie wzorcowe: Najmniej skoków."""


def najmniej_skokow(skoki):
    # BFS „poziomami” bez kolejki. Pola osiągalne w k skokach tworzą spójny odcinek, który kończy się
    # na `koniec_poziomu`. Przechodząc po nim, liczę najdalsze pole osiągalne w k + 1 skokach. Gdy dojdę
    # do końca odcinka, robię skok i nowym końcem jest to najdalsze pole. Czas O(n), pamięć O(1).
    skokow = 0
    koniec_poziomu = 0
    najdalej = 0
    for i in range(len(skoki) - 1):
        if i + skoki[i] > najdalej:
            najdalej = i + skoki[i]
        if i == koniec_poziomu:
            skokow += 1
            koniec_poziomu = najdalej
            if koniec_poziomu >= len(skoki) - 1:
                break
    return skokow
