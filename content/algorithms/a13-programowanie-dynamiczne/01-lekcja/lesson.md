---
id: a13-programowanie-dynamiczne.l01
title: "Programowanie dynamiczne"
estimated_minutes: 80
objectives:
  - "Rozpoznaję zadanie na programowanie dynamiczne: te same podproblemy wracają wiele razy, a wynik składa się z wyników mniejszych zadań"
  - "Zapisuję rozwiązanie w pięciu krokach: stan, przejście, przypadki bazowe, kolejność liczenia, miejsce odpowiedzi"
  - "Piszę tę samą rekurencję jako memoizację i jako tabulację i wiem, kiedy która jest wygodniejsza"
  - "Szacuję czas jako liczbę stanów razy pracę na stan i zwijam tabelę do jednego wiersza albo dwóch zmiennych"
sources:
  - title: "Dokumentacja Pythona: functools.cache i functools.lru_cache"
    url: "https://docs.python.org/3/library/functools.html"
    kind: docs
  - title: "MIT 6.006 (wiosna 2020), wykłady 15-18: Dynamic Programming"
    url: "https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/"
    kind: course
  - title: "Jeff Erickson, Algorithms, rozdz. 3 „Dynamic Programming”"
    url: "https://jeffe.cs.illinois.edu/teaching/algorithms/"
    kind: book
---

**Cel lekcji:** umieć zamienić wolną rekurencję na szybkie rozwiązanie, które każdy podproblem liczy tylko raz,
i podać jego złożoność.

## Kiedy pomaga programowanie dynamiczne

**Programowanie dynamiczne (dynamic programming, DP)** to rekurencja, która zapamiętuje wyniki. Pomaga, gdy
spełnione są dwa warunki:

1. **Podproblemy się powtarzają (overlapping subproblems).** Rekurencja wiele razy pyta o to samo.
2. **Optymalna podstruktura (optimal substructure).** Najlepszy wynik dużego zadania da się złożyć
   z najlepszych wyników mniejszych zadań.

Przykład: na ile sposobów wejdziesz na schody o `n` stopniach, jeśli robisz kroki po 1 albo 2 stopnie?
Ostatni krok miał długość 1 albo 2, więc wynik to suma wyników dla `n - 1` i `n - 2`:

```python
def schody(n):
    if n <= 1:
        return 1
    return schody(n - 1) + schody(n - 2)
```

Ta funkcja jest poprawna, ale bardzo wolna. `schody(5)` woła `schody(4)` i `schody(3)`. `schody(4)` znowu woła
`schody(3)`. Drzewo wywołań rośnie mniej więcej 1,6 raza z każdym stopniem, choć różnych pytań jest tylko
`n + 1`: od `schody(0)` do `schody(n)`. To jest sygnał, że DP pomoże.

Sama rekurencja nie wystarczy. W sortowaniu przez scalanie (merge sort) każda połowa tablicy jest inna,
podproblemy się nie powtarzają i nie ma czego zapamiętywać.

Na rozmowie zadania na DP poznasz po pytaniach: „ile jest sposobów”, „jaki jest najmniejszy koszt albo
największy zysk”, „czy da się”, przy czym decyzje podejmujesz po kolei i każda zmienia to, co zostaje do zrobienia.

:::quiz_single{id=czas-naiwna}
question: "Jaka jest złożoność czasowa tej funkcji?"
code: |
  def schody(n):
      if n <= 1:
          return 1
      return schody(n - 1) + schody(n - 2)
options:
  - {text: "Wykładnicza: O(2ⁿ), dokładniej około 1,6ⁿ wywołań", correct: true, why: "Każde wywołanie robi dwa kolejne, a wyników nikt nie zapamiętuje. Liczba wywołań rośnie jak liczby Fibonacciego, czyli około 1,618 raza na każdy stopień."}
  - {text: "O(n)", correct: false, why: "Tyle jest różnych argumentów, ale funkcja liczy każdy z nich wiele razy. O(n) dostaniesz dopiero po dodaniu zapamiętywania."}
  - {text: "O(n²)", correct: false, why: "Drzewo wywołań ma głębokość n i rozgałęzia się na dwa na każdym poziomie, więc rośnie wykładniczo, nie kwadratowo."}
  - {text: "O(log n)", correct: false, why: "Argument maleje o 1 albo 2, a nie o połowę, więc sama głębokość rekurencji to już n."}
:::

## Memoizacja: rekurencja z notatnikiem

**Memoizacja (memoization, podejście top-down)** zostawia rekurencję bez zmian i dodaje notatnik: słownik
`argumenty → wynik`. Przed liczeniem sprawdzasz notatnik, po policzeniu zapisujesz wynik.

```python
notatnik = {}

def schody(n):
    if n <= 1:
        return 1
    if n not in notatnik:
        notatnik[n] = schody(n - 1) + schody(n - 2)
    return notatnik[n]
```

W Pythonie to samo robi dekorator `functools.cache` (od Pythona 3.9; starszy odpowiednik to
`lru_cache(maxsize=None)`):

```python
from functools import cache

@cache
def schody(n):
    if n <= 1:
        return 1
    return schody(n - 1) + schody(n - 2)
```

Jak liczyć złożoność: **czas = liczba różnych stanów × praca na jeden stan**. Tutaj stanów jest `n + 1`,
a praca na stan to dwa odczyty i dodawanie, więc czas to O(n). Pamięć to O(n) na notatnik i O(n) na stos
rekurencji.

Dwie pułapki w Pythonie:
- **Limit głębokości rekurencji.** Domyślnie to 1000 ramek. `schody(5000)` z memoizacją skończy się
  wyjątkiem `RecursionError`, mimo że złożoność jest dobra.
- **Argumenty muszą być hashowalne.** `cache` trzyma je jako klucze słownika. Lista nie przejdzie, więc
  stanem niech będzie indeks albo krotka, a nie wycinek listy.

:::code_output{id=licznik-wywolan}
code: |
  from functools import cache
  licznik = 0

  @cache
  def schody(n):
      global licznik
      licznik += 1
      if n <= 1:
          return 1
      return schody(n - 1) + schody(n - 2)

  print(schody(30), licznik)
answer: "1346269 31"
distractors: ["1346269 59", "1346269 2692537", "832040 31"]
why: "Ciało funkcji wykonuje się raz dla każdego argumentu od 0 do 30, czyli 31 razy. Pozostałe wywołania kończą się na odczycie z pamięci podręcznej i nie zwiększają licznika. Bez `@cache` licznik pokazałby 2692537."
:::

:::quiz_single{id=pamiec-memo}
question: "Ile dodatkowej pamięci zużywa to wywołanie dla dużego n (zakładając, że limit rekurencji na to pozwala)?"
code: |
  from functools import cache

  @cache
  def schody(n):
      if n <= 1:
          return 1
      return schody(n - 1) + schody(n - 2)

  schody(n)
options:
  - {text: "O(n)", correct: true, why: "Pamięć podręczna trzyma n + 1 wyników, a stos rekurencji schodzi na głębokość n, zanim zacznie wracać. Obie rzeczy są liniowe."}
  - {text: "O(1)", correct: false, why: "Stałą pamięć ma dopiero wersja z pętlą i dwiema zmiennymi. Tu rośnie i słownik z wynikami, i stos wywołań."}
  - {text: "O(2ⁿ)", correct: false, why: "Tyle wywołań robi wersja bez zapamiętywania, ale nawet ona trzyma na stosie naraz tylko jedną ścieżkę długości n."}
  - {text: "O(log n)", correct: false, why: "Pierwsza gałąź rekurencji zmniejsza n o 1, więc głębokość to n, a nie log n."}
:::

## Tabulacja: od najmniejszych w górę

**Tabulacja (tabulation, podejście bottom-up)** odwraca kierunek. Zamiast pytać o duże `n` i schodzić w dół,
wypełniasz tabelę pętlą od najmniejszych podproblemów:

```python
def schody(n):
    dp = [1] * (n + 1)
    for i in range(2, n + 1):
        dp[i] = dp[i - 1] + dp[i - 2]
    return dp[n]
```

Wzór jest ten sam, zmienia się tylko sposób przechodzenia po stanach.

| | Memoizacja (top-down) | Tabulacja (bottom-up) |
|---|---|---|
| zapis | rekurencja i notatnik | pętle i tabela |
| które stany liczy | tylko te, o które ktoś zapyta | wszystkie po kolei |
| kolejność liczenia | ustala się sama | musisz ją ustalić |
| ryzyko | limit rekurencji, narzut wywołań | zła kolejność pętli |
| oszczędzanie pamięci | trudne | łatwe: widać, które wiersze są jeszcze potrzebne |

**Przepis na każde zadanie z DP.** Na rozmowie powiedz te pięć rzeczy na głos, zanim napiszesz kod:

1. **Stan:** co dokładnie znaczy `dp[i]` (albo `dp[i][j]`). Jedno pełne zdanie.
2. **Przejście:** wzór, który liczy stan z mniejszych stanów. Zwykle pytasz: „jaka była ostatnia decyzja?”.
3. **Przypadki bazowe:** stany, które znasz bez liczenia (`dp[0]`).
4. **Kolejność:** taka, żeby w chwili liczenia stanu wszystkie stany po prawej stronie wzoru były gotowe.
5. **Odpowiedź:** które pole tabeli jest wynikiem (często `dp[n]`, czasem maksimum z całej tabeli).

:::order{id=przepis-dp}
question: "Ułóż kroki rozwiązywania zadania z DP w kolejności, w jakiej warto je wykonać."
steps:
  - "Nazwij stan: co dokładnie znaczy dp[i]"
  - "Zapisz przejście: jak policzyć dp[i] z mniejszych stanów"
  - "Ustal przypadki bazowe, na przykład dp[0]"
  - "Ustal kolejność wypełniania tabeli"
  - "Wskaż pole tabeli, które jest odpowiedzią"
  - "Sprawdź, czy tabelę da się zwinąć do mniejszej pamięci"
explanation: "Bez jasnej definicji stanu nie da się zapisać przejścia, a bez przejścia nie wiadomo, od czego zależy kolejność. Oszczędzanie pamięci jest na końcu, bo najpierw rozwiązanie ma być poprawne."
:::

## DP w jednym wymiarze: schody, rabuś, monety

Trzy klasyczne zadania, w których stan to jedna liczba.

**Schody (zliczanie).** `dp[i]` to liczba sposobów dojścia na stopień `i`. Sposoby się sumują:
`dp[i] = dp[i - 1] + dp[i - 2]`.

**Rabuś (house robber, „weź albo pomiń”).** Masz rząd domów z łupem `v[i]` i nie wolno okraść dwóch sąsiednich.
`dp[i]` to największy łup z pierwszych `i` domów. Ostatni dom pomijasz albo bierzesz, a wtedy poprzedni odpada:
`dp[i] = max(dp[i - 1], dp[i - 2] + v[i - 1])`.

**Monety (coin change, minimalizacja).** Masz nominały i kwotę. `dp[x]` to najmniejsza liczba monet dająca
kwotę `x`. Ostatnia moneta ma któryś nominał `c`: `dp[x] = 1 + min(dp[x - c])`.

```python
def min_monet(nominaly, kwota):
    niesk = float("inf")
    dp = [0] + [niesk] * kwota
    for x in range(1, kwota + 1):
        for c in nominaly:
            if c <= x:
                dp[x] = min(dp[x], dp[x - c] + 1)
    return -1 if dp[kwota] == niesk else dp[kwota]
```

Dlaczego nie wystarczy brać zawsze największej monety? Dla nominałów `[1, 3, 4]` i kwoty 6 taki algorytm
zachłanny daje 4 + 1 + 1, czyli 3 monety, a najlepsza odpowiedź to 3 + 3. DP sprawdza każdą możliwą ostatnią
monetę, więc się nie myli. O algorytmach zachłannych i o tym, kiedy wolno im ufać, jest moduł a15.

Nieskończoność w tabeli oznacza „tej kwoty nie da się wydać”. Dzięki niej `min` sam odrzuca takie stany.

:::quiz_single{id=czas-monety}
question: "Jaka jest złożoność czasowa tej funkcji? k to liczba nominałów."
code: |
  def min_monet(nominaly, kwota):
      niesk = float("inf")
      dp = [0] + [niesk] * kwota
      for x in range(1, kwota + 1):
          for c in nominaly:
              if c <= x:
                  dp[x] = min(dp[x], dp[x - c] + 1)
      return -1 if dp[kwota] == niesk else dp[kwota]
options:
  - {text: "O(kwota · k)", correct: true, why: "Stanów jest kwota + 1, a dla każdego pętla przechodzi po k nominałach i robi stałą pracę. Liczba stanów razy praca na stan."}
  - {text: "O(kwota)", correct: false, why: "To liczba stanów i zarazem zużycie pamięci. W czasie trzeba jeszcze policzyć wewnętrzną pętlę po nominałach."}
  - {text: "O(kᵏʷᵒᵗᵃ)", correct: false, why: "Tyle kosztowałaby rekurencja bez zapamiętywania. Tabela sprawia, że każda kwota jest liczona raz."}
  - {text: "O(k log kwota)", correct: false, why: "Nic tu nie jest dzielone na pół. Pętla zewnętrzna odwiedza każdą kwotę od 1 do końca."}
:::

:::find_bug{id=monety-zera}
question: "Funkcja ma zwrócić najmniejszą liczbę monet albo -1. Dla `min_monet([1, 2, 5], 11)` zwraca 0 zamiast 3. W której linii jest błąd?"
code: |
  def min_monet(nominaly, kwota):
      niesk = float("inf")
      dp = [0] * (kwota + 1)
      for x in range(1, kwota + 1):
          for c in nominaly:
              if c <= x:
                  dp[x] = min(dp[x], dp[x - c] + 1)
      return -1 if dp[kwota] == niesk else dp[kwota]
bug_lines: [3]
fix: "dp = [0] + [niesk] * kwota"
why: "Zero jest poprawne tylko dla kwoty 0. Gdy cała tabela startuje od zer, `min(dp[x], ...)` zawsze wybiera to zero i funkcja twierdzi, że każdą kwotę da się wydać bez monet. Przy minimalizacji nieznane stany muszą startować od nieskończoności."
:::

:::code_output{id=rabus-dwie-zmienne}
code: |
  def rabus(v):
      dwa_wstecz, jeden_wstecz = 0, 0
      for x in v:
          nowy = max(jeden_wstecz, dwa_wstecz + x)
          dwa_wstecz, jeden_wstecz = jeden_wstecz, nowy
      return jeden_wstecz

  print(rabus([5, 1, 1, 5]), rabus([2, 7, 9, 3, 1]))
answer: "10 12"
distractors: ["6 12", "10 11", "12 22"]
why: "W pierwszej liście najlepsze są domy skrajne (5 + 5), a nie „co drugi” (5 + 1 = 6). W drugiej 2 + 9 + 1 = 12. Wzór sięga tylko dwa kroki wstecz, więc zamiast listy `dp` wystarczą dwie zmienne."
:::

## DP na dwóch napisach: LCS i odległość edycyjna

Gdy porównujesz dwa napisy, stanem jest para prefiksów: `dp[i][j]` to wynik dla `a[:i]` i `b[:j]`.
Tabela ma `(n + 1) × (m + 1)` pól, a wiersz i kolumna zerowa odpowiadają pustemu prefiksowi.

**Najdłuższy wspólny podciąg (longest common subsequence, LCS).** Podciąg powstaje przez wykreślenie części
znaków bez zmiany kolejności pozostałych. Patrzysz na ostatnie znaki obu prefiksów:
- są równe: bierzesz ten znak do wyniku, `dp[i][j] = dp[i-1][j-1] + 1`,
- są różne: jeden z nich nie należy do wyniku, `dp[i][j] = max(dp[i-1][j], dp[i][j-1])`.

```python
def lcs(a, b):
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[n][m]
```

Tak w uproszczeniu działa `diff`: linie należące do wspólnego podciągu zostają, a reszta to linie dodane
i usunięte.

**Odległość edycyjna (edit distance, odległość Levenshteina).** Najmniejsza liczba wstawień, usunięć i zamian
pojedynczych znaków, która zmienia `a` w `b`. Znowu patrzysz na ostatnie znaki:
- są równe: nic nie płacisz, `dp[i][j] = dp[i-1][j-1]`,
- są różne: płacisz 1 i wybierasz najtańszą z trzech operacji:
  usunięcie (`dp[i-1][j]`), wstawienie (`dp[i][j-1]`) albo zamianę (`dp[i-1][j-1]`).

Przypadki bazowe: `dp[i][0] = i` (usuwasz `i` znaków) i `dp[0][j] = j` (wstawiasz `j` znaków). Taka miara
podobieństwa napisów przydaje się na przykład w podpowiedziach „czy chodziło Ci o…” przy literówkach.

Uwaga na przesunięcie indeksów: `dp[i][j]` dotyczy prefiksów długości `i` oraz `j`, więc ich ostatnie znaki
to `a[i - 1]` i `b[j - 1]`.

:::quiz_single{id=zlozonosc-lcs}
question: "Jaka jest złożoność czasowa i pamięciowa tej funkcji? n i m to długości napisów."
code: |
  def lcs(a, b):
      n, m = len(a), len(b)
      dp = [[0] * (m + 1) for _ in range(n + 1)]
      for i in range(1, n + 1):
          for j in range(1, m + 1):
              if a[i - 1] == b[j - 1]:
                  dp[i][j] = dp[i - 1][j - 1] + 1
              else:
                  dp[i][j] = max(dp[i - 1][j],
                                 dp[i][j - 1])
      return dp[n][m]
options:
  - {text: "Czas O(n · m), pamięć O(n · m)", correct: true, why: "Tabela ma (n + 1) · (m + 1) pól i każde jest liczone raz w stałym czasie. Cała tabela zostaje w pamięci."}
  - {text: "Czas O(n · m), pamięć O(m)", correct: false, why: "Taką pamięć miałaby wersja z dwoma wierszami. Ten kod tworzy i trzyma wszystkie n + 1 wierszy."}
  - {text: "Czas O(n + m), pamięć O(n + m)", correct: false, why: "Tyle wystarcza, żeby porównać napisy znak po znaku, ale podciąg może omijać znaki, więc trzeba rozważyć każdą parę prefiksów."}
  - {text: "Czas O(2ⁿ), pamięć O(n)", correct: false, why: "To złożoność rekurencji bez zapamiętywania. Tabela usuwa powtórzone obliczenia."}
:::

:::cloze{id=lcs-edycyjna-liczby}
text: "Najdłuższy wspólny podciąg napisów „abc” i „cba” ma długość {{c1::1}}. Odległość edycyjna między pustym napisem a napisem „status” wynosi {{c2::6}}."
accept: {c1: ["jeden"], c2: ["sześć", "szesc"]}
explanation: "W „abc” i „cba” litery idą w przeciwnej kolejności, więc wspólny podciąg może mieć tylko jedną literę. Z pustego napisu do „status” prowadzi sześć wstawień i to jest przypadek bazowy dp[0][j] = j."
:::

## Plecak 0-1 i oszczędzanie pamięci

**Plecak 0-1 (0-1 knapsack).** Masz przedmioty o wagach `w[i]` i wartościach `v[i]` oraz plecak o pojemności
`W`. Każdy przedmiot bierzesz w całości albo wcale. Jaka jest największa wartość, która się zmieści?

Stan: `dp[i][c]` to najlepsza wartość z pierwszych `i` przedmiotów przy pojemności `c`. Przejście to znowu
„weź albo pomiń”: `dp[i][c] = max(dp[i-1][c], dp[i-1][c - w] + v)`.

Czas to O(n · W). To złożoność **pseudowielomianowa**: zależy od wartości liczby `W`, a nie od długości wejścia.
Dla `W = 10¹²` tabela się nie zmieści, choć samo `W` zapisujesz kilkunastoma cyframi.

**Zwijanie tabeli.** Wiersz `i` zależy tylko od wiersza `i - 1`, więc wystarczy jedna lista:

```python
def plecak(wagi, wartosci, pojemnosc):
    dp = [0] * (pojemnosc + 1)
    for w, v in zip(wagi, wartosci):
        for c in range(pojemnosc, w - 1, -1):
            dp[c] = max(dp[c], dp[c - w] + v)
    return dp[pojemnosc]
```

Pętla po `c` idzie **od końca**. Wtedy `dp[c - w]` to jeszcze wartość sprzed bieżącego przedmiotu, czyli
dokładnie `dp[i-1][c - w]`. Gdyby pętla szła w górę, `dp[c - w]` mogłoby już zawierać bieżący przedmiot
i wziąłbyś go drugi raz. Taka pętla w górę rozwiązuje inne zadanie: plecak bez limitu sztuk, czyli to,
co robią monety.

Ta sama sztuczka w innych zadaniach:

| Zadanie | Od czego zależy stan | Wystarczy |
|---|---|---|
| schody, rabuś | dwa poprzednie stany | dwie zmienne, O(1) |
| LCS, odległość edycyjna | wiersz wyżej i pole po lewej | dwa wiersze, O(min(n, m)) |
| plecak 0-1 | wiersz wyżej | jeden wiersz, O(W) |

Cena: po zwinięciu tabeli znasz tylko wartość wyniku. Żeby odtworzyć, które przedmioty wybrano albo jak
wygląda wspólny podciąg, potrzebujesz pełnej tabeli i przejścia po niej wstecz.

:::find_bug{id=plecak-w-gore}
question: "Każdy przedmiot wolno wziąć najwyżej raz. Dla `plecak([2], [10], 9)` funkcja zwraca 40 zamiast 10. W której linii jest błąd?"
code: |
  def plecak(wagi, wartosci, pojemnosc):
      dp = [0] * (pojemnosc + 1)
      for w, v in zip(wagi, wartosci):
          for c in range(w, pojemnosc + 1):
              dp[c] = max(dp[c], dp[c - w] + v)
      return dp[pojemnosc]
bug_lines: [4]
fix: "for c in range(pojemnosc, w - 1, -1):"
why: "Przy pętli w górę `dp[c - w]` jest już zaktualizowane dla bieżącego przedmiotu. `dp[2]` dostaje 10, potem `dp[4]` bierze `dp[2] + 10 = 20` i tak dalej aż do 40, jakby ten sam przedmiot był w plecaku cztery razy. Pętla od końca czyta wartości sprzed bieżącego przedmiotu."
:::

:::quiz_single{id=pamiec-plecak}
question: "Ile dodatkowej pamięci zużywa ta funkcja dla n przedmiotów i pojemności W?"
code: |
  def plecak(wagi, wartosci, pojemnosc):
      dp = [0] * (pojemnosc + 1)
      for w, v in zip(wagi, wartosci):
          for c in range(pojemnosc, w - 1, -1):
              dp[c] = max(dp[c], dp[c - w] + v)
      return dp[pojemnosc]
options:
  - {text: "O(W)", correct: true, why: "Jedyna struktura to lista `dp` o W + 1 polach, używana ponownie dla każdego przedmiotu. Liczba przedmiotów nie wpływa na pamięć."}
  - {text: "O(n · W)", correct: false, why: "To czas tej funkcji i pamięć wersji z pełną tabelą dp[i][c]. Tutaj wszystkie wiersze dzielą jedną listę."}
  - {text: "O(n)", correct: false, why: "Funkcja nie tworzy niczego o rozmiarze n. `zip` podaje pary po jednej."}
  - {text: "O(1)", correct: false, why: "Lista `dp` rośnie razem z pojemnością, więc pamięć nie jest stała."}
:::

:::true_false{id=pseudowielomianowa}
statement: "Algorytm plecaka o czasie O(n · W) jest szybki dla każdych danych, bo jego złożoność jest wielomianem od n i W."
answer: false
why: "To złożoność pseudowielomianowa: W jest wartością liczby, a nie rozmiarem wejścia. Dla 100 przedmiotów i W = 10¹² tabela miałaby 10¹⁴ pól. Algorytmu wielomianowego względem długości wejścia dla plecaka nie znamy (problem jest NP-trudny)."
:::

## Sprawdź się

:::match{id=zadanie-przejscie}
question: "Dopasuj zadanie do przejścia między stanami."
pairs:
  - {left: "Liczba sposobów wejścia po schodach", right: "dp[i] = dp[i-1] + dp[i-2]"}
  - {left: "Największy łup bez dwóch sąsiednich domów", right: "dp[i] = max(dp[i-1], dp[i-2] + v)"}
  - {left: "Najmniej monet na kwotę x", right: "dp[x] = 1 + min(dp[x-c])"}
  - {left: "Najdłuższy wspólny podciąg, różne ostatnie znaki", right: "dp[i][j] = max(dp[i-1][j], dp[i][j-1])"}
  - {left: "Odległość edycyjna, różne ostatnie znaki", right: "dp[i][j] = 1 + min z trzech sąsiadów"}
explanation: "Zliczanie sumuje, optymalizacja bierze min albo max. W zadaniach na dwóch napisach stan to para prefiksów, a przejście patrzy na pola: wyżej, po lewej i po skosie."
:::

:::quiz_multi{id=memo-czy-tabela}
question: "Które zdania o memoizacji i tabulacji są prawdziwe?"
options:
  - {text: "Obie metody liczą każdy stan najwyżej raz, więc mają tę samą klasę złożoności czasowej", correct: true, why: "Różnią się kolejnością odwiedzania stanów i stałymi, ale czas to w obu przypadkach liczba stanów razy praca na stan."}
  - {text: "Memoizacja liczy tylko te stany, do których rekurencja faktycznie dojdzie", correct: true, why: "To jej zaleta, gdy większość tabeli nie jest potrzebna."}
  - {text: "Głęboka memoizacja w Pythonie może skończyć się wyjątkiem RecursionError", correct: true, why: "Domyślny limit to 1000 ramek, a DP po tablicy o 100 000 elementach schodzi dużo głębiej."}
  - {text: "Tabulacja zawsze zużywa mniej pamięci niż memoizacja", correct: false, why: "Pełna tabela ma tyle samo pól co notatnik. Tabulacja tylko ułatwia zwinięcie tabeli, bo widać, które wiersze są jeszcze potrzebne."}
  - {text: "Memoizacja działa tylko dla funkcji jednego argumentu", correct: false, why: "Kluczem notatnika może być krotka argumentów, na przykład para indeksów (i, j)."}
:::

## Praktyka

Zadania robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.
Limit: 30 min na zadanie. Najpierw zapisz na kartce stan, przejście i przypadki bazowe, potem pisz kod.

:::task{ref=tasks/t1-sposoby-wejscia}
:::

:::task{ref=tasks/t2-sloty-reklamowe}
:::

:::task{ref=tasks/t3-najmniej-monet}
:::

:::task{ref=tasks/t4-wspolny-podciag}
:::

:::task{ref=tasks/t5-odleglosc-edycyjna}
:::

:::task{ref=tasks/t6-plecak-wdrozen}
:::

## Do zeszytu i po angielsku

- Jakie dwa warunki musi spełniać zadanie, żeby DP pomogło?
- Czym różni się memoizacja od tabulacji? Podaj po jednej zalecie każdej z nich.
- Jakie pięć rzeczy ustalasz w każdym zadaniu z DP?
- Dlaczego w plecaku 0-1 z jednym wierszem pętla po pojemności idzie od końca?
- Co znaczy, że złożoność O(n · W) jest pseudowielomianowa?

### Po rozwiązaniu zadań
- Zadanie 3: dlaczego branie zawsze największej monety nie daje najlepszego wyniku?
- Zadanie 5: którą wartość trzeba zapamiętać w osobnej zmiennej, gdy tabela ma tylko jeden wiersz?

### Po angielsku (2 min, na głos)

Wyjaśnij rozwiązanie zadania 3. Zwroty: *"Let dp of x be the minimum number of coins needed to make
amount x"*, *"The recurrence is: dp of x equals one plus the minimum of dp of x minus c over all coins c"*,
*"There are amount plus one states and each takes O of k work, so the time complexity is O of amount times k"*,
*"I only need the previous row, so I can reduce the space to O of m"*.
