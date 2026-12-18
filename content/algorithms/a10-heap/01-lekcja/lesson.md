---
id: a10-heap.l01
title: "Kopiec (heap)"
estimated_minutes: 75
objectives:
  - "\"Używam `heapq` jako kolejki priorytetowej: `heappush`, `heappop`, podgląd `kopiec[0]`, krotki z priorytetem i max-heap przez negację\""
  - "\"Rozpoznaję zadania na kopiec: top-k, scalanie posortowanych list, ciągle zmieniające się minimum, dwa kopce dla mediany\""
  - "\"Podaję koszt operacji na kopcu i całych algorytmów: O(log n) na push i pop, O(n) heapify, O(n log k) dla top-k\""
---

**Cel lekcji:** umieć użyć `heapq`, gdy w kółko potrzebujesz najmniejszego albo największego elementu, a dane
się zmieniają.

## Teoria

**Kopiec (heap)** to struktura, która zawsze ma najmniejszy element „na wierzchu” i potrafi go szybko oddać.
Reszta elementów nie jest posortowana. **Kolejka priorytetowa (priority queue)** to zastosowanie kopca:
wkładasz elementy w dowolnej kolejności, wyjmujesz zawsze ten najważniejszy.

Gdzie to spotkasz: kolejki zadań z priorytetami, schedulery, top-k wyników wyszukiwania, scalanie
posortowanych plików, algorytm Dijkstry.

W Pythonie kopiec to zwykła lista obsługiwana funkcjami z modułu `heapq`. Podstawowe funkcje (`heappush`,
`heappop`, `heapify`) tworzą **min-heap**.

```python
import heapq

kopiec = []
heapq.heappush(kopiec, 5)
heapq.heappush(kopiec, 2)
heapq.heappush(kopiec, 8)
kopiec[0]                  # 2, podgląd najmniejszego bez wyjmowania
heapq.heappop(kopiec)      # 2, wyjmuje najmniejszy
heapq.heapify(lista)       # zamienia istniejącą listę w kopiec, w miejscu
```

| Operacja | Czas |
|---|---|
| `heappush` | O(log n) |
| `heappop` | O(log n) |
| podgląd najmniejszego `kopiec[0]` | O(1) |
| `heapify(lista)` | O(n) |
| szukanie dowolnego elementu | O(n) |
| k najlepszych z n elementów kopcem rozmiaru k | O(n log k) |

Rzeczy do zapamiętania:
- **Max-heap przez negację:** do Pythona 3.13 `heapq` nie ma publicznych funkcji max-heapa. Wkładasz `-x`,
  a po wyjęciu znowu zmieniasz znak. Python 3.14 dodał `heappush_max`, `heappop_max` i `heapify_max`, ale
  negacja działa w każdej wersji i to ją zobaczysz na rozmowach.
- **Krotki:** kopiec porównuje krotki od pierwszego pola. `(priorytet, nazwa)` ustawia według priorytetu,
  a przy remisie porównuje nazwy. Jeśli remis ma rozstrzygać coś innego, dodaj to jako środkowe pole.
- **Top-k:** żeby znaleźć k największych, trzymaj min-heap o rozmiarze k. Na wierzchu leży najsłabszy
  z najlepszych. Gdy kopiec urośnie ponad k, wyrzucasz wierzch.
- Kopiec opłaca się, gdy dane dochodzą w trakcie albo potrzebujesz tylko kilku skrajnych elementów. Jeśli masz
  wszystko naraz i chcesz całość po kolei, zwykłe `sorted` jest prostsze.
- `kopiec[0]` to najmniejszy element, ale `kopiec[1]` nie musi być drugim najmniejszym. Nie iteruj po kopcu
  z nadzieją na kolejność.

## Sprawdź się

:::code_output{id=kopiec-to-nie-sortowanie}
code: |
  import heapq
  kopiec = []
  for x in [5, 2, 8, 1, 9]:
      heapq.heappush(kopiec, x)
  print(kopiec)
answer: "[1, 2, 8, 5, 9]"
distractors: ["[1, 2, 5, 8, 9]", "[9, 8, 5, 2, 1]", "[5, 2, 8, 1, 9]"]
why: "Kopiec gwarantuje tylko, że rodzic `kopiec[i]` jest ≤ od dzieci `kopiec[2i+1]` i `kopiec[2i+2]`. Najmniejszy element jest na pozycji 0, ale reszta listy nie jest posortowana: tu 8 stoi przed 5."
:::

:::true_false{id=drugi-najmniejszy}
statement: "W kopcu z `heapq` element `kopiec[1]` jest zawsze drugim najmniejszym elementem."
answer: false
why: "Drugi najmniejszy jest na pozycji 1 albo 2 (to dzieci korzenia), ale nie wiadomo na której. W kopcu `[1, 5, 2]` drugi najmniejszy to `kopiec[2]`. Pewny jest tylko `kopiec[0]`."
:::

:::code_output{id=remis-w-krotkach}
code: |
  import heapq
  kopiec = []
  heapq.heappush(kopiec, (1, {"id": 7}))
  try:
      heapq.heappush(kopiec, (1, {"id": 3}))
      print(len(kopiec))
  except TypeError:
      print("TypeError")
answer: "TypeError"
distractors: ["2", "1", "KeyError"]
why: "Przy remisie pierwszego pola kopiec porównuje drugie, a słowników nie da się porównać operatorem `<`. Rozwiązanie: wstaw licznik jako środkowe pole, np. `(priorytet, numer, dane)`. Numery są unikalne, więc do porównania słowników nigdy nie dojdzie."
:::

:::code_output{id=max-heap-negacja}
code: |
  import heapq
  kopiec = []
  for x in [4, 9, 2]:
      heapq.heappush(kopiec, -x)
  print(-heapq.heappop(kopiec), kopiec[0])
answer: "9 -4"
distractors: ["9 4", "2 -4", "-9 -4"]
why: "W kopcu leżą -4, -9 i -2. Najmniejsze jest -9, więc po zmianie znaku wychodzi 9: największa liczba. W kopcu zostają liczby ujemne, więc `kopiec[0]` to -4, a nie 4. Znak trzeba odwracać przy każdym odczycie."
:::

:::code_output{id=replace-czy-pushpop}
code: |
  import heapq
  a = [1, 5]
  b = [1, 5]
  print(heapq.heapreplace(a, 0), heapq.heappushpop(b, 0))
answer: "1 0"
distractors: ["0 0", "1 1", "0 1"]
why: "`heapreplace` najpierw zdejmuje wierzch (1), a potem wkłada 0. `heappushpop` najpierw wkłada 0, a potem zdejmuje najmniejszy, czyli właśnie 0. W top-k używaj `heapreplace` dopiero po sprawdzeniu, że nowy element jest większy od `kopiec[0]`."
:::

:::quiz_single{id=czas-top-k}
question: "Jaki jest czas tej funkcji dla n ocen?"
code: |
  import heapq

  def top_k(oceny, k):
      kopiec = []
      for x in oceny:
          if len(kopiec) < k:
              heapq.heappush(kopiec, x)
          elif x > kopiec[0]:
              heapq.heapreplace(kopiec, x)
      return sorted(kopiec, reverse=True)
options:
  - {text: "O(n log k)", correct: true, why: "Kopiec nigdy nie ma więcej niż k elementów, więc każda z n operacji kosztuje O(log k). Końcowe `sorted` na k elementach to O(k log k), co nie zmienia wyniku, bo k ≤ n."}
  - {text: "O(n log n)", correct: false, why: "Tyle kosztowałoby sortowanie wszystkich ocen. Tu kopiec ma rozmiar k, a nie n."}
  - {text: "O(n)", correct: false, why: "Każde wstawienie do kopca kosztuje O(log k), a nie O(1)."}
  - {text: "O(k log n)", correct: false, why: "Tyle kosztuje k razy `heappop` z kopca n elementów. Ta funkcja przegląda wszystkie n ocen i trzyma kopiec rozmiaru k."}
:::

:::quiz_single{id=pamiec-heapify-kopii}
question: "Ile dodatkowej pamięci zużywa ta funkcja dla n liczb i małego k?"
code: |
  import heapq

  def k_najwiekszych(liczby, k):
      kopiec = [-x for x in liczby]
      heapq.heapify(kopiec)
      return [-heapq.heappop(kopiec) for _ in range(k)]
options:
  - {text: "O(n)", correct: true, why: "Pierwsza linia tworzy nową listę z n elementami. `heapify` działa w miejscu, ale na tej kopii."}
  - {text: "O(k)", correct: false, why: "Tyle zajmuje wynik. Kopiec ma tu wszystkie n elementów. O(k) pamięci daje dopiero min-heap o rozmiarze k."}
  - {text: "O(1)", correct: false, why: "`heapify` nie potrzebuje dodatkowej pamięci, ale lista `[-x for x in liczby]` to n nowych elementów."}
:::

:::quiz_single{id=czas-heapsort}
question: "Jaki jest czas tej funkcji dla n liczb?"
code: |
  import heapq

  def posortuj(liczby):
      kopiec = list(liczby)
      heapq.heapify(kopiec)
      wynik = []
      while kopiec:
          wynik.append(heapq.heappop(kopiec))
      return wynik
options:
  - {text: "O(n log n)", correct: true, why: "`heapify` kosztuje O(n), ale potem jest n wywołań `heappop` po O(log n). Razem O(n log n): to sortowanie przez kopcowanie (heapsort)."}
  - {text: "O(n)", correct: false, why: "O(n) to sam `heapify`. Każde `heappop` musi naprawić kopiec, co kosztuje O(log n)."}
  - {text: "O(n²)", correct: false, why: "`heappop` nie przesuwa całej listy, tylko przesiewa jeden element w dół drzewa: O(log n)."}
:::

:::quiz_single{id=czas-push-po-kolei}
question: "Lista ma n liczb ułożonych malejąco. Jaki jest czas zbudowania kopca w ten sposób?"
code: |
  import heapq

  kopiec = []
  for x in liczby:
      heapq.heappush(kopiec, x)
options:
  - {text: "O(n log n)", correct: true, why: "Każda nowa liczba jest mniejsza od wszystkich w kopcu, więc `heappush` przesuwa ją aż do korzenia: O(log n) za każdym razem."}
  - {text: "O(n)", correct: false, why: "O(n) daje `heapq.heapify(lista)`, który buduje kopiec od dołu. n osobnych `heappush` to w najgorszym przypadku O(n log n)."}
  - {text: "O(n²)", correct: false, why: "Jeden `heappush` przechodzi najwyżej przez wysokość drzewa, czyli O(log n) poziomów, a nie przez całą listę."}
:::

:::find_bug{id=k-ta-najwieksza}
question: "Funkcja ma zwrócić k-tą największą liczbę. Dla `[5, 1, 8, 6, 2, 9]` i `k = 3` zwraca 8 zamiast 6. W której linii jest błąd?"
code: |
  import heapq

  def k_ta_najwieksza(liczby, k):
      kopiec = []
      for x in liczby:
          heapq.heappush(kopiec, x)
          if len(kopiec) > k:
              heapq.heappop(kopiec)
      return kopiec[-1]
bug_lines: [9]
fix: "return kopiec[0]"
why: "W kopcu zostają trzy największe liczby 6, 8 i 9, a lista ma postać `[6, 9, 8]`. Najmniejsza z nich, czyli k-ta największa, leży zawsze na pozycji 0. Ostatni element listy kopca nie ma żadnego szczególnego znaczenia."
:::

:::find_bug{id=remis-po-nazwie}
question: "Zadania o równym priorytecie mają wychodzić w kolejności dodania. Dla `[(\"zeta\", 2), (\"alfa\", 2), (\"beta\", 1)]` funkcja zwraca `['beta', 'alfa', 'zeta']` zamiast `['beta', 'zeta', 'alfa']`. W której linii jest błąd?"
code: |
  import heapq

  def obsluz(zadania):
      kopiec = []
      for nr, (nazwa, p) in enumerate(zadania):
          heapq.heappush(kopiec, (p, nazwa))
      wynik = []
      while kopiec:
          wynik.append(heapq.heappop(kopiec)[-1])
      return wynik
bug_lines: [6]
fix: "heapq.heappush(kopiec, (p, nr, nazwa))"
why: "Przy równym priorytecie krotki porównują się po nazwie, a \"alfa\" < \"zeta\". Numer dodania jako środkowe pole rozstrzyga remis według kolejności. Ostatnie pole krotki nadal jest nazwą, więc `[-1]` w linii 9 działa bez zmian."
:::

:::quiz_multi{id=kiedy-kopiec}
question: "W których sytuacjach kopiec jest dobrym wyborem?"
options:
  - {text: "Zdarzenia dochodzą w trakcie, a ciągle potrzebujesz tego z najwcześniejszym terminem", correct: true, why: "Wstawianie i wyjmowanie minimum w O(log n), bez sortowania wszystkiego od nowa."}
  - {text: "Potrzebujesz 10 największych z miliona liczb", correct: true, why: "Min-heap o rozmiarze 10: O(n log 10) czasu i O(10) pamięci."}
  - {text: "Masz wszystkie dane naraz i chcesz je wypisać w całości po kolei", correct: false, why: "Wtedy prościej `sorted`: też O(n log n), a kod krótszy."}
  - {text: "Często sprawdzasz, czy dany element jest w zbiorze", correct: false, why: "Szukanie dowolnego elementu w kopcu to O(n). Do tego służy `set`."}
:::


## Praktyka

Zadania robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.
Limit: 25 min na zadanie. Najpierw rozpisz przykład na kartce, potem pisz kod.

:::task{ref=tasks/t1-najlepsze-wyniki}
:::

:::task{ref=tasks/t2-koszt-scalania}
:::

:::task{ref=tasks/t3-obsluz-kolejke}
:::

:::task{ref=tasks/t4-scal-wyniki}
:::

:::task{ref=tasks/t5-mediany-na-biezaco}
:::

:::task{ref=tasks/t6-ilu-workerow}
:::

## Do zeszytu

- Co gwarantuje kopiec, a czego nie gwarantuje (w porównaniu z posortowaną listą)?
- Ile kosztują `heappush`, `heappop`, podgląd `kopiec[0]` i `heapify`?
- Jak zrobić max-heap negacją, skoro podstawowe funkcje `heapq` dają min-heap?
- Kiedy kopiec jest lepszy od `sorted`, a kiedy nie warto go używać?

### Po rozwiązaniu zadań
- Zadanie 1: dlaczego do szukania k największych służy min-heap, a nie max-heap?
- Zadanie 3: co poszłoby źle, gdyby w kopcu leżały same krotki `(priorytet, nazwa)`?

## Po angielsku (2 min, na głos)

Wyjaśnij rozwiązanie zadania 1. Zwroty: *"I keep a min-heap of size k"*, *"The root of the heap is the
smallest of the top k elements"*, *"Each push and pop takes O(log k) time"*.
