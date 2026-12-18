# Słownik z licznikiem prefiksów

Napisz klasę `SlownikPrefiksow`, która przechowuje **zbiór** słów (napisów z małych liter) i obsługuje:
- `dodaj(slowo)`: dodaje słowo; ponowne dodanie tego samego słowa nic nie zmienia,
- `zawiera(slowo)`: `True`, jeśli dokładnie to słowo zostało dodane,
- `ile_z_prefiksem(prefiks)`: liczba różnych dodanych słów, które zaczynają się od `prefiks`
  (słowo jest swoim własnym prefiksem; pusty prefiks pasuje do każdego słowa).

```python
s = SlownikPrefiksow()
s.dodaj("kot"); s.dodaj("kotlet"); s.dodaj("koza"); s.dodaj("kot")
s.zawiera("kot")          # True
s.zawiera("ko")           # False (to tylko prefiks)
s.ile_z_prefiksem("ko")   # 3
s.ile_z_prefiksem("kot")  # 2 („kot” i „kotlet”)
s.ile_z_prefiksem("pies") # 0
s.ile_z_prefiksem("")     # 3
```

Docelowo każda operacja w O(L), gdzie L to długość słowa albo prefiksu, niezależnie od liczby słów
w słowniku. Przeglądanie wszystkich słów przy każdym pytaniu jest za wolne.
