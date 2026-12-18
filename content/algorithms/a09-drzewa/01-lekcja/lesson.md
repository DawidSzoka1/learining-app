---
id: a09-drzewa.l01
title: "Drzewa binarne, BFS i DFS"
estimated_minutes: 75
objectives:
  - "\"Przechodzę drzewo w głąb (preorder, inorder, postorder) i wszerz (BFS z `deque`) i wiem, kiedy którego użyć\""
  - "\"Piszę rekurencję na drzewie: przypadek bazowy dla `None` i złożenie wyników z lewego i prawego poddrzewa\""
  - "\"Oceniam czas i pamięć przejścia drzewa: O(n) czasu, O(h) pamięci dla DFS i O(w) dla BFS\""
---

**Cel lekcji:** umieć przejść całe drzewo na dwa sposoby (w głąb i wszerz) i napisać funkcję rekurencyjną, która
zwraca wynik dla poddrzewa.

## Teoria

**Drzewo binarne** składa się z węzłów. Każdy węzeł ma wartość i najwyżej dwoje dzieci: lewe i prawe.
Węzeł na samej górze to **korzeń** (root). Węzeł bez dzieci to **liść** (leaf). Puste drzewo to `None`.

```python
class Wezel:
    def __init__(self, wartosc, lewy=None, prawy=None):
        self.wartosc = wartosc
        self.lewy = lewy
        self.prawy = prawy
```

Gdzie to spotkasz: drzewo folderów, DOM w przeglądarce, JSON zagnieżdżony w JSON, indeksy w bazie danych
(B-tree), drzewa decyzyjne w ML.

**DFS (depth-first search, w głąb):** idziesz jedną gałęzią do samego dołu, potem wracasz. Najprościej
rekurencją. Trzy kolejności odwiedzania:

| Kolejność | Co po czym | Typowe użycie |
|---|---|---|
| preorder | węzeł, lewe, prawe | kopiowanie drzewa, ścieżki od korzenia |
| inorder | lewe, węzeł, prawe | w BST daje wartości posortowane rosnąco |
| postorder | lewe, prawe, węzeł | wynik węzła zależy od wyników dzieci (wysokość, rozmiar) |

**BFS (breadth-first search, wszerz):** odwiedzasz węzły poziomami, od góry. Potrzebna kolejka:
`collections.deque`, `append` na końcu i `popleft` z początku, oba w O(1).

**BST (binary search tree):** dla każdego węzła wszystko w lewym poddrzewie jest mniejsze, a wszystko
w prawym większe. Uwaga: całe poddrzewo, a nie tylko bezpośrednie dziecko.

| Operacja | Czas | Pamięć |
|---|---|---|
| DFS po całym drzewie | O(n) | O(h), stos rekurencji (h to wysokość) |
| BFS po całym drzewie | O(n) | O(w), kolejka (w to najszerszy poziom) |
| szukanie w BST | O(h) | O(1) pętlą, O(h) rekurencją |

Wysokość `h` to O(log n) w drzewie zrównoważonym i O(n) w najgorszym przypadku (drzewo jak lista).

Rzeczy do zapamiętania:
- Rekurencja na drzewie ma zawsze dwie części: **przypadek bazowy** (`if wezel is None`) i złożenie wyników
  z lewego i prawego poddrzewa.
- Zanim napiszesz kod, odpowiedz: co funkcja zwraca dla pustego drzewa, a co dla liścia?
- Do kolejki używaj `deque`. `lista.pop(0)` kosztuje O(n).
- Python ma limit głębokości rekurencji (domyślnie ok. 1000). Na rozmowie wystarczy o tym wspomnieć.
- Sprawdzaj `wezel is None`, a nie `not wezel.wartosc`. Wartość 0 jest poprawną wartością.

## Sprawdź się

:::code_output{id=postorder}
question: "Co wypisze ten kod? (`l` to lewe dziecko, `p` to prawe)"
code: |
  class W:
      def __init__(s, v, l=None, p=None):
          s.v, s.l, s.p = v, l, p

  def post(w):
      if w is None:
          return []
      return post(w.l) + post(w.p) + [w.v]

  d = W(1, W(2, W(4), W(5)), W(3))
  print(post(d))
answer: "[4, 5, 2, 3, 1]"
distractors: ["[1, 2, 4, 5, 3]", "[4, 2, 5, 1, 3]", "[1, 2, 3, 4, 5]"]
why: "Postorder: najpierw całe lewe poddrzewo (4, 5, 2), potem prawe (3), na końcu węzeł (1). `[1, 2, 4, 5, 3]` to preorder, `[4, 2, 5, 1, 3]` to inorder, a `[1, 2, 3, 4, 5]` to BFS."
:::

:::code_output{id=pop-zamiast-popleft}
question: "Dzieci węzła x to 2x i 2x + 1 (dla x < 4). Co wypisze kod, w którym zamiast `popleft()` jest `pop()`?"
code: |
  from collections import deque
  q = deque([1])
  out = []
  while q:
      x = q.pop()
      out.append(x)
      if x < 4:
          q.append(2 * x)
          q.append(2 * x + 1)
  print(out)
answer: "[1, 3, 7, 6, 2, 5, 4]"
distractors: ["[1, 2, 3, 4, 5, 6, 7]", "[1, 2, 4, 5, 3, 6, 7]", "[1, 3, 2, 7, 6, 5, 4]"]
why: "`pop()` zdejmuje z końca, więc `deque` działa jak stos i wychodzi DFS, który zawsze wchodzi najpierw w ostatnio dodane (prawe) dziecko. BFS `[1, 2, 3, ...]` dałoby dopiero `popleft()`."
:::

:::code_output{id=limit-rekurencji}
code: |
  def glebokosc(n):
      if n == 0:
          return 0
      return 1 + glebokosc(n - 1)

  try:
      print(glebokosc(500))
      print(glebokosc(5000))
  except RecursionError:
      print("RecursionError")
answer: |
  500
  RecursionError
distractors: ["500\n5000", "RecursionError", "500"]
why: "Domyślny limit głębokości rekurencji w Pythonie to 1000 (`sys.getrecursionlimit()`). 500 wywołań się mieści, 5000 już nie. Tak samo skończy się rekurencyjny DFS na drzewie, które ma kilka tysięcy poziomów (np. drzewo jak lista)."
:::

:::quiz_single{id=pamiec-dfs-lista}
question: "Drzewo ma n węzłów i każdy węzeł ma tylko prawe dziecko (drzewo jak lista). Ile dodatkowej pamięci zużywa ta funkcja?"
code: |
  def poziomy(w):
      if w is None:
          return 0
      return 1 + max(poziomy(w.lewy), poziomy(w.prawy))
options:
  - {text: "O(n)", correct: true, why: "Rekurencja schodzi na głębokość n, a każde niezakończone wywołanie trzyma ramkę na stosie wywołań. Pamięć DFS to O(h), a tu h = n."}
  - {text: "O(1)", correct: false, why: "Funkcja nie tworzy list, ale stos wywołań też jest pamięcią: n ramek naraz."}
  - {text: "O(log n)", correct: false, why: "Tak byłoby w drzewie zrównoważonym, gdzie h = O(log n). Drzewo jak lista ma h = n."}
:::

:::quiz_single{id=pamiec-bfs-pelne}
question: "`korzen` to pełne drzewo binarne o n węzłach (wszystkie piętra zapełnione). Jaka jest dodatkowa pamięć tego kodu?"
code: |
  from collections import deque

  def policz(korzen):
      kolejka = deque([korzen])
      ile = 0
      while kolejka:
          w = kolejka.popleft()
          ile += 1
          for d in (w.lewy, w.prawy):
              if d is not None:
                  kolejka.append(d)
      return ile
options:
  - {text: "O(n)", correct: true, why: "W pewnym momencie w kolejce jest całe ostatnie piętro, a w pełnym drzewie to około n/2 węzłów. Pamięć BFS to O(w), a tu w ≈ n/2."}
  - {text: "O(log n)", correct: false, why: "O(log n) to wysokość pełnego drzewa, czyli pamięć DFS. BFS trzyma całe piętro, nie jedną ścieżkę."}
  - {text: "O(1)", correct: false, why: "Kolejka rośnie razem z szerokością piętra."}
:::

:::quiz_single{id=czas-pop0}
question: "Ten BFS używa zwykłej listy zamiast `deque`. Jaki jest czas dla pełnego drzewa o n węzłach?"
code: |
  def policz(korzen):
      kolejka = [korzen]
      ile = 0
      while kolejka:
          w = kolejka.pop(0)
          ile += 1
          for d in (w.lewy, w.prawy):
              if d is not None:
                  kolejka.append(d)
      return ile
options:
  - {text: "O(n²)", correct: true, why: "`pop(0)` przesuwa wszystkie pozostałe elementy listy o jedno miejsce, więc kosztuje tyle, ile elementów jest w kolejce. W pełnym drzewie kolejka ma do n/2 elementów, więc n zdjęć kosztuje razem O(n²)."}
  - {text: "O(n)", correct: false, why: "Byłoby O(n) z `deque.popleft()`, które działa w O(1). `list.pop(0)` działa w O(długość listy)."}
  - {text: "O(n log n)", correct: false, why: "Nic tu nie dzieli problemu na pół. Koszt `pop(0)` rośnie liniowo z długością kolejki."}
:::

:::quiz_single{id=czas-srednica-naiwna}
question: "Jaki jest czas tej funkcji w najgorszym przypadku (drzewo o n węzłach)?"
code: |
  def wys(w):
      if w is None:
          return 0
      return 1 + max(wys(w.lewy), wys(w.prawy))

  def srednica(w):
      if w is None:
          return 0
      przez = wys(w.lewy) + wys(w.prawy)
      return max(przez, srednica(w.lewy), srednica(w.prawy))
options:
  - {text: "O(n²)", correct: true, why: "`wys` jest liczona od nowa w każdym węźle i kosztuje tyle, ile ma poddrzewo. W drzewie jak lista to (n − 1) + (n − 2) + ... = O(n²). Poprawka: jedna funkcja, która zwraca wysokość i po drodze aktualizuje najlepszy wynik."}
  - {text: "O(n)", correct: false, why: "Każdy węzeł jest odwiedzany przez `wys` wiele razy: raz dla każdego swojego przodka."}
  - {text: "O(n log n)", correct: false, why: "Tyle wyjdzie dla drzewa zrównoważonego. Pytanie dotyczy najgorszego przypadku, czyli drzewa jak lista."}
  - {text: "O(2ⁿ)", correct: false, why: "Każde wywołanie `wys` jest liniowe względem swojego poddrzewa, nie ma tu wykładniczego rozgałęzienia."}
:::

:::find_bug{id=zero-to-nie-none}
question: "Funkcja ma zwrócić sumę wartości w drzewie. Dla drzewa `[0, 5, 7]` zwraca 0 zamiast 12, a dla `[3, 0, 4, 9]` zwraca 7 zamiast 16. W której linii jest błąd?"
code: |
  def suma(w):
      if not w or not w.wartosc:
          return 0
      return w.wartosc + suma(w.lewy) + suma(w.prawy)
bug_lines: [2]
fix: "if w is None:"
why: "`not w.wartosc` jest prawdą dla wartości 0, więc funkcja odcina węzeł z zerem razem z całym jego poddrzewem. Przypadek bazowy to tylko brak węzła: `w is None`."
:::

:::find_bug{id=droga-bez-kopii}
question: "Funkcja ma zwrócić wszystkie drogi od korzenia do liścia. Dla drzewa `[1, 2, 3]` zwraca `[[], []]` zamiast `[[1, 2], [1, 3]]`. W której linii jest błąd?"
code: |
  def sciezki(korzen):
      wynik, droga = [], []
      def idz(w):
          if w is None:
              return
          droga.append(w.wartosc)
          if w.lewy is None and w.prawy is None:
              wynik.append(droga)
          idz(w.lewy)
          idz(w.prawy)
          droga.pop()
      idz(korzen)
      return wynik
bug_lines: [8]
fix: "wynik.append(list(droga))"
why: "Do wyniku trafia ta sama lista `droga`, a nie jej kopia. Później `droga.pop()` zdejmuje z niej wszystko, więc na końcu wynik zawiera dwa odwołania do jednej pustej listy."
:::

:::true_false{id=bst-tylko-dzieci}
statement: "Jeśli każdy węzeł jest większy od swojego lewego dziecka i mniejszy od prawego dziecka, to drzewo jest poprawnym BST."
answer: false
why: "Reguła dotyczy całych poddrzew. W drzewie `[10, 5, 15, None, 12]` węzeł 5 ma prawe dziecko 12 i lokalnie wszystko się zgadza, ale 12 leży w lewym poddrzewie 10, a jest większe od 10."
:::

:::match{id=ktore-przejscie}
question: "Dopasuj zadanie do sposobu przejścia drzewa."
pairs:
  - {left: "Wypisz wartości BST rosnąco", right: "inorder"}
  - {left: "Policz wysokość albo rozmiar drzewa", right: "postorder"}
  - {left: "Zbierz drogi od korzenia do liści", right: "preorder z bieżącą ścieżką"}
  - {left: "Wypisz wartości piętro po piętrze", right: "BFS z kolejką"}
explanation: "Inorder odwiedza lewe poddrzewo (mniejsze) przed węzłem, a prawe (większe) po nim. Postorder ma wyniki dzieci przed węzłem. Preorder dopisuje węzeł do drogi, zanim zejdzie niżej. BFS odwiedza węzły poziomami."
:::

:::cloze{id=szukanie-bst}
text: "Szukanie w BST kosztuje O(h), gdzie h to wysokość. W drzewie zrównoważonym to O({{c1::log n}}), a w drzewie jak lista O({{c2::n}})."
accept: {c1: ["logn", "log(n)", "log2 n"], c2: ["N"]}
explanation: "Na każdym kroku schodzisz o jeden poziom w lewo albo w prawo, więc liczba kroków to co najwyżej wysokość. Zrównoważone drzewo z n węzłami ma około log₂ n poziomów, a drzewo jak lista ma n poziomów."
:::


## Praktyka

Zadania robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.
Limit: 25 min na zadanie. Najpierw rozpisz przykład na kartce, potem pisz kod.

:::task{ref=tasks/t1-liczba-poziomow}
:::

:::task{ref=tasks/t2-wartosci-pietrami}
:::

:::task{ref=tasks/t3-sciezki-decyzji}
:::

:::task{ref=tasks/t4-czy-drzewo-wyszukiwania}
:::

:::task{ref=tasks/t5-wspolny-przelozony}
:::

:::task{ref=tasks/t6-najdluzsza-trasa}
:::

## Do zeszytu

- Czym różni się DFS od BFS i jakiej struktury pomocniczej używa każdy z nich?
- Co to jest przypadek bazowy w rekurencji i co się stanie, gdy go zabraknie?
- Jaką własność ma BST i w jakiej kolejności trzeba je przejść, żeby dostać wartości posortowane?
- Dlaczego pamięć DFS zależy od wysokości drzewa, a pamięć BFS od jego szerokości?

### Po rozwiązaniu zadań
- Zadanie 4: dlaczego nie wystarczy porównać węzła tylko z jego dziećmi?
- Zadanie 6: dlaczego funkcja pomocnicza zwraca co innego niż ostateczny wynik zadania?

## Po angielsku (2 min, na głos)

Wyjaśnij rozwiązanie zadania 1. Zwroty: *"The base case is an empty subtree"*, *"I solve the problem
recursively for the left and the right subtree"*, *"I visit every node once, so the time complexity is O(n)"*.
