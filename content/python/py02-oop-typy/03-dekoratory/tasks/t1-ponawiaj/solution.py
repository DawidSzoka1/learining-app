"""Idea: dekorator z parametrami to trzy poziomy funkcji. Zewnętrzna sprawdza parametry i zwraca dekorator,
dekorator zwraca wrapper, a wrapper w pętli woła funkcję. Po złapaniu wyjątku z dozwolonej krotki czeka
przerwa * 2**(k-1) i próbuje dalej; przy ostatniej próbie rzuca wyjątek ponownie.
Czas: O(proby) wywołań funkcji, pamięć: O(1)."""
import functools
import time


def ponawiaj(proby=3, wyjatki=(Exception,), przerwa=0.0, czekaj=time.sleep):
    if proby < 1:
        raise ValueError("proby musi być co najmniej 1")

    def dekorator(funkcja):
        @functools.wraps(funkcja)
        def wrapper(*args, **kwargs):
            for k in range(1, proby + 1):
                try:
                    return funkcja(*args, **kwargs)
                except wyjatki:
                    if k == proby:
                        raise
                    czekaj(przerwa * 2 ** (k - 1))

        return wrapper

    return dekorator
