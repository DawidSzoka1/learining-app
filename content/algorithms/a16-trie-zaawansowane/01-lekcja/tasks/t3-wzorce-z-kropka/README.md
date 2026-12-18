# Wyszukiwanie z kropką

Napisz klasę `SlownikWzorcow` z dwiema metodami:
- `dodaj(slowo)`: dodaje słowo z małych liter,
- `pasuje(wzorzec)`: `True`, jeśli któreś dodane słowo pasuje do wzorca. Wzorzec składa się z małych liter
  i kropek. Kropka pasuje do **dokładnie jednej** dowolnej litery, a litera tylko do siebie. Słowo musi mieć
  tę samą długość co wzorzec.

```python
s = SlownikWzorcow()
s.dodaj("kot"); s.dodaj("kit"); s.dodaj("koza")
s.pasuje("k.t")    # True  („kot” i „kit”)
s.pasuje("...")    # True
s.pasuje("..")     # False (nie ma słowa o długości 2)
s.pasuje("ko.a")   # True
s.pasuje("k..")    # True
s.pasuje("p..")    # False
s.pasuje("kot.")   # False (kropka musi pasować do litery, a „kot” ma 3 litery)
```

Docelowo `dodaj` w O(L), a `pasuje` dla wzorca bez kropek w O(L). Kropki rozgałęziają wyszukiwanie, ale
tylko po literach, które naprawdę występują na danej pozycji pod wspólnym prefiksem. Porównywanie wzorca
z każdym słowem po kolei jest za wolne.
