"""Idea: każda funkcja to jedno zapytanie. Wartość zamówienia liczymy w podzapytaniu z LEFT JOIN do pozycji
i COALESCE, żeby zamówienie bez pozycji miało 0 zamiast NULL (i nie wypadło z AVG). Klienci bez zamówień to
anti-join. Najlepszy w mieście: wydatki na klienta w podzapytaniu, potem ROW_NUMBER() w oknie per miasto.
Czas: zależny od planu zapytania, przy indeksach na kluczach obcych ok. O(n log n), pamięć: O(wynik)."""
import sqlite3

WARTOSC_ZAMOWIEN = """
    SELECT z.id, z.klient_id, z.data, COALESCE(SUM(p.ilosc * pr.cena), 0) AS wartosc
    FROM zamowienia z
    LEFT JOIN pozycje p ON p.zamowienie_id = z.id
    LEFT JOIN produkty pr ON pr.id = p.produkt_id
    GROUP BY z.id
"""


def przychod_wg_kategorii(db):
    return db.execute(
        """
        SELECT pr.kategoria, SUM(p.ilosc * pr.cena) AS przychod
        FROM pozycje p JOIN produkty pr ON pr.id = p.produkt_id
        GROUP BY pr.kategoria
        ORDER BY przychod DESC, pr.kategoria ASC
        """
    ).fetchall()


def klienci_bez_zamowien(db):
    wiersze = db.execute(
        """
        SELECT k.id FROM klienci k
        WHERE NOT EXISTS (SELECT 1 FROM zamowienia z WHERE z.klient_id = k.id)
        ORDER BY k.id
        """
    ).fetchall()
    return [w[0] for w in wiersze]


def srednia_wartosc_zamowienia(db, od, do):
    (srednia,) = db.execute(
        f"SELECT ROUND(AVG(wartosc), 2) FROM ({WARTOSC_ZAMOWIEN}) WHERE data BETWEEN ? AND ?",
        (od, do),
    ).fetchone()
    return srednia


def najlepszy_w_miescie(db):
    wiersze = db.execute(
        f"""
        SELECT miasto, klient_id, wydatki FROM (
            SELECT k.miasto, k.id AS klient_id, SUM(w.wartosc) AS wydatki,
                   ROW_NUMBER() OVER (PARTITION BY k.miasto
                                      ORDER BY SUM(w.wartosc) DESC, k.id ASC) AS nr
            FROM klienci k JOIN ({WARTOSC_ZAMOWIEN}) w ON w.klient_id = k.id
            WHERE k.miasto IS NOT NULL
            GROUP BY k.id
            HAVING SUM(w.wartosc) > 0
        )
        WHERE nr = 1
        """
    ).fetchall()
    return {miasto: (kid, wydatki) for miasto, kid, wydatki in wiersze}
