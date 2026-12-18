# Testy, które łapią błędy

Tym razem nie implementujesz funkcji, tylko piszesz dla niej testy. Kolega napisał kilka wersji funkcji
`mediana` i większość jest zepsuta. Twoje testy mają przepuścić wersje poprawne i odrzucić zepsute.

## Specyfikacja funkcji `mediana(liczby)`

- `liczby` to lista liczb (`int` lub `float`), w dowolnej kolejności, mogą być ujemne i mogą się powtarzać.
- Dla listy o nieparzystej długości zwraca środkowy element po posortowaniu: `mediana([3, 1, 2]) == 2`.
- Dla listy o parzystej długości zwraca średnią arytmetyczną dwóch środkowych elementów po posortowaniu:
  `mediana([4, 1, 3, 2]) == 2.5`.
- Dla pustej listy rzuca `ValueError`.
- **Nie zmienia** przekazanej listy.

## Co masz napisać

Funkcję `sprawdz(mediana)`, która dostaje implementację jako argument:
- jeśli implementacja jest zgodna ze specyfikacją, `sprawdz` kończy się normalnie (nic nie zwraca),
- jeśli nie jest, `sprawdz` kończy się wyjątkiem. Najprościej: używaj zwykłych `assert`, tak jak w teście.

```python
def sprawdz(mediana):
    assert mediana([3, 1, 2]) == 2
    ...
```

Zestaw testów zadania wywoła `sprawdz` na kilku poprawnych implementacjach (wszystkie muszą przejść) i na
kilkunastu zepsutych (każda musi zostać odrzucona). Testy publiczne pokazują dwie zepsute wersje. Pozostałe są
ukryte, więc musisz sam pomyśleć, co może pójść źle: przejdź specyfikację zdanie po zdaniu i dla każdego zdania
napisz przypadek, który je sprawdza.

Wskazówki techniczne:
- Do sprawdzenia wyjątku możesz użyć `pytest.raises(ValueError)` albo `try`/`except`.
- Poprawna implementacja może zwrócić `2` albo `2.0`, obie wartości są równe według `==`. Nie sprawdzaj typu wyniku.
- Nie zakładaj nic o komunikacie wyjątku.
