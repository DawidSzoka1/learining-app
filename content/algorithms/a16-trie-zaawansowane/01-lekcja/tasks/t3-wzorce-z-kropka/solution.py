"""Rozwiązanie wzorcowe: Wyszukiwanie z kropką."""


class SlownikWzorcow:
    # Drzewo prefiksowe na słownikach. Litera we wzorcu to jedno zejście, kropka to próba każdego dziecka
    # bieżącego węzła (backtracking po trie). Szukam iteracyjnie zbiorem węzłów na kolejnym poziomie,
    # więc nie ma problemu z głębokością rekurencji. Czas: O(L) bez kropek, w najgorszym razie liczba
    # odwiedzonych węzłów trie. Pamięć O(suma długości słów).
    KONIEC = "$"

    def __init__(self):
        self.korzen = {}

    def dodaj(self, slowo):
        w = self.korzen
        for z in slowo:
            w = w.setdefault(z, {})
        w[self.KONIEC] = True

    def pasuje(self, wzorzec):
        poziom = [self.korzen]
        for z in wzorzec:
            nastepny = []
            for w in poziom:
                if z == ".":
                    nastepny.extend(d for k, d in w.items() if k != self.KONIEC)
                elif z in w:
                    nastepny.append(w[z])
            if not nastepny:
                return False
            poziom = nastepny
        return any(self.KONIEC in w for w in poziom)
