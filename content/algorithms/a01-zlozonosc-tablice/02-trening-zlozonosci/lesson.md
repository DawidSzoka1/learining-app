---
id: a01-zlozonosc-tablice.l02
title: "Trening: złożoność czasowa i pamięciowa kodu"
estimated_minutes: 30
objectives:
  - "Szybko szacuję złożoność czasową kodu z pętlami, rekurencją i wbudowanymi operacjami"
  - "Odróżniam pamięć wejścia od dodatkowej pamięci algorytmu (także stos rekurencji)"
  - "Widzę ukryte koszty: wycinki, `in` na liście, `pop(0)`, kopiowanie"
---

Na rozmowie po każdym rozwiązaniu pada pytanie: *„What's the time and space complexity?”*. Ta lekcja to sam
trening: kod i pytanie. Wszystkie pytania wrócą w powtórkach, aż szacowanie będzie odruchem.

Zasady, których używasz w odpowiedziach:
- **n** to rozmiar wejścia (długość listy, napisu, liczba wierzchołków…). Gdy są dwa wejścia, używasz dwóch liter
  (n i m) i nie zamieniasz ich na jedną.
- **Pamięć** to dodatkowa pamięć: nowe listy, słowniki, zbiory **i stos wywołań rekurencji**. Samo wejście się
  nie liczy (chyba że pytanie mówi inaczej).
- Stałe i mniejsze składniki pomijasz: O(3n + 5) = O(n), O(n² + n) = O(n²).

## Pętle

:::quiz_single{id=t-dwie-zagniezdzone}
question: "Złożoność czasowa?"
code: |
  for i in range(n):
      for j in range(n):
          suma += i * j
options:
  - {text: "O(n²)", correct: true}
  - {text: "O(n)", correct: false, why: "Wewnętrzna pętla wykonuje się n razy dla każdego z n obrotów zewnętrznej."}
  - {text: "O(2n)", correct: false, why: "Zagnieżdżone pętle się mnoży, a nie dodaje."}
:::

:::quiz_single{id=t-podwajanie}
question: "Złożoność czasowa?"
code: |
  for i in range(n):
      j = 1
      while j < n:
          j *= 2
options:
  - {text: "O(n log n)", correct: true, why: "Wewnętrzna pętla podwaja j, więc ma ok. log₂ n obrotów; zewnętrzna n."}
  - {text: "O(n²)", correct: false, why: "j rośnie wykładniczo, a nie o 1."}
  - {text: "O(log n)", correct: false, why: "Zapominasz o zewnętrznej pętli."}
:::

:::quiz_single{id=t-polowki}
question: "Złożoność czasowa (licz wszystkie obroty wewnętrznej pętli)?"
code: |
  i = n
  while i > 0:
      for j in range(i):
          licznik += 1
      i //= 2
options:
  - {text: "O(n)", correct: true, why: "n + n/2 + n/4 + … ≤ 2n. Suma ciągu geometrycznego jest ograniczona przez dwukrotność pierwszego wyrazu."}
  - {text: "O(n log n)", correct: false, why: "To byłoby, gdyby każdy z log n obrotów zewnętrznej pętli robił n kroków. Tu każdy robi o połowę mniej."}
  - {text: "O(log n)", correct: false, why: "Sam pierwszy obrót wykonuje już n kroków."}
:::

:::quiz_single{id=t-stala-wewnetrzna}
question: "Złożoność czasowa?"
code: |
  for i in range(n):
      for j in range(i, i + 5):
          if j < n:
              suma += a[j]
options:
  - {text: "O(n)", correct: true, why: "Wewnętrzna pętla ma zawsze 5 obrotów, niezależnie od n: 5n = O(n)."}
  - {text: "O(n²)", correct: false, why: "Zagnieżdżenie nie oznacza automatycznie n²; liczy się, ile razy wykonuje się wnętrze."}
  - {text: "O(5n), czyli więcej niż O(n)", correct: false, why: "Stałe pomijamy."}
:::

:::quiz_single{id=t-dwie-listy}
question: "`a` ma n elementów, `b` ma m elementów (oba to listy). Złożoność czasowa?"
code: |
  wspolne = []
  for x in a:
      if x in b:
          wspolne.append(x)
options:
  - {text: "O(n · m)", correct: true, why: "`x in b` na liście przegląda do m elementów, a robisz to n razy."}
  - {text: "O(n + m)", correct: false, why: "Tak byłoby, gdyby `b` było zbiorem: `zb = set(b)` (O(m)), potem n sprawdzeń po O(1)."}
  - {text: "O(n²)", correct: false, why: "Wejścia mają różne rozmiary; nie zamieniaj m na n."}
:::

:::quiz_single{id=t-macierz}
question: "Złożoność czasowa przejścia po macierzy o `w` wierszach i `k` kolumnach?"
code: |
  for r in range(w):
      for c in range(k):
          if siatka[r][c] == "#":
              ile += 1
options:
  - {text: "O(w · k)", correct: true}
  - {text: "O(n²)", correct: false, why: "Nie ma tu n. Macierz nie musi być kwadratowa."}
  - {text: "O(w + k)", correct: false, why: "Odwiedzasz każdą z w·k komórek."}
:::

## Ukryte koszty

:::quiz_single{id=t-pop-zero}
question: "Złożoność czasowa opróżnienia listy n elementów w ten sposób?"
code: |
  while kolejka:
      x = kolejka.pop(0)
      obsluz(x)   # obsluz jest O(1)
options:
  - {text: "O(n²)", correct: true, why: "Każde `pop(0)` przesuwa wszystkie pozostałe elementy: (n−1) + (n−2) + … = O(n²). `collections.deque.popleft()` jest O(1)."}
  - {text: "O(n)", correct: false, why: "`pop(0)` na liście nie jest O(1)."}
  - {text: "O(n log n)", correct: false}
:::

:::quiz_single{id=t-wycinek-w-petli}
question: "Złożoność czasowa?"
code: |
  for i in range(n):
      reszta = a[i:]
      if reszta and reszta[0] == 0:
          zera += 1
options:
  - {text: "O(n²)", correct: true, why: "Wycinek `a[i:]` kopiuje n − i elementów w każdym obrocie: razem ok. n²/2."}
  - {text: "O(n)", correct: false, why: "Wycinek to kopia, a nie widok. Wystarczyłoby sprawdzić `a[i] == 0`."}
:::

:::quiz_single{id=t-odwracanie-w-petli}
question: "Złożoność czasowa?"
code: |
  for i in range(n):
      if s == s[::-1]:
          break
      s = s[1:]
options:
  - {text: "O(n²)", correct: true, why: "W każdym obrocie `s[::-1]` i `s[1:]` tworzą kopie długości O(n)."}
  - {text: "O(n)", correct: false, why: "Porównanie i odwrócenie napisu długości n to O(n), nie O(1)."}
:::

:::quiz_single{id=t-range-in}
question: "Złożoność czasowa `5_000_000 in range(10**9)` w Pythonie 3?"
options:
  - {text: "O(1)", correct: true, why: "`range` zna start, stop i krok, więc dla liczb całkowitych sprawdza przynależność rachunkiem, bez przeglądania."}
  - {text: "O(n)", correct: false, why: "Tak działa `in` na liście, ale `range` dla `int` liczy wynik wzorem."}
:::

## Rekurencja i pamięć

:::quiz_single{id=t-fib}
question: "Złożoność czasowa tej funkcji?"
code: |
  def fib(n):
      if n < 2:
          return n
      return fib(n - 1) + fib(n - 2)
options:
  - {text: "Wykładnicza, O(2ⁿ)", correct: true, why: "Każde wywołanie robi dwa kolejne; drzewo wywołań ma wykładniczo wiele węzłów (dokładniej ok. φⁿ, gdzie φ ≈ 1,618, a O(2ⁿ) jest poprawnym ograniczeniem górnym)."}
  - {text: "O(n)", correct: false, why: "O(n) byłoby z zapamiętywaniem wyników (`functools.cache`) albo pętlą."}
  - {text: "O(n²)", correct: false}
:::

:::quiz_single{id=p-fib}
question: "Dodatkowa złożoność **pamięciowa** tej samej funkcji `fib(n)`?"
code: |
  def fib(n):
      if n < 2:
          return n
      return fib(n - 1) + fib(n - 2)
options:
  - {text: "O(n)", correct: true, why: "W danej chwili na stosie jest najwyżej jedna ścieżka wywołań: fib(n), fib(n−1), …, fib(1). Głębokość n."}
  - {text: "O(2ⁿ)", correct: false, why: "Wywołań jest wykładniczo dużo, ale nie istnieją naraz: kończą się i zwalniają ramki stosu."}
  - {text: "O(1)", correct: false, why: "Każde wywołanie, które jeszcze trwa, zajmuje ramkę na stosie."}
:::

:::quiz_single{id=p-suma-rek}
question: "Dodatkowa złożoność pamięciowa?"
code: |
  def suma(a, i=0):
      if i == len(a):
          return 0
      return a[i] + suma(a, i + 1)
options:
  - {text: "O(n)", correct: true, why: "Głębokość rekurencji to n, każda ramka stosu to O(1). Dla n powyżej ok. 1000 Python rzuci RecursionError (domyślny limit)."}
  - {text: "O(1)", correct: false, why: "Python nie optymalizuje rekurencji ogonowej; stos rośnie z każdym wywołaniem."}
:::

:::quiz_single{id=p-binsearch-rek}
question: "Dodatkowa pamięć rekurencyjnego wyszukiwania binarnego (przekazujesz indeksy, nie wycinki)?"
code: |
  def szukaj(a, x, lo, hi):
      if lo > hi:
          return -1
      mid = (lo + hi) // 2
      if a[mid] == x:
          return mid
      if a[mid] < x:
          return szukaj(a, x, mid + 1, hi)
      return szukaj(a, x, lo, mid - 1)
options:
  - {text: "O(log n)", correct: true, why: "Każde wywołanie połowi przedział, więc stos ma głębokość ok. log₂ n."}
  - {text: "O(1)", correct: false, why: "Wersja z pętlą `while` miałaby O(1). Rekurencja trzyma ramki na stosie."}
  - {text: "O(n)", correct: false, why: "Tak byłoby przy przekazywaniu wycinków `a[mid+1:]` (kopie) albo przy liniowej rekurencji."}
:::

:::quiz_single{id=p-macierz}
question: "Dodatkowa złożoność pamięciowa?"
code: |
  odl = [[0] * n for _ in range(n)]
options:
  - {text: "O(n²)", correct: true}
  - {text: "O(n)", correct: false, why: "Powstaje n list po n elementów."}
:::

:::quiz_single{id=p-range}
question: "Dodatkowa pamięć pętli `for i in range(n): suma += i` w Pythonie 3?"
options:
  - {text: "O(1)", correct: true, why: "`range` nie tworzy listy: generuje kolejne liczby na bieżąco. `list(range(n))` zajęłoby O(n)."}
  - {text: "O(n)", correct: false, why: "Tak było z `range` w Pythonie 2."}
:::

:::quiz_single{id=p-counter}
question: "Lista ma n elementów, w tym u różnych wartości. Dodatkowa pamięć?"
code: |
  ile = {}
  for x in a:
      ile[x] = ile.get(x, 0) + 1
options:
  - {text: "O(u), w najgorszym razie O(n)", correct: true, why: "Słownik ma jeden wpis na każdą różną wartość."}
  - {text: "O(1)", correct: false, why: "Słownik rośnie z liczbą różnych wartości."}
:::

:::quiz_single{id=p-w-miejscu}
question: "Dodatkowa pamięć tego odwrócenia listy?"
code: |
  l, r = 0, len(a) - 1
  while l < r:
      a[l], a[r] = a[r], a[l]
      l += 1
      r -= 1
options:
  - {text: "O(1)", correct: true, why: "Zmieniasz listę w miejscu; dodatkowe są tylko dwa indeksy (krotka przy zamianie jest chwilowa i stałej wielkości)."}
  - {text: "O(n)", correct: false, why: "O(n) zajmuje `a[::-1]`, które tworzy nową listę."}
:::

## Struktury danych

:::quiz_single{id=t-set-zamiast}
question: "Złożoność czasowa i pamięciowa?"
code: |
  widziane = set()
  for x in a:
      if x in widziane:
          return True
      widziane.add(x)
  return False
options:
  - {text: "Czas O(n), pamięć O(n)", correct: true, why: "n sprawdzeń i dodań po średnio O(1); zbiór może urosnąć do n elementów."}
  - {text: "Czas O(n²), pamięć O(1)", correct: false, why: "To wersja z dwiema pętlami bez zbioru."}
  - {text: "Czas O(n log n), pamięć O(1)", correct: false, why: "To wersja „posortuj i porównaj sąsiadów” (sortowanie w miejscu)."}
:::

:::quiz_single{id=t-sort-plus-binsearch}
question: "`a` ma n elementów, `pytania` ma m elementów. Złożoność czasowa?"
code: |
  import bisect
  a.sort()
  for x in pytania:
      i = bisect.bisect_left(a, x)
      wynik.append(i < len(a) and a[i] == x)
options:
  - {text: "O(n log n + m log n)", correct: true, why: "Sortowanie raz, potem m wyszukiwań binarnych po O(log n)."}
  - {text: "O(m · n)", correct: false, why: "`bisect` nie przegląda listy, tylko połowi przedział."}
  - {text: "O(n log n)", correct: false, why: "Pominięty koszt m zapytań; m może być dużo większe niż n."}
:::

:::quiz_single{id=t-heap}
question: "Która wersja zbudowania kopca z n elementów jest asymptotycznie szybsza?"
code: |
  # A
  h = []
  for x in a:
      heapq.heappush(h, x)
  # B
  h = list(a)
  heapq.heapify(h)
options:
  - {text: "B: `heapify` to O(n), a A to O(n log n)", correct: true, why: "n wstawień po O(log n) daje O(n log n). `heapify` buduje kopiec od dołu w O(n)."}
  - {text: "Obie O(n log n)", correct: false, why: "`heapify` ma złożoność liniową."}
  - {text: "A, bo nie kopiuje listy", correct: false, why: "Kopia to O(n), mniej niż O(n log n)."}
:::

:::quiz_single{id=t-bfs}
question: "BFS po grafie z V wierzchołkami i E krawędziami (lista sąsiedztwa, zbiór odwiedzonych). Złożoność czasowa?"
options:
  - {text: "O(V + E)", correct: true, why: "Każdy wierzchołek trafia do kolejki raz, a każda krawędź jest oglądana stałą liczbę razy (raz w grafie skierowanym, dwa w nieskierowanym)."}
  - {text: "O(V · E)", correct: false}
  - {text: "O(V²)", correct: false, why: "Tak byłoby przy macierzy sąsiedztwa, gdzie dla każdego wierzchołka przeglądasz cały wiersz."}
:::

:::quiz_single{id=t-podzbiory}
question: "Funkcja zwraca listę wszystkich podzbiorów listy n elementów. Jaka jest najlepsza możliwa złożoność czasowa?"
options:
  - {text: "O(2ⁿ · n)", correct: true, why: "Podzbiorów jest 2ⁿ, a średnio mają n/2 elementów; samo zbudowanie wyniku kosztuje tyle."}
  - {text: "O(n²)", correct: false, why: "Wynik ma wykładniczo wiele elementów; nie da się go wypisać szybciej niż jego rozmiar."}
  - {text: "O(2ⁿ)", correct: false, why: "Każdy podzbiór trzeba jeszcze skopiować (do n elementów)."}
:::

:::quiz_single{id=t-join}
question: "Złożoność czasowa (n = len(slowa), L = łączna długość słów)?"
code: |
  wynik = " ".join(s.upper() for s in slowa)
options:
  - {text: "O(L + n)", correct: true, why: "Każdy znak jest przetworzony stałą liczbę razy, do tego n − 1 spacji. Często pisze się po prostu O(L)."}
  - {text: "O(n²)", correct: false, why: "`join` kopiuje każdy znak raz, w przeciwieństwie do `+=` w pętli."}
:::

:::flashcard{id=jak-mowic}
front: "Jak po angielsku podać złożoność na rozmowie?"
back: "*„The time complexity is O(n log n) because of the sort; the loop after it is linear. The space complexity is O(n) for the hash map; the recursion depth is at most log n.”* Najpierw wynik, potem jedno zdanie, skąd się bierze."
:::
