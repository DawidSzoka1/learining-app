# Autouzupełnianie komend

Napisz klasę `Podpowiadacz`. Konstruktor dostaje listę słów (napisy z małych liter, mogą się powtarzać).
Metoda `podpowiedz(prefiks)` zwraca listę **najwyżej 3** różnych słów, które zaczynają się od `prefiks`,
w kolejności alfabetycznej (najmniejsze leksykograficznie). Jeśli takich słów nie ma, zwraca `[]`.
Słowo równe prefiksowi też się liczy. Konstruktor nie może zmieniać przekazanej listy.

```python
p = Podpowiadacz(["status", "stash", "start", "show", "stage", "switch", "stash"])
p.podpowiedz("st")      # ["stage", "start", "stash"]
p.podpowiedz("sta")     # ["stage", "start", "stash"]
p.podpowiedz("stat")    # ["status"]
p.podpowiedz("sh")      # ["show"]
p.podpowiedz("x")       # []
p.podpowiedz("")        # ["show", "stage", "start"]
```

Docelowo jedno wywołanie `podpowiedz` kosztuje O(L + 3 · D) albo O(L · log n + 3 · D), gdzie L to długość
prefiksu, D to długość najdłuższego słowa, a n to liczba słów. Przeglądanie wszystkich słów przy każdym
wywołaniu jest za wolne. Konstruktor może działać w O(n · D · log n).
