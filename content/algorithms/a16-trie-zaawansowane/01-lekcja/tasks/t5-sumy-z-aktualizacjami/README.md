# Sumy na przedziałach ze zmianami

Panel pokazuje ruch na `n` serwerach. Napisz klasę `SumyPrzedzialow`:
- `SumyPrzedzialow(liczby)`: tworzy strukturę z listy liczb całkowitych (nie zmieniaj przekazanej listy),
- `zmien(i, wartosc)`: ustawia element o indeksie `i` na `wartosc`,
- `suma(lewy, prawy)`: zwraca sumę elementów o indeksach od `lewy` do `prawy` **włącznie**
  (`0 <= lewy <= prawy < n`).

```python
s = SumyPrzedzialow([5, 2, 7, 1, 3])
s.suma(0, 4)    # 18
s.suma(1, 3)    # 10
s.zmien(2, 0)
s.suma(1, 3)    # 3
s.suma(2, 2)    # 0
```

Docelowo `zmien` i `suma` w O(log n), a konstruktor w O(n) albo O(n log n). Liczenie sumy pętlą po
przedziale (O(n) na pytanie) albo przeliczanie sum prefiksowych po każdej zmianie (O(n) na zmianę) jest
za wolne, gdy zmian i pytań jest dużo.
