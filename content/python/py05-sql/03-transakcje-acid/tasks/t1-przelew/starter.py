"""Bezpieczny przelew. Treść: README.md. Testy: learn task test <id>."""
import sqlite3


class BrakSrodkow(Exception):
    """Na koncie źródłowym jest za mało pieniędzy."""


def przelej(db, z_konta, na_konto, kwota):
    raise NotImplementedError
