"""Rozwiązanie wzorcowe: Najwięcej spotkań w jednej sali."""


def najwiecej_spotkan(spotkania):
    # Wybór aktywności (activity selection): sortuję po końcu i biorę każde spotkanie, które zaczyna się
    # nie wcześniej niż koniec ostatnio wziętego. Dowód przez zamianę: pierwsze spotkanie dowolnego
    # optymalnego wyboru można zamienić na to, które kończy się najwcześniej, i nic nie zacznie kolidować.
    # Czas O(n log n) przez sortowanie, pamięć O(n) na posortowaną kopię.
    ile = 0
    koniec_ostatniego = float("-inf")
    for poczatek, koniec in sorted(spotkania, key=lambda s: s[1]):
        if poczatek >= koniec_ostatniego:
            ile += 1
            koniec_ostatniego = koniec
    return ile
