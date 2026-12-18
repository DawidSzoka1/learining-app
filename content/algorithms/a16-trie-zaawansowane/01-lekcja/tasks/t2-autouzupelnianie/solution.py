"""Rozwiązanie wzorcowe: Autouzupełnianie komend."""


class Podpowiadacz:
    # Drzewo prefiksowe. Schodzę do węzła prefiksu w O(L), a potem robię DFS, odwiedzając dzieci
    # w kolejności alfabetycznej, i kończę po 3 znalezionych słowach. DFS w porządku alfabetycznym
    # wypisuje słowa rosnąco, bo słowo w węźle jest mniejsze od wszystkich słów poniżej niego.
    # Czas zapytania O(L + 3 · D · A), gdzie A to rozmiar alfabetu (sortowanie dzieci). Pamięć O(suma długości).

    def __init__(self, slowa):
        self.korzen = {}
        for slowo in slowa:
            w = self.korzen
            for z in slowo:
                w = w.setdefault(z, {})
            w["$"] = slowo  # klucz "$" nie jest małą literą, więc nie zderzy się z literą słowa

    def podpowiedz(self, prefiks):
        w = self.korzen
        for z in prefiks:
            if z not in w:
                return []
            w = w[z]
        wynik = []
        stos = [w]
        while stos and len(wynik) < 3:
            w = stos.pop()
            if "$" in w:
                wynik.append(w["$"])
            # Na stos odkładam dzieci od największej litery, żeby najmniejsza wyszła pierwsza.
            for z in sorted((k for k in w if k != "$"), reverse=True):
                stos.append(w[z])
        return wynik
