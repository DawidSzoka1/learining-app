# Wersja jako klucz słownika

Narzędzie do wdrożeń trzyma wersje pakietów, np. `1.4.2`. Napisz klasę `Wersja`, która zachowuje się jak
porządna wartość: da się ją porównać, posortować i użyć jako klucza słownika.

```python
w = Wersja(1, 4, 2)
w.major, w.minor, w.patch          # (1, 4, 2)
Wersja.z_napisu("1.4.2") == w      # True
Wersja(1, 10, 0) > Wersja(1, 9, 5) # True (liczbowo, nie jak napisy!)
repr(w)                            # 'Wersja(1, 4, 2)'
str(w)                             # '1.4.2'
{w: "stabilna"}[Wersja(1, 4, 2)]   # 'stabilna'
sorted([Wersja(2, 0, 0), Wersja(1, 4, 2)])[0]   # Wersja(1, 4, 2)
```

Wymagania:
- `Wersja(major, minor, patch)`: trzy liczby całkowite dostępne jako atrybuty `major`, `minor`, `patch`.
- `Wersja.z_napisu(napis)`: metoda klasy, która tworzy obiekt z napisu `"major.minor.patch"`. Jeśli napis nie
  składa się z dokładnie trzech nieujemnych liczb całkowitych rozdzielonych kropkami, rzuca `ValueError`
  (np. dla `"1.2"`, `"1.2.3.4"`, `"1.x.3"`, `"1.-2.3"`, `""`).
- Równość: dwie wersje są równe, gdy mają równe trzy liczby. Porównanie z obiektem innego typu
  (`Wersja(1, 0, 0) == "1.0.0"`) ma dać `False`, bez wyjątku.
- Hash zgodny z równością: równe wersje to jeden klucz słownika i jeden element zbioru.
- Porządek: działają `<`, `<=`, `>`, `>=`, porównanie idzie po kolei: major, potem minor, potem patch.
- `repr(w)` zwraca `Wersja(1, 4, 2)`, a `str(w)` zwraca `1.4.2`.
- Obiekt jest niemutowalny: `w.major = 5` rzuca `AttributeError`. (Dzięki temu hash nie zmieni się, gdy obiekt
  siedzi w słowniku.)
