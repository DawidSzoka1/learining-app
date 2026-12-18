---
id: a05-stos.l01
title: "Stos"
estimated_minutes: 75
objectives:
  - "Używam listy Pythona jako stosu (append, pop, [-1]) i wiem, które operacje są O(1), a które O(n)"
  - "Rozpoznaję zadania na stos: dopasowywanie par, cofanie, zagnieżdżenie, następny większy element"
  - "Uzasadniam, dlaczego pętla while wewnątrz for na stosie monotonicznym daje razem O(n)"
---

**Cel lekcji:** umieć użyć zwykłej listy jako stosu i rozpoznać zadania, w których liczy się „ostatni
otwarty, pierwszy zamknięty”.

## Teoria

**Stos (stack)** to struktura, do której dokładasz i z której zabierasz zawsze z tej samej strony, z góry.
Ostatni włożony element wychodzi pierwszy: **LIFO (last in, first out)**. Jak stos talerzy.

Gdzie to spotkasz: stos wywołań funkcji (call stack) i traceback w Pythonie, przycisk „cofnij” (undo),
historia „wstecz” w przeglądarce, parsery i kompilatory, przechodzenie drzewa w głąb bez rekurencji.

W Pythonie stos to zwykła lista. Wierzch stosu to koniec listy.

```python
stos = []
stos.append(5)     # połóż na wierzch
stos.append(8)
stos[-1]           # 8, podgląd wierzchu bez zdejmowania
stos.pop()         # 8, zdejmij z wierzchu
if stos:           # czy stos jest niepusty
    ...
```

| Operacja | Czas | Uwaga |
|---|---|---|
| `stos.append(x)` | O(1) | zamortyzowane |
| `stos.pop()` | O(1) | z końca listy |
| `stos[-1]` | O(1) | podgląd wierzchu |
| `len(stos)`, `if stos` | O(1) | |
| `stos.pop(0)`, `stos.insert(0, x)` | O(n) | to nie jest operacja stosu, przesuwa wszystkie elementy |
| szukanie elementu w środku | O(n) | stos nie służy do szukania |

Rzeczy do zapamiętania:
- Zanim zrobisz `stos.pop()` albo `stos[-1]`, sprawdź, czy stos nie jest pusty. Pusta lista rzuca
  `IndexError`.
- Na stosie możesz trzymać nie tylko wartości, ale i krotki, np. `(wartosc, indeks)` albo `(nazwa, czas)`.
  Często indeks jest cenniejszy niż sama wartość.
- Na końcu pętli zapytaj: czy coś zostało na stosie? Resztki na stosie to często osobny przypadek.
- Każdy element wchodzi na stos raz i schodzi najwyżej raz. Nawet jeśli w środku pętli jest `while`, które
  zdejmuje elementy, łączny koszt może być O(n), a nie O(n²).
- Rekurencja to też stos, tylko schowany. Każde wywołanie rekurencyjne da się zamienić na jawny stos.

## Sprawdź się

:::code_output{id=stos-kolejnosc}
code: |
  stos = []
  stos.append(1)
  stos.append(2)
  stos.append(3)
  stos.pop()
  stos.append(4)
  print(stos.pop(), stos[-1])
answer: "4 2"
distractors: ["3 4", "4 3", "1 2"]
why: "Po trzech `append` i jednym `pop` na stosie są 1 i 2. Potem wchodzi 4 i ona schodzi pierwsza (LIFO). Na wierzchu zostaje 2."
:::

:::true_false{id=pop-pusty}
statement: "`[].pop()` zwraca `None`, więc pętla `while stos.pop():` sama zatrzyma się na pustym stosie."
answer: false
why: "`pop()` na pustej liście rzuca `IndexError: pop from empty list`. Przed `pop()` i `[-1]` sprawdzaj `if stos:`."
:::

:::quiz_single{id=zlozonosc-insert-zero}
question: "Jaka jest złożoność czasowa tej funkcji dla napisu o długości n?"
code: |
  def odwroc(napis):
      stos = []
      for z in napis:
          stos.insert(0, z)
      return "".join(stos)
language: python
options:
  - {text: "O(n²)", correct: true, why: "`insert(0, z)` przesuwa wszystkie elementy listy, czyli kosztuje O(długość). Razem 1 + 2 + ... + n = O(n²)."}
  - {text: "O(n)", correct: false, why: "Tak byłoby z `append` na końcu listy. Wstawianie na początek listy Pythona nie jest O(1)."}
  - {text: "O(n log n)", correct: false, why: "Nic tu nie dzieli danych na pół. Każde wstawienie kosztuje tyle, ile elementów już jest na liście."}
explanation: "Wierzch stosu trzymaj na końcu listy. Wtedy `append` i `pop()` są O(1)."
:::

:::quiz_single{id=zlozonosc-monotoniczny}
question: "Lista `a` ma n elementów. Jaka jest łączna złożoność czasowa tej pętli?"
code: |
  stos = []
  for x in a:
      while stos and stos[-1] < x:
          stos.pop()
      stos.append(x)
language: python
options:
  - {text: "O(n)", correct: true, why: "Każdy element wchodzi na stos raz i schodzi najwyżej raz. Wszystkie obroty pętli `while` razem to najwyżej n zdjęć."}
  - {text: "O(n²)", correct: false, why: "Jedno `while` może zdjąć wiele elementów, ale elementu raz zdjętego nie da się zdjąć drugi raz. Suma po całej pętli to najwyżej n."}
  - {text: "O(n log n)", correct: false, why: "Nie ma tu sortowania ani dzielenia na pół. Liczymy łączną liczbę `append` i `pop`."}
:::

:::code_output{id=stos-monotoniczny-wynik}
code: |
  stos = []
  for x in [5, 3, 4, 1, 2]:
      while stos and stos[-1] < x:
          stos.pop()
      stos.append(x)
  print(stos)
answer: "[5, 4, 2]"
distractors: ["[5, 4, 3, 2, 1]", "[2, 4, 5]", "[5, 3, 4, 1, 2]"]
why: "Nowa wartość zdejmuje z wierzchu wszystkie mniejsze. 4 zdejmuje 3, a 2 zdejmuje 1. Na stosie zostają wartości nierosnące od dołu do góry."
:::

:::quiz_single{id=pamiec-rekurencja}
question: "Jaka jest dodatkowa pamięć tej funkcji dla listy o n elementach?"
code: |
  def suma(lista, i=0):
      if i == len(lista):
          return 0
      return lista[i] + suma(lista, i + 1)
language: python
options:
  - {text: "O(n), bo na stosie wywołań jest naraz n + 1 ramek", correct: true, why: "Żadne wywołanie nie kończy się, zanim nie skończą się głębsze. Przy domyślnym limicie rekurencji (1000) lista z kilkoma tysiącami elementów kończy się `RecursionError`."}
  - {text: "O(1), bo funkcja nie tworzy żadnej listy", correct: false, why: "Każde wywołanie zajmuje ramkę na stosie wywołań. To pamięć, choć nie widać jej w kodzie."}
  - {text: "O(log n)", correct: false, why: "Głębokość rekurencji to n, bo każde wywołanie przesuwa indeks tylko o 1."}
:::

:::quiz_single{id=pamiec-nawiasy}
question: "Jaka jest dodatkowa pamięć tej funkcji w najgorszym przypadku (napis o długości n)?"
code: |
  def poprawne(t):
      stos = []
      for z in t:
          if z == "(":
              stos.append(z)
          elif not stos:
              return False
          else:
              stos.pop()
      return not stos
language: python
options:
  - {text: "O(n)", correct: true, why: "Dla napisu złożonego z samych `(` na stosie ląduje n elementów."}
  - {text: "O(1)", correct: false, why: "Stos rośnie razem z liczbą otwartych nawiasów. O(1) da się osiągnąć dopiero, gdy zamienisz stos na licznik."}
  - {text: "O(log n)", correct: false, why: "Nic tu nie dzieli danych na pół. Rozmiar stosu to liczba otwartych, niezamkniętych nawiasów."}
explanation: "Przy jednym rodzaju nawiasów stos zawiera same `(`, więc wystarczy licznik i pamięć O(1). Przy kilku rodzajach trzeba pamiętać, które są otwarte, i potrzebny jest stos."
:::

:::find_bug{id=nawiasy-resztki}
question: "Funkcja ma sprawdzać, czy nawiasy są poprawnie sparowane. Dla `\"(())\"` zwraca `True`, ale dla `\"((\"` i `\"(()\"` też zwraca `True`. Gdzie jest błąd?"
code: |
  def poprawne(tekst):
      para = {")": "(", "]": "[", "}": "{"}
      stos = []
      for z in tekst:
          if z in "([{":
              stos.append(z)
          elif z in para:
              if not stos or stos.pop() != para[z]:
                  return False
      return True
bug_lines: [10]
fix: "return not stos"
why: "Pętla sprawdza tylko, czy każdy zamykający pasuje. Nawiasy otwarte i nigdy niezamknięte zostają na stosie. Wynik jest poprawny tylko wtedy, gdy stos jest na końcu pusty."
:::

:::find_bug{id=onp-kolejnosc}
question: "Liczenie wyrażenia z operatorem na końcu. Dla `[\"2\", \"3\", \"+\"]` wynik jest dobry (5), ale `[\"10\", \"2\", \"-\"]` daje -8 zamiast 8, a `[\"10\", \"2\", \"/\"]` daje 0 zamiast 5. Gdzie jest błąd?"
code: |
  def oblicz(tokeny):
      stos = []
      for t in tokeny:
          if t in ("+", "-", "*", "/"):
              lewa = stos.pop()
              prawa = stos.pop()
              if t == "+":
                  stos.append(lewa + prawa)
              elif t == "-":
                  stos.append(lewa - prawa)
              elif t == "*":
                  stos.append(lewa * prawa)
              else:
                  stos.append(int(lewa / prawa))
          else:
              stos.append(int(t))
      return stos[-1]
bug_lines: [5, 6]
fix: "prawa = stos.pop(), a dopiero potem lewa = stos.pop()"
why: "Na wierzchu stosu leży argument dodany później, czyli prawy. Przy `+` i `*` kolejność nie ma znaczenia, dlatego błąd widać dopiero przy `-` i `/`."
:::

:::match{id=koszty-operacji}
question: "Dopasuj operację na liście `stos` z n elementami do jej kosztu."
pairs:
  - {left: "`stos.append(x)`", right: "O(1) zamortyzowane"}
  - {left: "`stos.pop(0)`", right: "O(n)"}
  - {left: "`stos.pop()`", right: "O(1)"}
  - {left: "`sorted(stos)`", right: "O(n log n)"}
explanation: "Operacje na końcu listy są tanie. Operacje na początku przesuwają wszystkie elementy."
:::

:::flashcard{id=kiedy-stos}
front: "Po czym poznać, że zadanie da się rozwiązać stosem?"
back: "Coś otwierasz i zamykasz w odwrotnej kolejności (nawiasy, wywołania funkcji, katalogi, cofanie zmian), albo dla każdego elementu szukasz najbliższego elementu większego lub mniejszego (stos monotoniczny). Kluczowe pytanie: czy obsługuję zawsze ostatni otwarty element?"
:::


## Praktyka

Zadania robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.
Limit: 25 min na zadanie. Najpierw rozpisz przykład na kartce, potem pisz kod.

:::task{ref=tasks/t1-nawiasy-poprawne}
:::

:::task{ref=tasks/t2-uprosc-sciezke}
:::

:::task{ref=tasks/t3-oblicz-przyrostkowe}
:::

:::task{ref=tasks/t4-rejestr}
:::

:::task{ref=tasks/t5-do-wiekszego}
:::

:::task{ref=tasks/t6-czas-wlasny}
:::

## Do zeszytu

- Co znaczy LIFO i jak zrobić stos ze zwykłej listy w Pythonie?
- Dlaczego `lista.pop()` kosztuje O(1), a `lista.pop(0)` kosztuje O(n)?
- Gdzie w działającym programie jest stos, którego nie widać w kodzie?
- Co się stanie, gdy zrobisz `pop()` na pustej liście, i jak się przed tym chronić?

### Po rozwiązaniu zadań
- Zadanie 4: co dokładnie trzymasz obok pomiarów, żeby `minimum()` działało w O(1) także po usunięciu?
- Zadanie 5: w jakim porządku są wartości na stosie i dlaczego cała funkcja to O(n), mimo pętli `while`
  w pętli `for`?

## Po angielsku (2 min, na głos)

Wyjaśnij rozwiązanie zadania 1. Zwroty: *"I push every opening bracket onto a stack"*, *"When I see a closing
bracket, I check that it matches the top of the stack"*, *"At the end the stack must be empty"*.
