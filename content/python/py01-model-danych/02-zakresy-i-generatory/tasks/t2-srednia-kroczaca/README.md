# Średnia krocząca w domknięciu

Dashboard pokazuje średni czas odpowiedzi z ostatnich `n` zapytań. Napisz funkcję
`stworz_srednia_kroczaca(n)`, która zwraca **funkcję** `dodaj(x)`. Każde wywołanie `dodaj(x)` dopisuje pomiar
i zwraca średnią z ostatnich `n` pomiarów (albo ze wszystkich, jeśli było ich mniej niż `n`).

```python
dodaj = stworz_srednia_kroczaca(3)
dodaj(10)    # 10.0          (10)
dodaj(20)    # 15.0          (10, 20)
dodaj(30)    # 20.0          (10, 20, 30)
dodaj(40)    # 30.0          (20, 30, 40)

inna = stworz_srednia_kroczaca(2)   # osobny, niezależny stan
inna(1)      # 1.0
```

Zasady:
- Stan (ostatnie pomiary) ma żyć w domknięciu, bez zmiennych globalnych. Dwie funkcje utworzone przez dwa
  wywołania `stworz_srednia_kroczaca` nie mogą na siebie wpływać.
- Dla `n < 1` funkcja `stworz_srednia_kroczaca` rzuca `ValueError`.
- Pomiary w testach są liczbami całkowitymi, wynik ma być typu `float`.

Wymagana złożoność: `dodaj` działa w czasie O(1), niezależnie od `n`. Pamięć: O(n).
