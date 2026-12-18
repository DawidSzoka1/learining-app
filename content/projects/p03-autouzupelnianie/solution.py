"""Rozwiązanie wzorcowe: Autouzupełnianie zapytań.

Idea: drzewo prefiksowe (trie). Każdy węzeł odpowiada prefiksowi i pamięta gotową listę (najwyżej 3) najlepszych
fraz ze swojego poddrzewa, posortowaną kluczem (-częstość, fraza). Zapytanie tylko schodzi po prefiksie.

- dodaj: częstość frazy rośnie, więc w każdym węźle na jej ścieżce fraza może tylko wejść do listy albo
  awansować. Idziemy od liścia w górę; gdy fraza nie mieści się w top-3 węzła, nie zmieści się też wyżej
  (poddrzewo przodka zawiera poddrzewo węzła), więc można przerwać.
- usun: w węzłach, gdzie fraza była w top-3, liczymy listę od nowa z list dzieci i frazy kończącej się
  w węźle (top-3 węzła to zawsze podzbiór tych kandydatów). Też od dołu, żeby dzieci były już poprawione.

Czas: dodaj O(L), usun O(L · A) (A = liczba różnych znaków, tu 27), podpowiedzi O(|prefiks|).
Pamięć: O(S) węzłów, S = suma długości różnych fraz; każdy węzeł trzyma najwyżej 3 odwołania do fraz.
"""

TOP = 3


class _Wezel:
    __slots__ = ("dzieci", "top", "fraza")

    def __init__(self):
        self.dzieci = {}
        self.top = []  # najwyżej TOP fraz, od najlepszej
        self.fraza = None  # fraza kończąca się dokładnie w tym węźle (jeśli kiedyś dodana)


class Autouzupelnianie:
    def __init__(self):
        self.korzen = _Wezel()
        self.czestosc = {}

    def _klucz(self, fraza):
        return (-self.czestosc[fraza], fraza)

    def _sciezka(self, fraza, tworz):
        wezel = self.korzen
        sciezka = [wezel]
        for znak in fraza:
            nastepny = wezel.dzieci.get(znak)
            if nastepny is None:
                if not tworz:
                    return None
                nastepny = wezel.dzieci[znak] = _Wezel()
            wezel = nastepny
            sciezka.append(wezel)
        return sciezka

    def dodaj(self, fraza, ile=1):
        self.czestosc[fraza] = self.czestosc.get(fraza, 0) + ile
        sciezka = self._sciezka(fraza, tworz=True)
        sciezka[-1].fraza = fraza
        for wezel in reversed(sciezka):
            top = wezel.top
            if fraza not in top:
                top.append(fraza)
            top.sort(key=self._klucz)
            if len(top) > TOP and top.pop() == fraza:
                break  # fraza nie weszła do top-3 tego węzła, więc wyżej też nie wejdzie

    def usun(self, fraza):
        if fraza not in self.czestosc:
            return
        del self.czestosc[fraza]
        sciezka = self._sciezka(fraza, tworz=False)
        for wezel in reversed(sciezka):
            if fraza not in wezel.top:
                break  # wyżej też jej nie ma
            kandydaci = set()
            if wezel.fraza is not None and wezel.fraza in self.czestosc:
                kandydaci.add(wezel.fraza)
            for dziecko in wezel.dzieci.values():
                kandydaci.update(dziecko.top)
            wezel.top = sorted(kandydaci, key=self._klucz)[:TOP]

    def podpowiedzi(self, prefiks):
        wezel = self.korzen
        for znak in prefiks:
            wezel = wezel.dzieci.get(znak)
            if wezel is None:
                return []
        return list(wezel.top)
