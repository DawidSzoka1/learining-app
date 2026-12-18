---
id: a11-grafy.l01
title: "Grafy: BFS, DFS, sortowanie topologiczne"
estimated_minutes: 75
objectives:
  - "\"Buduję listę sąsiedztwa z listy połączeń i przechodzę graf BFS albo DFS ze zbiorem odwiedzonych\""
  - "\"Wybieram BFS do najkrótszej drogi bez wag, przejście z każdego nieodwiedzonego wierzchołka do składowych i algorytm Kahna do kolejności zależności\""
  - "\"Oceniam czas i pamięć przejścia grafu: O(V + E) dla grafu i O(wiersze × kolumny) dla siatki\""
---

**Cel lekcji:** umieć zamienić listę połączeń na listę sąsiedztwa i przejść graf tak, żeby nie odwiedzić
niczego dwa razy.

## Teoria

**Graf** to wierzchołki (nodes, vertices) i krawędzie (edges) między nimi. Drzewo jest szczególnym grafem.
W ogólnym grafie nie ma korzenia, mogą być **cykle** i osobne, niepołączone części.

- **Nieskierowany (undirected):** połączenie działa w obie strony (kabel między serwerami).
- **Skierowany (directed):** połączenie ma kierunek (usługa A zależy od usługi B).

Gdzie to spotkasz: sieć serwerów, zależności między usługami albo pakietami, kolejność migracji i wdrożeń,
mapy i siatki (grid), relacje między użytkownikami.

**Lista sąsiedztwa (adjacency list)** to słownik: wierzchołek → lista sąsiadów. Prawie zawsze pierwszy krok
zadania.

```python
from collections import defaultdict

sasiedzi = defaultdict(list)
for a, b in polaczenia:
    sasiedzi[a].append(b)
    sasiedzi[b].append(a)      # tę linię pomijasz w grafie skierowanym
```

**Siatka (grid)** też jest grafem: komórka `(w, k)` to wierzchołek, a sąsiedzi to komórki obok. Nie budujesz
słownika, tylko liczysz sąsiadów: `for dw, dk in ((1, 0), (-1, 0), (0, 1), (0, -1))`.

**Przechodzenie:** BFS (kolejka, `deque`) i DFS (rekurencja albo stos) działają jak na drzewie, z jedną
różnicą: potrzebujesz zbioru **`odwiedzone`**. Bez niego na pierwszym cyklu wpadasz w pętlę bez końca.

| Operacja | Czas | Pamięć |
|---|---|---|
| budowa listy sąsiedztwa | O(V + E) | O(V + E) |
| BFS albo DFS po całym grafie | O(V + E) | O(V) |
| BFS albo DFS po siatce | O(wiersze × kolumny) | O(wiersze × kolumny) |
| sortowanie topologiczne | O(V + E) | O(V) |

V to liczba wierzchołków, E to liczba krawędzi.

Rzeczy do zapamiętania:
- **BFS znajduje najkrótszą drogę** liczoną w krawędziach, bo odwiedza wierzchołki w kolejności odległości
  od startu. DFS tego nie gwarantuje.
- W BFS dodawaj wierzchołek do `odwiedzone` w chwili wkładania do kolejki, a nie przy wyjmowaniu. Inaczej ten
  sam wierzchołek trafi do kolejki wiele razy.
- **Spójne składowe (connected components):** pętla po wszystkich wierzchołkach, a z każdego jeszcze
  nieodwiedzonego startujesz nowe przejście. Liczba startów to liczba składowych.
- **Sortowanie topologiczne (topological sort):** kolejność wierzchołków grafu skierowanego, w której każda
  zależność stoi przed tym, co od niej zależy. Istnieje tylko wtedy, gdy graf nie ma cyklu. Dwa klasyczne
  sposoby: algorytm Kahna (licznik niespełnionych zależności plus kolejka) albo DFS z trzema stanami
  wierzchołka (nieodwiedzony, w trakcie, gotowy).
- Wierzchołek bez żadnej krawędzi też istnieje. Łatwo go zgubić, gdy graf budujesz tylko z listy połączeń.

## Sprawdź się

:::code_output{id=bfs-odleglosci}
question: "Graf jest skierowany. Co wypisze ten kod?"
code: |
  from collections import deque
  g = {1: [2, 3], 2: [4], 3: [4], 4: [5], 5: []}
  odl = {1: 0}
  q = deque([1])
  while q:
      u = q.popleft()
      for v in g[u]:
          if v not in odl:
              odl[v] = odl[u] + 1
              q.append(v)
  print(odl)
answer: "{1: 0, 2: 1, 3: 1, 4: 2, 5: 3}"
distractors: ["{1: 0, 2: 1, 3: 2, 4: 3, 5: 4}", "{1: 0, 2: 1, 3: 1, 4: 3, 5: 4}", "{1: 0, 2: 1, 3: 1, 4: 2, 5: 2}"]
why: "BFS zapisuje odległość przy pierwszym dotarciu. Do 4 prowadzą dwie drogi długości 2 (przez 2 albo przez 3), a gdy 3 próbuje ją dodać, 4 już jest w `odl` i nic się nie zmienia. 5 leży o jedną krawędź dalej niż 4."
:::

:::code_output{id=defaultdict-tworzy-klucze}
code: |
  from collections import defaultdict
  s = defaultdict(list)
  s["a"].append("b")
  for v in s["z"]:
      pass
  print(len(s))
answer: "2"
distractors: ["1", "0", "KeyError: 'z'"]
why: "Samo odczytanie `s[\"z\"]` z `defaultdict` tworzy klucz `\"z\"` z pustą listą. Jeśli potem liczysz wierzchołki przez `len(s)` albo iterujesz po słowniku, pojawią się dodatkowe wierzchołki. Bez tworzenia kluczy odczytasz przez `s.get(u, [])`."
:::

:::true_false{id=dfs-najkrotsza}
statement: "W grafie bez wag DFS też znajduje najkrótszą drogę, jeśli zatrzymasz go przy pierwszym dotarciu do celu."
answer: false
why: "DFS idzie jedną gałęzią do końca. W grafie z krawędziami a-b, b-c, c-d i a-d może dojść do d drogą a-b-c-d (3 krawędzie), choć istnieje droga a-d (1 krawędź). BFS odwiedza wierzchołki w kolejności odległości, więc pierwsze dotarcie jest najkrótsze."
:::

:::quiz_single{id=czas-bfs-graf}
question: "Graf ma V wierzchołków i E połączeń. Jaki jest czas tej funkcji?"
code: |
  from collections import defaultdict, deque

  def osiagalne(polaczenia, start):
      s = defaultdict(list)
      for a, b in polaczenia:
          s[a].append(b)
          s[b].append(a)
      odw = {start}
      q = deque([start])
      while q:
          u = q.popleft()
          for v in s[u]:
              if v not in odw:
                  odw.add(v)
                  q.append(v)
      return len(odw)
options:
  - {text: "O(V + E)", correct: true, why: "Budowa słownika to O(E). Każdy wierzchołek wchodzi do kolejki raz, a jego lista sąsiadów jest przeglądana raz, więc razem przeglądasz 2E pozycji list."}
  - {text: "O(V · E)", correct: false, why: "Tak byłoby, gdyby dla każdego wierzchołka przeglądać całą listę połączeń. Lista sąsiedztwa daje od razu tylko sąsiadów."}
  - {text: "O(V²)", correct: false, why: "Tyle kosztuje przejście grafu zapisanego jako macierz V × V. Tu jest lista sąsiedztwa i zbiór, więc `in` kosztuje średnio O(1)."}
:::

:::quiz_single{id=czas-odwiedzone-lista}
question: "Ta wersja trzyma odwiedzone w liście. Jaki jest jej czas w najgorszym przypadku?"
code: |
  def osiagalne(s, start):
      odw = [start]
      stos = [start]
      while stos:
          u = stos.pop()
          for v in s[u]:
              if v not in odw:
                  odw.append(v)
                  stos.append(v)
      return len(odw)
options:
  - {text: "O(V · E)", correct: true, why: "`v not in odw` na liście przegląda ją całą: do V elementów. To sprawdzenie wykonuje się raz dla każdej z 2E pozycji list sąsiadów."}
  - {text: "O(V + E)", correct: false, why: "Tyle byłoby ze zbiorem (`set`), gdzie `in` działa średnio w O(1). Na liście `in` kosztuje O(długość listy)."}
  - {text: "O(E log V)", correct: false, why: "Lista nie jest posortowana i nikt nie szuka w niej binarnie. Sprawdzenie przegląda elementy po kolei."}
:::

:::quiz_single{id=pamiec-dfs-sciezka}
question: "Graf to ścieżka 0 - 1 - 2 - ... - (V − 1), a `start = 0`. Ile pamięci zużywa sam stos wywołań tej funkcji?"
code: |
  def dfs(s, u, odw):
      odw.add(u)
      for v in s[u]:
          if v not in odw:
              dfs(s, v, odw)
options:
  - {text: "O(V)", correct: true, why: "Każde wywołanie czeka, aż skończy się następne, więc na stosie jest naraz V ramek. Python domyślnie pozwala na około 1000 poziomów, więc dla V = 10 000 skończy się to `RecursionError`. Wersja z własnym stosem (listą) nie ma tego limitu."}
  - {text: "O(1)", correct: false, why: "Funkcja nie tworzy list, ale każde niezakończone wywołanie zajmuje ramkę na stosie wywołań."}
  - {text: "O(log V)", correct: false, why: "Ścieżka nie rozgałęzia się, więc rekurencja schodzi na pełną głębokość V."}
:::

:::quiz_single{id=czas-obszar-bez-wspolnych-odwiedzonych}
question: "Siatka ma n pól i same jedynki. Funkcja dla każdego pola liczy od nowa jego obszar (`rozmiar_obszaru` to BFS z własnym, nowym zbiorem odwiedzonych). Jaki jest czas?"
code: |
  def najwiekszy(mapa):
      best = 0
      for w in range(len(mapa)):
          for k in range(len(mapa[0])):
              if mapa[w][k] == 1:
                  r = rozmiar_obszaru(mapa, w, k)
                  best = max(best, r)
      return best
options:
  - {text: "O(n²)", correct: true, why: "Cała siatka to jeden obszar, więc każde z n wywołań przechodzi n pól. Wspólny zbiór odwiedzonych sprawia, że każde pole jest liczone raz: O(n)."}
  - {text: "O(n)", correct: false, why: "Tak byłoby, gdyby zbiór odwiedzonych był wspólny dla wszystkich startów, a pola już policzone były pomijane."}
  - {text: "O(n log n)", correct: false, why: "Nic tu nie dzieli problemu. Każde wywołanie od nowa przechodzi cały obszar."}
:::

:::find_bug{id=granice-siatki}
question: "Funkcja liczy pola obszaru zawierającego pole `(w, k)`. Dla `[[1, 1], [0, 1]]` i startu `(0, 0)` kończy się `IndexError: list index out of range` zamiast zwrócić 3. W której linii jest błąd?"
code: |
  def obszar(mapa, w, k):
      wiersze, kolumny = len(mapa), len(mapa[0])
      odw = {(w, k)}
      stos = [(w, k)]
      while stos:
          a, b = stos.pop()
          for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
              na, nb = a + da, b + db
              if (0 <= na <= wiersze and 0 <= nb <= kolumny
                      and mapa[na][nb] == 1
                      and (na, nb) not in odw):
                  odw.add((na, nb))
                  stos.append((na, nb))
      return len(odw)
bug_lines: [9]
fix: "if (0 <= na < wiersze and 0 <= nb < kolumny"
why: "Poprawne indeksy to 0 … wiersze − 1. Warunek `<=` przepuszcza `na == wiersze` albo `nb == kolumny`, a wtedy `mapa[na][nb]` wychodzi poza listę. Dla mapy `[[1, 0], [0, 0]]` błąd się nie ujawni: sąsiedzi pola `(0, 0)` to zera, więc kod nigdy nie sięga do indeksu 2. Dlatego testuj obszary, które dotykają prawej i dolnej krawędzi."
:::

:::find_bug{id=trzy-stany}
question: "Funkcja ma zwrócić kolejność wdrożenia albo `[]`, gdy jest cykl. Dla `{\"a\": [\"b\"], \"b\": [\"a\"]}` zwraca `['b', 'a']` zamiast `[]`, a dla `{\"a\": [], \"b\": [\"a\"]}` zwraca `[]` zamiast `['a', 'b']`. W której linii jest błąd?"
code: |
  def kolejnosc(zal):
      stan, wynik = {}, []
      def dfs(u):
          stan[u] = "w trakcie"
          for w in zal[u]:
              if stan.get(w) == "gotowe":
                  return False
              if w not in stan and not dfs(w):
                  return False
          stan[u] = "gotowe"
          wynik.append(u)
          return True
      for u in zal:
          if u not in stan and not dfs(u):
              return []
      return wynik
bug_lines: [6]
fix: "if stan.get(w) == \"w trakcie\":"
why: "Cykl oznacza powrót do wierzchołka, który jest jeszcze „w trakcie” (leży na bieżącej ścieżce DFS). Zależność „gotowa” jest w porządku, bo jest już w wyniku. Kod sprawdza odwrotny stan: przepuszcza cykl i odrzuca poprawną zależność."
:::

:::match{id=zadanie-technika}
question: "Dopasuj zadanie do techniki."
pairs:
  - {left: "Najmniej przesiadek między dwoma przystankami", right: "BFS z jednego źródła"}
  - {left: "Ile jest osobnych sieci w firmie", right: "przejście z każdego nieodwiedzonego wierzchołka"}
  - {left: "W jakiej kolejności wykonać migracje bazy", right: "sortowanie topologiczne"}
  - {left: "Po ilu minutach pożar obejmie cały las", right: "BFS z wieloma źródłami naraz"}
explanation: "Najkrótsza droga bez wag to BFS. Liczba startów przejścia to liczba składowych. Kolejność zależności to sortowanie topologiczne. Fala z wielu miejsc naraz to BFS, w którym na starcie wszystkie źródła są w kolejce."
:::


## Praktyka

Zadania robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.
Limit: 25 min na zadanie. Najpierw rozpisz przykład na kartce, potem pisz kod.

:::task{ref=tasks/t1-czy-sie-widza}
:::

:::task{ref=tasks/t2-najwiekszy-obszar}
:::

:::task{ref=tasks/t3-najmniej-przeskokow}
:::

:::task{ref=tasks/t4-siec-bez-zapasu}
:::

:::task{ref=tasks/t5-kolejnosc-wdrozenia}
:::

:::task{ref=tasks/t6-czas-aktualizacji}
:::

## Do zeszytu

- Czym różni się graf od drzewa i dlaczego w grafie potrzebny jest zbiór `odwiedzone`?
- Jak wygląda lista sąsiedztwa i czym różni się jej budowa dla grafu skierowanego i nieskierowanego?
- Który sposób przechodzenia daje najkrótszą drogę w krawędziach i dlaczego?
- Co to jest sortowanie topologiczne i kiedy nie istnieje?

### Po rozwiązaniu zadań
- Zadanie 4: jakie dwie własności sprawdzałeś i czy sama liczba połączeń by wystarczyła?
- Zadanie 6: dlaczego wszystkie serwery z nową wersją muszą wystartować jednocześnie, a nie jeden po drugim?

## Po angielsku (2 min, na głos)

Wyjaśnij rozwiązanie zadania 1. Zwroty: *"First I build an adjacency list from the edges"*, *"I keep a set
of visited nodes to avoid cycles"*, *"The time complexity is O(V + E)"*.
