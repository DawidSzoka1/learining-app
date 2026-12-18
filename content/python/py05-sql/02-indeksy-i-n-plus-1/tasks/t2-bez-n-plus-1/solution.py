"""Idea: jedno zapytanie z LEFT JOIN zwraca wiersze (autor, książka) już w docelowej kolejności: po imieniu
i id autora, potem po roku i id książki. W Pythonie grupujemy kolejne wiersze tego samego autora. LEFT JOIN
zachowuje autorów bez książek (kolumny książki to wtedy NULL / None).
Czas: jedno zapytanie + O(n) w Pythonie, pamięć: O(n), gdzie n = liczba wierszy wyniku."""
import sqlite3


def autorzy_z_ksiazkami(db):
    wiersze = db.execute(
        """
        SELECT a.id, a.imie, k.id, k.tytul, k.rok
        FROM autorzy a
        LEFT JOIN ksiazki k ON k.autor_id = a.id
        ORDER BY a.imie, a.id, k.rok, k.id
        """
    )
    wynik = []
    for aid, imie, kid, tytul, rok in wiersze:
        if not wynik or wynik[-1]["id"] != aid:
            wynik.append({"id": aid, "imie": imie, "ksiazki": []})
        if kid is not None:
            wynik[-1]["ksiazki"].append((tytul, rok))
    return wynik
