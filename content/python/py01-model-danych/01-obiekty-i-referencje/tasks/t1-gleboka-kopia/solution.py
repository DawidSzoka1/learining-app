"""Idea: rekurencja po typie obiektu. Pojemnik budujemy od nowa z głębokich kopii elementów,
wartości proste (niemutowalne) zwracamy bez zmian.
Czas: O(n), pamięć: O(n), gdzie n to łączna liczba elementów na wszystkich poziomach."""


def gleboka_kopia(obj):
    if isinstance(obj, list):
        return [gleboka_kopia(x) for x in obj]
    if isinstance(obj, dict):
        return {klucz: gleboka_kopia(wartosc) for klucz, wartosc in obj.items()}
    if isinstance(obj, tuple):
        return tuple(gleboka_kopia(x) for x in obj)
    if isinstance(obj, set):
        return set(obj)  # elementy zbioru są niemutowalne, wystarczy nowy zbiór
    return obj
