"""Sieć serwerów: opóźnienia i awarie łączy. Treść: TRESC.md. Testy: learn task test p06-siec-serwerow.

Serwery mają numery 0..n-1. Łącze (a, b, w) jest dwukierunkowe i ma opóźnienie w > 0.
"""


def opoznienia(n, lacza, zrodlo):
    """Zwróć listę najmniejszych opóźnień od serwera zrodlo do każdego serwera (-1, gdy nieosiągalny)."""
    raise NotImplementedError


def trasa(n, lacza, a, b):
    """Zwróć (opóźnienie, lista serwerów od a do b) dla najszybszej trasy albo None, gdy b jest nieosiągalny."""
    raise NotImplementedError


def skladowe_po_awariach(n, lacza, awarie):
    """Dla kolejnych awarii (indeksy łączy) zwróć liczbę spójnych części sieci po każdej z nich."""
    raise NotImplementedError


def koszt_szkieletu(n, lacza):
    """Zwróć najmniejszą sumę opóźnień łączy, które zostawione same łączą wszystkie serwery, albo -1."""
    raise NotImplementedError
