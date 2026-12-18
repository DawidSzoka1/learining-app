# Autouzupełnianie zapytań

Budujesz pole wyszukiwania w serwisie z kursami programowania. Gdy użytkownik wpisuje początek zapytania,
pod polem mają się pojawić **3 najpopularniejsze** wcześniejsze zapytania zaczynające się od tego tekstu.
Popularność zmienia się na bieżąco (każde wyszukanie zwiększa licznik), a moderator może usunąć frazę
(np. obraźliwą). Podpowiedzi muszą przychodzić natychmiast, także przy dziesiątkach tysięcy fraz.

## Operacje

Napisz klasę:

```python
class Autouzupelnianie:
    def __init__(self) -> None
    def dodaj(self, fraza: str, ile: int = 1) -> None
    def usun(self, fraza: str) -> None
    def podpowiedzi(self, prefiks: str) -> list[str]
```

- `dodaj(fraza, ile)`: zwiększa częstość frazy o `ile` (fraza, której jeszcze nie było, ma częstość 0).
- `usun(fraza)`: usuwa frazę całkowicie, jej częstość wraca do 0. Usunięcie nieistniejącej frazy nic nie robi.
  Późniejsze `dodaj` tej frazy liczy od zera.
- `podpowiedzi(prefiks)`: zwraca **nową listę** najwyżej 3 fraz o częstości > 0, które zaczynają się od `prefiks`
  (fraza równa prefiksowi też się liczy). Kolejność: większa częstość pierwsza; przy remisie fraza mniejsza
  w zwykłym porównaniu napisów Pythona (`"pip" < "python"`, `"python" < "python dict"`). Pusty prefiks pasuje
  do wszystkich fraz.

## Przykład

```python
a = Autouzupelnianie()
a.dodaj("python", 5)
a.dodaj("pytest", 3)
a.dodaj("pandas", 3)
a.dodaj("pip")
a.podpowiedzi("p")     # ["python", "pandas", "pytest"]   (remis 3: "pandas" < "pytest")
a.podpowiedzi("py")    # ["python", "pytest"]
a.podpowiedzi("java")  # []
a.dodaj("pip", 4)      # pip ma teraz 5, tyle co python
a.podpowiedzi("p")     # ["pip", "python", "pandas"]
a.usun("python")
a.podpowiedzi("py")    # ["pytest"]
a.podpowiedzi("")      # ["pip", "pandas", "pytest"]
a.dodaj("python")      # znowu od zera: częstość 1
a.podpowiedzi("pyt")   # ["pytest", "python"]
```

## Ograniczenia

| wielkość | zakres |
|---|---|
| liczba operacji `q` | 1 ≤ q ≤ 100 000 |
| liczba różnych fraz `D` | 1 ≤ D ≤ 20 000 |
| długość frazy `L` | 1 ≤ L ≤ 30, małe litery (także polskie), cyfry i spacje |
| długość prefiksu | 0 ≤ \|prefiks\| ≤ 30 |
| `ile` | 1 ≤ ile ≤ 10^9 |

Zapytania często mają bardzo krótkie prefiksy (0–3 znaki), które pasują do tysięcy fraz.

## Wymagania

- **Czas:** `podpowiedzi` niezależnie od liczby pasujących fraz (koszt zależny od długości prefiksu),
  `dodaj` i `usun` zależne od długości frazy, a nie od `D`. Cały ciąg 100 000 operacji poniżej ok. 1 s
  w Pythonie. Przeglądanie wszystkich fraz przy każdym zapytaniu nie zmieści się w limicie.
- **Pamięć:** O(S) dodatkowej pamięci, gdzie S to suma długości różnych fraz. Pamięć **nie może rosnąć**
  z liczbą wywołań `dodaj` tej samej frazy (test: 3000 fraz i 60 000 aktualizacji ma się zmieścić w 25 MB).

Testy ukryte porównują wyniki z prostą wersją wzorcową (słownik i sortowanie) na losowych ciągach operacji,
sprawdzają przypadki brzegowe (usuwanie, remisy, fraza będąca prefiksem innej, kopia zwracanej listy) oraz czas
i szczyt pamięci.

## Jak pracować

```bash
learn task get p03-autouzupelnianie
learn task test p03-autouzupelnianie
learn task submit p03-autouzupelnianie
```
