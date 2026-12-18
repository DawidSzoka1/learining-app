---
id: a14-grafy-wazone-union-find.l01
title: "Grafy z wagami i union-find"
estimated_minutes: 85
objectives:
  - "Wybieram algorytm najkrótszej drogi do danych: BFS bez wag, Dijkstra dla wag nieujemnych, Bellman-Ford dla wag ujemnych albo limitu liczby krawędzi"
  - "Piszę algorytm Dijkstry z kopcem i leniwym usuwaniem i podaję jego złożoność O((V + E) log V)"
  - "Implementuję union-find z kompresją ścieżek i łączeniem według rangi albo rozmiaru"
  - "Buduję minimalne drzewo rozpinające algorytmem Kruskala albo Prima i wiem, kiedy który jest wygodniejszy"
sources:
  - title: "Algorithms, 4th Edition (Sedgewick, Wayne): 4.4 Shortest Paths"
    url: "https://algs4.cs.princeton.edu/44sp/"
    kind: book
  - title: "Algorithms, 4th Edition: 1.5 Case Study: Union-Find"
    url: "https://algs4.cs.princeton.edu/15uf/"
    kind: book
  - title: "Algorithms, 4th Edition: 4.3 Minimum Spanning Trees"
    url: "https://algs4.cs.princeton.edu/43mst/"
    kind: book
  - title: "Dokumentacja Pythona: heapq"
    url: "https://docs.python.org/3/library/heapq.html"
    kind: docs
---

**Cel lekcji:** umieć policzyć najkrótszą drogę w grafie z wagami, sprawdzać w prawie stałym czasie, czy dwa
wierzchołki są połączone, i zbudować najtańszą sieć łączącą wszystko.

## Graf z wagami: kiedy BFS nie wystarcza

W module a11 krawędzie były równe: BFS liczył najkrótszą drogę w liczbie krawędzi. W **grafie z wagami
(weighted graph)** każda krawędź ma koszt: opóźnienie łącza, długość drogi, cenę lotu. Najkrótsza droga to
ta o najmniejszej **sumie wag**, a nie o najmniejszej liczbie krawędzi.

Lista sąsiedztwa trzyma teraz pary (sąsiad, waga):

```python
sasiedzi = [[] for _ in range(n)]
for a, b, w in krawedzie:
    sasiedzi[a].append((b, w))
    sasiedzi[b].append((a, w))   # tę linię pomijasz w grafie skierowanym
```

Dlaczego BFS się myli: z serwera 0 do serwera 2 prowadzi łącze bezpośrednie o opóźnieniu 10 ms oraz droga
przez serwer 1 o opóźnieniach 1 ms i 1 ms. BFS wybierze łącze bezpośrednie, bo ma jedną krawędź, a szybsza
jest droga przez serwer 1 (2 ms).

| Sytuacja | Algorytm | Czas |
|---|---|---|
| brak wag albo wszystkie równe | BFS | O(V + E) |
| wagi nieujemne | Dijkstra z kopcem | O((V + E) log V) |
| wagi ujemne albo limit liczby krawędzi | Bellman-Ford | O(V · E) |
| graf skierowany bez cykli (DAG) | kolejność topologiczna i jedno przejście | O(V + E) |

Sortowanie topologiczne znasz z modułu a11, więc tutaj go nie powtarzamy.

:::quiz_single{id=bfs-a-wagi}
question: "Graf ma krawędzie A-B o wadze 1, B-C o wadze 1 i A-C o wadze 5. Co zwróci BFS jako „najkrótszą drogę” z A do C i ile ona naprawdę kosztuje?"
options:
  - {text: "Drogę A-C o koszcie 5, choć istnieje droga A-B-C o koszcie 2", correct: true, why: "BFS minimalizuje liczbę krawędzi. Droga A-C ma jedną krawędź, więc BFS znajdzie ją pierwszą i nie zauważy, że dwie tanie krawędzie dają mniejszą sumę."}
  - {text: "Drogę A-B-C o koszcie 2", correct: false, why: "Tak odpowie algorytm Dijkstry. BFS nie patrzy na wagi, tylko na liczbę krawędzi od startu."}
  - {text: "BFS zgłosi błąd, bo graf ma wagi", correct: false, why: "BFS po prostu zignoruje wagi i policzy odległość w krawędziach. Nie zgłosi błędu, da tylko złą odpowiedź, a to gorsze."}
  - {text: "Drogę A-C o koszcie 1, bo to jedna krawędź", correct: false, why: "Jedna krawędź to długość w sensie BFS. Koszt tej drogi to jej waga, czyli 5."}
:::

## Algorytm Dijkstry na kopcu

**Algorytm Dijkstry** liczy najkrótsze drogi z jednego źródła do wszystkich wierzchołków, gdy wagi są
nieujemne. Idea: zawsze obsługuj ten wierzchołek, który jest najbliżej źródła spośród jeszcze nieobsłużonych.
Jego odległość jest już ostateczna, bo każda inna droga do niego prowadziłaby przez wierzchołek położony
dalej, a wagi nieujemne nie mogą jej potem skrócić.

„Najbliższy z nieobsłużonych” to praca dla kopca (moduł a10):

```python
import heapq

def dijkstra(sasiedzi, zrodlo):
    odl = {zrodlo: 0}
    kopiec = [(0, zrodlo)]
    while kopiec:
        d, u = heapq.heappop(kopiec)
        if d > odl[u]:
            continue                  # stary wpis, znam już lepszą drogę
        for v, w in sasiedzi[u]:
            nowa = d + w
            if nowa < odl.get(v, float("inf")):
                odl[v] = nowa
                heapq.heappush(kopiec, (nowa, v))
    return odl
```

Trzy rzeczy, o które pytają na rozmowach:

- **Leniwe usuwanie (lazy deletion).** `heapq` nie umie zmniejszyć wartości wpisu, który już jest w kopcu.
  Dlatego wkładasz nowy wpis, a stary zostaje. Gdy stary wpis wyjdzie z kopca, rozpoznasz go po `d > odl[u]`
  i pominiesz.
- **Złożoność.** Każda krawędź może dołożyć jeden wpis, więc kopiec ma najwyżej O(E) elementów, a każda
  operacja na nim kosztuje O(log E), czyli O(log V), bo E ≤ V². Razem O((V + E) log V) czasu i O(V + E)
  pamięci.
- **Wagi ujemne psują algorytm.** Dijkstra zakłada, że odległość wierzchołka zdjętego z kopca już się nie
  poprawi. Ujemna krawędź może to złamać.

Jeśli potrzebujesz samej trasy, a nie tylko długości, przy każdej poprawie zapisuj `poprzednik[v] = u`
i na końcu cofnij się od celu do źródła.

:::code_output{id=dijkstra-maly-graf}
question: "Graf jest skierowany. Co wypisze ten kod?"
code: |
  import heapq
  g = {"A": [("B", 4), ("C", 1)], "B": [("D", 1)],
       "C": [("B", 2), ("D", 5)], "D": []}
  odl = {"A": 0}
  kopiec = [(0, "A")]
  while kopiec:
      d, u = heapq.heappop(kopiec)
      if d > odl[u]:
          continue
      for v, w in g[u]:
          if d + w < odl.get(v, float("inf")):
              odl[v] = d + w
              heapq.heappush(kopiec, (d + w, v))
  print(odl["B"], odl["D"])
answer: "3 4"
distractors: ["4 5", "3 6", "4 6"]
why: "Do B taniej jest przez C: 1 + 2 = 3 zamiast 4 wprost. Do D najtaniej jest A, C, B, D: 1 + 2 + 1 = 4. Wpis (4, B) zostaje w kopcu jako nieaktualny i jest pomijany dzięki warunkowi `d > odl[u]`."
:::

:::quiz_single{id=czas-dijkstra}
question: "Jaka jest złożoność czasowa tej funkcji dla grafu o V wierzchołkach i E krawędziach?"
code: |
  def dijkstra(sasiedzi, zrodlo):
      odl = {zrodlo: 0}
      kopiec = [(0, zrodlo)]
      while kopiec:
          d, u = heapq.heappop(kopiec)
          if d > odl[u]:
              continue
          for v, w in sasiedzi[u]:
              nowa = d + w
              if nowa < odl.get(v, float("inf")):
                  odl[v] = nowa
                  heapq.heappush(kopiec, (nowa, v))
      return odl
options:
  - {text: "O((V + E) log V)", correct: true, why: "Każda krawędź jest oglądana raz i może dołożyć jeden wpis do kopca. Wpisów jest więc O(E), a każde włożenie i zdjęcie kosztuje O(log E) = O(log V)."}
  - {text: "O(V + E)", correct: false, why: "Tyle kosztuje BFS z kolejką. Tutaj każde włożenie do kopca i zdjęcie z niego kosztuje logarytm, a nie stałą."}
  - {text: "O(V²)", correct: false, why: "To Dijkstra bez kopca, w której najbliższy wierzchołek szuka się pętlą po tablicy. Dla rzadkiego grafu kopiec jest dużo szybszy."}
  - {text: "O(V · E)", correct: false, why: "To algorytm Bellmana-Forda. Dijkstra obsługuje każdą krawędź raz, a nie w każdej z V rund."}
:::

:::true_false{id=ujemne-wagi}
statement: "Jeśli w grafie są krawędzie o ujemnych wagach, wystarczy dodać do wszystkich wag tę samą stałą, żeby stały się nieujemne, i uruchomić algorytm Dijkstry."
answer: false
why: "Dodanie stałej c do każdej krawędzi podnosi koszt drogi o c razy liczba jej krawędzi, więc drogi o wielu krawędziach drożeją bardziej i najkrótsza droga może się zmienić. Dla wag ujemnych używa się algorytmu Bellmana-Forda."
:::

## Bellman-Ford w zarysie

**Algorytm Bellmana-Forda** jest prostszy i wolniejszy. Operacja podstawowa to **relaksacja (relaxation)**
krawędzi `(a, b, w)`: jeśli `odl[a] + w < odl[b]`, popraw `odl[b]`. Algorytm relaksuje wszystkie krawędzie,
i tak V − 1 razy:

```python
def bellman_ford(n, krawedzie, zrodlo):
    odl = [float("inf")] * n
    odl[zrodlo] = 0
    for _ in range(n - 1):
        for a, b, w in krawedzie:
            if odl[a] + w < odl[b]:
                odl[b] = odl[a] + w
    return odl
```

Dlaczego V − 1 rund wystarczy: najkrótsza droga nie odwiedza żadnego wierzchołka dwa razy, więc ma najwyżej
V − 1 krawędzi. Po rundzie numer r poprawne są wszystkie najkrótsze drogi złożone z najwyżej r krawędzi.
To jest programowanie dynamiczne po liczbie krawędzi.

Co warto wiedzieć:
- Czas to O(V · E), pamięć O(V). Wagi mogą być ujemne.
- **Ujemny cykl (negative cycle):** jeśli w dodatkowej, V-tej rundzie coś jeszcze da się poprawić, to w grafie
  jest cykl o ujemnej sumie i „najkrótsza droga” nie istnieje, bo każde okrążenie ją skraca.
- **Limit liczby krawędzi:** jeśli wolno użyć najwyżej k krawędzi, zrób k rund. Każda runda musi czytać
  z kopii tablicy sprzed rundy. Inaczej jedna runda może skleić kilka krawędzi naraz. To klasyczne zadanie
  o najtańszym locie z limitem przesiadek.

W zadaniach rekrutacyjnych najczęściej wystarcza Dijkstra. O Bellmanie-Fordzie masz umieć powiedzieć: kiedy
jest potrzebny, ile kosztuje i jak wykrywa ujemny cykl.

:::quiz_single{id=czas-bellman-ford}
question: "Jaka jest złożoność czasowa tej funkcji dla grafu o V wierzchołkach i E krawędziach?"
code: |
  def bellman_ford(n, krawedzie, zrodlo):
      odl = [float("inf")] * n
      odl[zrodlo] = 0
      for _ in range(n - 1):
          for a, b, w in krawedzie:
              if odl[a] + w < odl[b]:
                  odl[b] = odl[a] + w
      return odl
options:
  - {text: "O(V · E)", correct: true, why: "Pętla zewnętrzna robi V − 1 rund, a każda runda przechodzi po wszystkich E krawędziach i dla każdej robi stałą pracę."}
  - {text: "O(E log V)", correct: false, why: "Tyle kosztuje Dijkstra z kopcem. Tu nie ma kopca, jest za to V − 1 pełnych przejść po liście krawędzi."}
  - {text: "O(V + E)", correct: false, why: "Tyle kosztowałaby jedna runda. Rund jest V − 1."}
  - {text: "O(V²)", correct: false, why: "Wewnętrzna pętla idzie po krawędziach, nie po wierzchołkach. W gęstym grafie E jest rzędu V², więc wychodzi nawet O(V³)."}
:::

:::quiz_single{id=ujemny-cykl}
question: "Po V − 1 rundach algorytmu Bellmana-Forda uruchamiasz jeszcze jedną rundę i jakaś odległość znowu maleje. Co to oznacza?"
options:
  - {text: "Z wierzchołka źródłowego da się dojść do cyklu o ujemnej sumie wag", correct: true, why: "Najkrótsza droga bez powtórzeń wierzchołków ma najwyżej V − 1 krawędzi. Poprawa w rundzie V oznacza drogę z powtórzonym wierzchołkiem, czyli cykl, który obniża koszt."}
  - {text: "Graf ma za dużo krawędzi i trzeba wykonać jeszcze E rund", correct: false, why: "Liczba potrzebnych rund zależy od liczby wierzchołków, a nie krawędzi. Bez ujemnego cyklu po V − 1 rundach nic już się nie zmienia."}
  - {text: "W grafie jest jakakolwiek krawędź o ujemnej wadze", correct: false, why: "Same ujemne krawędzie nie przeszkadzają. Problemem jest dopiero cykl, którego suma wag jest ujemna."}
  - {text: "Graf jest niespójny", correct: false, why: "Wierzchołki nieosiągalne zostają z nieskończonością i nigdy się nie poprawiają, więc nie wywołają zmiany w dodatkowej rundzie."}
:::

## Union-find: czy te dwa elementy są w jednej grupie

**Union-find**, inaczej **zbiory rozłączne (disjoint set union, DSU)**, trzyma elementy podzielone na grupy
i obsługuje dwie operacje:
- `znajdz(x)`: zwraca przedstawiciela grupy, do której należy `x`,
- `polacz(a, b)`: scala grupy elementów `a` i `b`.

Dwa elementy są w tej samej grupie wtedy, gdy `znajdz` zwraca dla nich to samo.

Każda grupa to drzewo zapisane w tablicy `rodzic`. Korzeń drzewa jest przedstawicielem i wskazuje sam na siebie.

```python
rodzic = list(range(n))
ranga = [0] * n

def znajdz(x):
    while rodzic[x] != x:
        rodzic[x] = rodzic[rodzic[x]]   # skracanie ścieżki
        x = rodzic[x]
    return x

def polacz(a, b):
    a, b = znajdz(a), znajdz(b)
    if a == b:
        return False                     # już w jednej grupie
    if ranga[a] < ranga[b]:
        a, b = b, a
    rodzic[b] = a                        # niższe drzewo pod wyższe
    if ranga[a] == ranga[b]:
        ranga[a] += 1
    return True
```

Dwie optymalizacje, które trzeba umieć nazwać:
- **Kompresja ścieżek (path compression):** w czasie `znajdz` przepinasz odwiedzane wierzchołki bliżej
  korzenia. Kod wyżej używa prostej odmiany (każdy wierzchołek przepina się do dziadka), która daje tę samą
  gwarancję. Następne pytania o te elementy są krótsze.
- **Łączenie według rangi (union by rank)** albo **według rozmiaru (union by size):** korzeń niższego albo
  mniejszego drzewa podpinasz pod korzeń wyższego albo większego. Drzewa nie wyrastają w długie łańcuchy.

Z obiema naraz ciąg m operacji na n elementach kosztuje O(m · α(n)), gdzie α to odwrotność funkcji Ackermanna.
Dla każdego n, które zmieści się w komputerze, α(n) ≤ 4, więc mówi się „prawie O(1) na operację”
(zamortyzowane). Bez żadnej optymalizacji drzewo może stać się łańcuchem i jedno `znajdz` kosztuje O(n).

Kiedy sięgać po union-find: połączenia **tylko przybywają** i pytasz o spójność (czy a i b są połączone,
ile jest grup, czy nowa krawędź zamyka cykl). Usuwać krawędzi ta struktura nie umie.

:::code_output{id=dsu-grupy}
code: |
  rodzic = list(range(6))

  def znajdz(x):
      while rodzic[x] != x:
          rodzic[x] = rodzic[rodzic[x]]
          x = rodzic[x]
      return x

  grupy = 6
  for a, b in [(0, 1), (2, 3), (1, 0), (3, 1), (4, 4)]:
      ra, rb = znajdz(a), znajdz(b)
      if ra != rb:
          rodzic[rb] = ra
          grupy -= 1
  print(grupy, znajdz(0) == znajdz(2), znajdz(4) == znajdz(5))
answer: "3 True False"
distractors: ["1 True True", "2 True False", "3 False False"]
why: "Udane są trzy połączenia: (0, 1), (2, 3) i (3, 1). Para (1, 0) jest już w jednej grupie, a (4, 4) łączy element z samym sobą. Z sześciu grup zostają trzy: {0, 1, 2, 3}, {4} i {5}."
:::

:::find_bug{id=dsu-bez-korzeni}
question: "Funkcja ma zwrócić liczbę grup. Dla `n = 3` i krawędzi `[(0, 1), (1, 2), (0, 2)]` zwraca 0 zamiast 1. W której linii jest błąd?"
code: |
  def ile_grup(n, krawedzie):
      rodzic = list(range(n))

      def znajdz(x):
          while rodzic[x] != x:
              x = rodzic[x]
          return x

      grupy = n
      for a, b in krawedzie:
          if a != b:
              rodzic[znajdz(b)] = znajdz(a)
              grupy -= 1
      return grupy
bug_lines: [11]
fix: "if znajdz(a) != znajdz(b):"
why: "Porównywać trzeba przedstawicieli grup, a nie same elementy. Krawędź (0, 2) łączy dwa różne elementy, które są już w jednej grupie, więc nie wolno drugi raz zmniejszyć licznika. Ten sam test wykrywa krawędź zamykającą cykl."
:::

:::quiz_single{id=czas-naiwny-find}
question: "Ta wersja nie ma kompresji ścieżek ani łączenia według rangi. Ile w najgorszym razie kosztuje jedno wywołanie `znajdz` przy n elementach?"
code: |
  rodzic = list(range(n))

  def znajdz(x):
      while rodzic[x] != x:
          x = rodzic[x]
      return x

  def polacz(a, b):
      rodzic[znajdz(a)] = znajdz(b)
options:
  - {text: "O(n)", correct: true, why: "Ciąg polacz(0, 1), polacz(1, 2), polacz(2, 3) i tak dalej buduje łańcuch 0 → 1 → 2 → … Wtedy znajdz(0) musi przejść przez wszystkie n elementów."}
  - {text: "O(1)", correct: false, why: "Stały czas byłby wtedy, gdyby każdy element wskazywał od razu na korzeń. Bez optymalizacji nic tego nie gwarantuje."}
  - {text: "O(log n)", correct: false, why: "Tyle daje samo łączenie według rangi albo rozmiaru, bo wtedy wysokość drzewa nie przekracza log n. Tutaj drzewo może być łańcuchem."}
  - {text: "O(α(n)), czyli prawie stały", correct: false, why: "To wynik dla wersji z kompresją ścieżek i łączeniem według rangi naraz. Ten kod nie ma żadnej z nich."}
:::

## Minimalne drzewo rozpinające: Kruskal i Prim

**Drzewo rozpinające (spanning tree)** grafu spójnego to wybór krawędzi, który łączy wszystkie wierzchołki
i nie ma cyklu. Ma zawsze V − 1 krawędzi. **Minimalne drzewo rozpinające (minimum spanning tree, MST)** to
takie drzewo o najmniejszej sumie wag: najtańsza sieć kabli, która łączy wszystkie budynki.

Oba klasyczne algorytmy są zachłanne i oba opierają się na **własności przekroju (cut property)**: jeśli
podzielisz wierzchołki na dwie części, to najtańsza krawędź łącząca te części należy do jakiegoś MST.

**Algorytm Kruskala:** posortuj krawędzie rosnąco po wadze. Bierz je po kolei i dodawaj do drzewa tylko te,
które łączą dwie różne grupy. Do tego sprawdzenia służy union-find.

```python
def kruskal(n, krawedzie):
    rodzic = list(range(n))

    def znajdz(x):
        while rodzic[x] != x:
            rodzic[x] = rodzic[rodzic[x]]
            x = rodzic[x]
        return x

    koszt = 0
    for w, a, b in sorted(krawedzie):
        ra, rb = znajdz(a), znajdz(b)
        if ra != rb:
            rodzic[rb] = ra
            koszt += w
    return koszt
```

Czas to O(E log E): dominuje sortowanie, a operacje union-find są prawie stałe.

**Algorytm Prima:** zacznij od dowolnego wierzchołka i rozrastaj jedno drzewo. W każdym kroku dołącz
najtańszą krawędź, która wychodzi z drzewa do wierzchołka spoza niego. Z kopcem krawędzi wygląda to prawie
jak Dijkstra i kosztuje O(E log V). Różnica: w kopcu leży waga samej krawędzi, a nie odległość od źródła.

Który wybrać:
- masz listę krawędzi i graf jest rzadki: Kruskal (krótki kod, o ile umiesz napisać union-find),
- graf jest gęsty albo pełny (każdy z każdym): Prim z tablicą zamiast kopca działa w O(V²) i nie musi
  sortować V² krawędzi.

Jeśli graf nie jest spójny, drzewo rozpinające nie istnieje. Kruskal zatrzyma się wtedy z mniej niż V − 1
wybranymi krawędziami i po tym to poznasz.

:::cloze{id=mst-liczby}
text: "Drzewo rozpinające grafu spójnego o 10 wierzchołkach ma dokładnie {{c1::9}} krawędzi. Dodanie do niego jakiejkolwiek jeszcze jednej krawędzi grafu tworzy dokładnie {{c2::1}} cykl."
accept: {c1: ["dziewięć", "dziewiec"], c2: ["jeden"]}
explanation: "Drzewo o V wierzchołkach ma V − 1 krawędzi. Między każdymi dwoma wierzchołkami drzewa jest dokładnie jedna droga, więc nowa krawędź razem z tą drogą zamyka jeden cykl. Dlatego Kruskal odrzuca krawędź, której końce są już w jednej grupie."
:::

:::order{id=kroki-kruskala}
question: "Ułóż kroki algorytmu Kruskala w kolejności."
steps:
  - "Utwórz union-find, w którym każdy wierzchołek jest osobną grupą"
  - "Posortuj krawędzie rosnąco po wadze"
  - "Weź kolejną najtańszą krawędź (a, b)"
  - "Sprawdź, czy znajdz(a) i znajdz(b) dają różne grupy"
  - "Jeśli tak, połącz grupy i dodaj wagę krawędzi do kosztu"
  - "Zakończ, gdy wybrano V − 1 krawędzi albo krawędzie się skończyły"
explanation: "Sortowanie sprawia, że krawędzie rozpatrujesz od najtańszej. Sprawdzenie grup odrzuca krawędzie, które zamknęłyby cykl. Po V − 1 wybranych krawędziach drzewo jest gotowe i resztę można pominąć."
:::

:::quiz_single{id=czas-kruskal}
question: "Jaka jest złożoność czasowa tej funkcji dla V wierzchołków i E krawędzi?"
code: |
  def kruskal(n, krawedzie):
      rodzic = list(range(n))

      def znajdz(x):
          while rodzic[x] != x:
              rodzic[x] = rodzic[rodzic[x]]
              x = rodzic[x]
          return x

      koszt = 0
      for w, a, b in sorted(krawedzie):
          ra, rb = znajdz(a), znajdz(b)
          if ra != rb:
              rodzic[rb] = ra
              koszt += w
      return koszt
options:
  - {text: "O(E log E)", correct: true, why: "Najdroższe jest `sorted(krawedzie)`. Pętla wykonuje 2E wywołań `znajdz`, które dzięki skracaniu ścieżek nie kosztują łącznie więcej niż sortowanie."}
  - {text: "O(E)", correct: false, why: "Samo przejście po krawędziach jest prawie liniowe, ale najpierw trzeba je posortować, a to kosztuje O(E log E)."}
  - {text: "O(V · E)", correct: false, why: "Tak byłoby, gdyby każde łączenie przepisywało etykiety wszystkich wierzchołków. Union-find robi to w czasie prawie stałym."}
  - {text: "O(V²)", correct: false, why: "To Prim z tablicą dla grafu gęstego. Kruskal zależy od liczby krawędzi, które musi posortować."}
:::

## Sprawdź się

:::match{id=problem-algorytm}
question: "Dopasuj problem do narzędzia."
pairs:
  - {left: "Najmniejsze opóźnienie między serwerami, opóźnienia łączy są różne i nieujemne", right: "Dijkstra z kopcem"}
  - {left: "Najkrótsza droga w labiryncie, każdy krok kosztuje tyle samo", right: "BFS"}
  - {left: "Najtańszy przelot z najwyżej k przesiadkami", right: "Bellman-Ford z k + 1 rundami"}
  - {left: "Najtańszy zestaw kabli łączący wszystkie budynki", right: "minimalne drzewo rozpinające"}
  - {left: "Czy dwa konta należą do tej samej osoby, gdy powiązania tylko przybywają", right: "union-find"}
explanation: "Równe koszty to BFS. Różne nieujemne koszty to Dijkstra. Limit liczby krawędzi albo ujemne wagi to Bellman-Ford. Połączyć wszystko najtaniej to MST. Pytania o spójność przy samych dodawaniach to union-find."
:::

:::quiz_multi{id=fakty-grafy-wagi}
question: "Które zdania są prawdziwe?"
options:
  - {text: "W algorytmie Dijkstry z `heapq` ten sam wierzchołek może być w kopcu kilka razy", correct: true, why: "`heapq` nie potrafi poprawić istniejącego wpisu, więc każda poprawa odległości dokłada nowy. Stare wpisy pomija warunek `d > odl[u]`."}
  - {text: "Minimalne drzewo rozpinające zawsze zawiera najkrótsze drogi z wybranego wierzchołka do pozostałych", correct: false, why: "MST minimalizuje sumę wszystkich krawędzi drzewa, a nie długości dróg. W trójkącie o wagach 2, 2, 3 MST bierze krawędzie 2 i 2, a najkrótsza droga między ich końcami to krawędź 3, nie 4."}
  - {text: "Union-find z kompresją ścieżek i łączeniem według rangi obsługuje operację w zamortyzowanym czasie prawie stałym", correct: true, why: "Dokładnie O(α(n)), a odwrotność funkcji Ackermanna nie przekracza 4 dla żadnych praktycznych danych."}
  - {text: "Union-find potrafi szybko rozdzielić grupę po usunięciu krawędzi", correct: false, why: "Struktura obsługuje tylko łączenie. Usuwanie krawędzi wymaga innego podejścia, na przykład przetwarzania zdarzeń od końca, gdy wszystkie są znane z góry."}
  - {text: "Algorytm Bellmana-Forda działa poprawnie także z krawędziami o ujemnych wagach, o ile nie ma ujemnego cyklu", correct: true, why: "Relaksuje wszystkie krawędzie V − 1 razy i nie zakłada, że odległość raz ustalona już się nie zmieni."}
:::

## Praktyka

Zadania robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.
Limit: 30 min na zadanie. Najpierw narysuj mały graf na kartce i przejdź algorytm ręcznie, potem pisz kod.

:::task{ref=tasks/t1-czas-rozgloszenia}
:::

:::task{ref=tasks/t2-trasa-z-przesiadkami}
:::

:::task{ref=tasks/t3-dobudowa-sieci}
:::

:::task{ref=tasks/t4-najwieksza-grupa}
:::

:::task{ref=tasks/t5-najlatwiejsza-trasa}
:::

:::task{ref=tasks/t6-kabel-miedzy-budynkami}
:::

## Do zeszytu i po angielsku

- Dlaczego BFS nie znajduje najkrótszej drogi w grafie z wagami?
- Co to jest leniwe usuwanie w algorytmie Dijkstry i po co warunek `d > odl[u]`?
- Kiedy zamiast Dijkstry potrzebny jest Bellman-Ford? Ile kosztuje i jak wykrywa ujemny cykl?
- Jakie dwie optymalizacje ma union-find i co każda z nich robi?
- Czym różnią się algorytmy Kruskala i Prima? Kiedy który wybierzesz?

### Po rozwiązaniu zadań
- Zadanie 2: dlaczego każda runda musi czytać z kopii tablicy sprzed rundy?
- Zadanie 5: dlaczego algorytm Dijkstry działa także wtedy, gdy koszt trasy to maksimum, a nie suma?

### Po angielsku (2 min, na głos)

Wyjaśnij rozwiązanie zadania 1. Zwroty: *"This is a single-source shortest path problem with non-negative
weights, so I'll use Dijkstra's algorithm with a min-heap"*, *"I skip stale heap entries by comparing the
popped distance with the best known one"*, *"The time complexity is O of E log V"*, *"To check whether two
nodes are connected I use a union-find with path compression and union by rank"*.
