---
id: a08-linked-list.l01
title: "Lista jednokierunkowa (linked list)"
estimated_minutes: 75
objectives:
  - "Przepinam wskaźniki nastepny bez gubienia reszty listy i używam węzła-wartownika"
  - "Stosuję wolny i szybki wskaźnik (środek listy, wykrywanie pętli) oraz dwa wskaźniki ze stałym odstępem"
  - "Porównuję koszty operacji na liście jednokierunkowej i na list w Pythonie, także ukryty koszt rekurencji"
---

**Cel lekcji:** umieć przepinać wskaźniki `nastepny` tak, żeby niczego nie zgubić, i rozwiązać pierwsze 2 zadania na
liście jednokierunkowej.

## Teoria

**Lista jednokierunkowa (singly linked list)** to łańcuch węzłów. Każdy węzeł ma wartość i odnośnik do
następnego węzła. Ostatni węzeł wskazuje na `None`. Całą listę trzymasz przez pierwszy węzeł, czyli
**głowę** (head). Pusta lista to `None`.

```python
class Wezel:
    def __init__(self, wartosc, nastepny=None):
        self.wartosc = wartosc
        self.nastepny = nastepny

# lista 1 -> 2 -> 3
glowa = Wezel(1, Wezel(2, Wezel(3)))

wezel = glowa
while wezel is not None:      # przejście po całej liście
    print(wezel.wartosc)
    wezel = wezel.nastepny
```

Gdzie to spotkasz: `collections.deque` w Pythonie (lista dwukierunkowa bloków), cache LRU (lista
dwukierunkowa plus słownik), kolejki w jądrze systemu, łańcuchy w tablicy haszującej, blockchain
(każdy blok wskazuje poprzedni). Na rozmowach to klasyk, bo dobrze pokazuje, czy panujesz nad wskaźnikami.

W odróżnieniu od listy Pythona (tablicy) nie ma tu indeksów. Żeby dojść do k-tego węzła, trzeba przejść k
kroków.

| Operacja | Lista jednokierunkowa | `list` w Pythonie |
|---|---|---|
| dostęp do k-tego elementu | O(k) | O(1) |
| wstawienie / usunięcie na początku | O(1) | O(n) |
| wstawienie / usunięcie za węzłem, który już masz | O(1) | O(n) |
| szukanie wartości | O(n) | O(n) |
| długość | O(n), trzeba policzyć | O(1) |

Rzeczy do zapamiętania:
- Zanim nadpiszesz `wezel.nastepny`, zapamiętaj starą wartość w zmiennej. Inaczej reszta listy przepada.
- Zawsze sprawdzaj `wezel is not None`, zanim sięgniesz po `wezel.nastepny`. Najczęstszy błąd to
  `AttributeError: 'NoneType' object has no attribute 'nastepny'`.
- **Węzeł-wartownik (dummy node):** sztuczny węzeł przed głową, np. `atrapa = Wezel(0, glowa)`. Dzięki niemu
  usuwanie albo zmiana pierwszego węzła nie jest osobnym przypadkiem. Na końcu zwracasz `atrapa.nastepny`.
- Narysuj na kartce 3–4 węzły i strzałki. Przepinanie wskaźników prawie zawsze łatwiej najpierw rozrysować.
- Sprawdź przypadki: pusta lista, jeden węzeł, dwa węzły, operacja na pierwszym i na ostatnim węźle.

## Sprawdź się

:::code_output{id=przepiecie}
code: |
  class Wezel:
      def __init__(self, wartosc, nastepny=None):
          self.wartosc = wartosc
          self.nastepny = nastepny

  g = Wezel(1, Wezel(2, Wezel(3)))
  g.nastepny = g.nastepny.nastepny
  w, wynik = g, []
  while w is not None:
      wynik.append(w.wartosc)
      w = w.nastepny
  print(wynik)
answer: "[1, 3]"
distractors: ["[1, 2]", "[2, 3]", "[1, 2, 3]"]
why: "`g.nastepny.nastepny` to węzeł 3. Węzeł 1 wskazuje teraz na 3, więc 2 wypada z listy. Tak usuwa się węzeł, mając jego poprzednika."
:::

:::quiz_single{id=dostep-k}
question: "Masz głowę listy jednokierunkowej z n węzłami. Ile kosztuje odczytanie wartości k-tego węzła?"
options:
  - {text: "O(k)", correct: true, why: "Nie ma indeksów. Trzeba przejść k razy po `nastepny` od głowy."}
  - {text: "O(1)", correct: false, why: "Tak jest w `list` Pythona, która trzyma elementy w tablicy. W liście węzłów nie da się skoczyć od razu do k-tego."}
  - {text: "O(log n)", correct: false, why: "Lista nie jest drzewem i nie da się w niej dzielić przedziału na pół bez przechodzenia po węzłach."}
:::

:::find_bug{id=odwroc-zgubiona-reszta}
question: "Odwracanie listy. Dla `[1, 2, 3]` funkcja zwraca listę `[1]`, a węzły 2 i 3 przepadają. Gdzie jest błąd?"
code: |
  def odwroc(glowa):
      poprzedni = None
      biezacy = glowa
      while biezacy is not None:
          biezacy.nastepny = poprzedni
          poprzedni = biezacy
          biezacy = biezacy.nastepny
      return poprzedni
bug_lines: [5, 7]
fix: "przed linią 5 zapamiętaj nastepny = biezacy.nastepny, a w linii 7 napisz biezacy = nastepny"
why: "Linia 5 nadpisuje `biezacy.nastepny` wartością `None`, zanim ktoś zapamiętał dalszą część listy. Linia 7 czyta już nowy wskaźnik, więc pętla kończy się po pierwszym węźle."
:::

:::find_bug{id=srodek-parzysty}
question: "Szukanie środka listy. Dla `[1, 2, 3]` funkcja zwraca 2, a dla `[1, 2, 3, 4, 5]` zwraca 3, ale dla `[1, 2]` i `[1, 2, 3, 4]` rzuca `AttributeError: 'NoneType' object has no attribute 'nastepny'`. Gdzie jest błąd?"
code: |
  def srodkowy(glowa):
      if glowa is None:
          return None
      wolny = szybki = glowa
      while szybki.nastepny is not None:
          wolny = wolny.nastepny
          szybki = szybki.nastepny.nastepny
      return wolny.wartosc
bug_lines: [5]
fix: "while szybki is not None and szybki.nastepny is not None:"
why: "Przy parzystej długości szybki wskaźnik przeskakuje za ostatni węzeł i staje się `None`. Warunek pętli sięga wtedy po `None.nastepny`. Trzeba najpierw sprawdzić, czy `szybki` w ogóle istnieje."
:::

:::quiz_single{id=czas-dopisywanie}
question: "Budujesz listę z n wartości, dopisując każdą na koniec tą funkcją. Jaki jest łączny czas?"
code: |
  def dopisz(glowa, x):
      if glowa is None:
          return Wezel(x)
      w = glowa
      while w.nastepny is not None:
          w = w.nastepny
      w.nastepny = Wezel(x)
      return glowa

  glowa = None
  for x in range(n):
      glowa = dopisz(glowa, x)
language: python
options:
  - {text: "O(n²)", correct: true, why: "Każde dopisanie przechodzi całą dotychczasową listę: 0 + 1 + ... + (n - 1) kroków, czyli O(n²)."}
  - {text: "O(n)", correct: false, why: "Tak byłoby, gdybyś trzymał wskaźnik na ogon (ostatni węzeł) i dopisywał za nim w O(1)."}
  - {text: "O(n log n)", correct: false, why: "Nic tu nie dzieli danych na pół. Szukanie końca kosztuje tyle, ile węzłów już jest."}
:::

:::quiz_single{id=pamiec-rekurencyjne-odwracanie}
question: "Jaka jest dodatkowa pamięć tego rekurencyjnego odwracania listy o n węzłach?"
code: |
  def odwroc(w):
      if w is None or w.nastepny is None:
          return w
      nowa = odwroc(w.nastepny)
      w.nastepny.nastepny = w
      w.nastepny = None
      return nowa
language: python
options:
  - {text: "O(n)", correct: true, why: "Głębokość rekurencji to n, więc na stosie wywołań jest naraz n ramek. Dla 5000 węzłów Python z domyślnym limitem rzuca `RecursionError`."}
  - {text: "O(1)", correct: false, why: "Funkcja nie tworzy nowych węzłów, ale każde wywołanie zajmuje ramkę na stosie wywołań. Wersja z pętlą i trzema zmiennymi ma O(1)."}
  - {text: "O(log n)", correct: false, why: "Każde wywołanie przesuwa się tylko o jeden węzeł, więc głębokość to n, a nie log n."}
:::

:::quiz_single{id=pamiec-zbior-petla}
question: "Ile dodatkowej pamięci zajmuje to wykrywanie pętli dla listy o n węzłach?"
code: |
  def ma_petle(glowa):
      widziane = set()
      w = glowa
      while w is not None:
          if w in widziane:
              return True
          widziane.add(w)
          w = w.nastepny
      return False
language: python
options:
  - {text: "O(n)", correct: true, why: "Zbiór dostaje każdy odwiedzony węzeł. Algorytm Floyda (wolny i szybki wskaźnik) robi to samo w O(1) pamięci."}
  - {text: "O(1)", correct: false, why: "Zbiór rośnie z każdym węzłem, który odwiedzisz przed wykryciem pętli."}
  - {text: "O(n²)", correct: false, why: "Każdy węzeł trafia do zbioru najwyżej raz, a sprawdzenie `in` na zbiorze to średnio O(1) czasu."}
:::

:::quiz_single{id=czas-appendleft}
question: "Wstawiasz n wartości na początek. Ile to kosztuje razem z `collections.deque`, a ile z `list.insert(0, x)`?"
code: |
  from collections import deque
  d = deque()
  lista = []
  for x in range(n):
      d.appendleft(x)       # wariant 1
      lista.insert(0, x)    # wariant 2
language: python
options:
  - {text: "deque: O(n), lista: O(n²)", correct: true, why: "`deque` jest zbudowana z połączonych bloków, więc wstawienie na początek to O(1). `insert(0, x)` w liście przesuwa wszystkie elementy."}
  - {text: "Oba O(n)", correct: false, why: "Lista Pythona to tablica. Wstawienie na początek kosztuje O(długość)."}
  - {text: "Oba O(n²)", correct: false, why: "`deque.appendleft` ma stały koszt, bo nie przesuwa elementów."}
:::

:::true_false{id=floyd-wartosci}
statement: "W algorytmie Floyda można porównywać wartości węzłów (`wolny.wartosc == szybki.wartosc`) zamiast samych węzłów (`wolny is szybki`)."
answer: false
why: "Wartości mogą się powtarzać, np. `[4, 4, 4]` bez pętli. Równe wartości w dwóch różnych węzłach dałyby fałszywe „jest pętla”. Trzeba sprawdzać, czy to ten sam obiekt."
:::

:::quiz_single{id=po-co-wartownik}
question: "Po co tworzy się węzeł-wartownik `atrapa = Wezel(0, glowa)` przy usuwaniu węzłów?"
options:
  - {text: "Żeby pierwszy węzeł też miał poprzednika i jego usunięcie nie było osobnym przypadkiem", correct: true, why: "Na końcu zwracasz `atrapa.nastepny`, które jest poprawną głową także wtedy, gdy stara głowa została usunięta."}
  - {text: "Żeby lista działała szybciej", correct: false, why: "Wartownik nie zmienia złożoności. Upraszcza kod i usuwa przypadek szczególny."}
  - {text: "Żeby zapamiętać długość listy", correct: false, why: "Wartownik to zwykły węzeł z nieistotną wartością. Nie liczy węzłów."}
:::

:::match{id=technika-do-zadania}
question: "Dopasuj zadanie do techniki."
pairs:
  - {left: "Środek listy w jednym przejściu", right: "wolny o 1, szybki o 2"}
  - {left: "Usunięcie k-tego węzła od końca", right: "dwa wskaźniki ze stałym odstępem k"}
  - {left: "Usunięcie wszystkich węzłów o danej wartości, także z głowy", right: "węzeł-wartownik przed głową"}
explanation: "Gdy szybki dojdzie do końca, wolny jest w połowie. Gdy przedni wskaźnik dojdzie do końca, tylny jest k węzłów za nim. Wartownik daje poprzednika także pierwszemu węzłowi."
:::

:::flashcard{id=floyd-dlaczego}
front: "Dlaczego w algorytmie Floyda szybki wskaźnik na pewno dogoni wolny, jeśli lista ma pętlę?"
back: "Gdy oba są w pętli, w każdym kroku odległość od szybkiego do wolnego (licząc w kierunku ruchu) maleje o 1, bo szybki robi 2 kroki, a wolny 1. Odległość nie może przeskoczyć zera, więc po najwyżej długości pętli kroków się spotkają. Czas O(n), pamięć O(1)."
:::


## Praktyka

Zadania robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.
Limit: 25 min na zadanie. Najpierw rozpisz przykład na kartce, potem pisz kod.

:::task{ref=tasks/t1-usun-wartosc}
:::

:::task{ref=tasks/t2-odwroc}
:::

:::task{ref=tasks/t3-srodkowy}
:::

:::task{ref=tasks/t4-scal-posortowane}
:::

:::task{ref=tasks/t5-ma-petle}
:::

:::task{ref=tasks/t6-usun-od-konca}
:::

## Do zeszytu

- Czym lista jednokierunkowa różni się od `list` w Pythonie? Co jest szybsze w jednej, a co w drugiej?
- Dlaczego zanim przepniesz `wezel.nastepny`, musisz zapamiętać starą wartość?
- Do czego służy węzeł-wartownik (dummy node) i jakiego przypadku pozwala uniknąć?
- Jakie przypadki brzegowe sprawdzasz zawsze przy liście jednokierunkowej?

### Po rozwiązaniu zadań
- Zadanie 2: jakie trzy zmienne są potrzebne do odwrócenia listy i w jakiej kolejności je aktualizujesz?
- Zadania 3 i 5: jak dwa wskaźniki poruszające się z różną prędkością pomagają znaleźć środek i wykryć pętlę?
- Zadanie 6: jaki odstęp trzymasz między dwoma wskaźnikami i dlaczego?

## Po angielsku (2 min, na głos)

Wyjaśnij rozwiązanie zadania 2. Zwroty: *"I keep track of the previous node, the current node and the next
node"*, *"I save the next pointer before I overwrite it"*, *"It runs in O(n) time and uses O(1) extra
space"*.
