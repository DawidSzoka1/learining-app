---
id: a06-binary-search.l01
title: "Wyszukiwanie binarne"
estimated_minutes: 75
objectives:
  - "Piszę binary search na przedziale półotwartym i domkniętym bez błędu o jeden i bez pętli nieskończonej"
  - "Rozpoznaję warunek monotoniczny i szukam binarnie po odpowiedzi, a nie tylko po indeksach listy"
  - "Liczę koszt czasu i pamięci binary search, także ukryty koszt wycinków i rekurencji"
---

**Cel lekcji:** umieć napisać binary search bez błędu o jeden i rozpoznać, że da się go użyć także wtedy, gdy
nikt nie podał posortowanej listy.

## Teoria

**Binary search** szuka w danych, które są uporządkowane. W każdym kroku patrzysz na środek przedziału
i odrzucasz połowę, w której odpowiedzi na pewno nie ma. Po k krokach zostaje n / 2^k kandydatów, więc
wystarczy ok. log₂ n kroków. Dla miliona elementów to ok. 20 porównań zamiast miliona.

Gdzie to spotkasz: indeksy w bazach danych, `git bisect` (szukanie commita, który coś zepsuł), szukanie
w posortowanych logach po czasie, dobieranie parametru (limitu, rozmiaru paczki), który „jeszcze działa”.

Najważniejszy pomysł: binary search działa wszędzie, gdzie jest **warunek monotoniczny**. To znaczy, że dla
kolejnych kandydatów odpowiedzi na pytanie „czy warunek jest spełniony?” wyglądają tak:
`False, False, ..., False, True, True, ..., True`. Szukasz pierwszego `True`. Kandydatami mogą być indeksy
listy, ale też liczby z jakiegoś zakresu (np. możliwe wartości wyniku).

Ogólny szablon: pierwszy indeks w przedziale `[lewo, prawo)`, dla którego warunek jest prawdziwy.

```python
def pierwszy_prawdziwy(lewo, prawo, warunek):
    # zakłada: warunek(i) jest False, ..., False, True, ..., True
    # zwraca prawo, jeśli nigdzie nie ma True
    while lewo < prawo:
        srodek = (lewo + prawo) // 2
        if warunek(srodek):
            prawo = srodek          # srodek może być odpowiedzią, zostaje w przedziale
        else:
            lewo = srodek + 1       # srodek na pewno nie jest odpowiedzią
    return lewo
```

| Operacja | Czas | Uwaga |
|---|---|---|
| binary search po liście | O(log n) | lista musi być posortowana |
| szukanie liniowe | O(n) | działa zawsze |
| sortowanie przed szukaniem | O(n log n) | opłaca się, gdy szukasz wiele razy |
| binary search po zakresie odpowiedzi | O(log zakres · koszt sprawdzenia) | |
| `bisect.bisect_left(lista, x)` | O(log n) | gotowa funkcja w Pythonie |

Rzeczy do zapamiętania:
- Ustal na początku, czy przedział jest domknięty `[lewo, prawo]` czy półotwarty `[lewo, prawo)`, i trzymaj
  się tego. Od tego zależy warunek pętli (`<=` albo `<`) i to, czy piszesz `prawo = srodek` czy
  `prawo = srodek - 1`.
- Sprawdź ręcznie przypadki: pusta lista, jeden element, szukana wartość mniejsza od wszystkich i większa od
  wszystkich. Błędy o jeden wychodzą właśnie tam.
- Pętla musi zawsze zmniejszać przedział. Jeśli `lewo = srodek` bez `+ 1`, łatwo o pętlę nieskończoną.
- W Pythonie `(lewo + prawo) // 2` jest bezpieczne. W Javie i C++ pisze się `lewo + (prawo - lewo) / 2`,
  żeby nie przepełnić liczby. Warto to powiedzieć na rozmowie.
- Na rozmowie zwykle chcą, żebyś napisał to sam, ale moduł `bisect` warto znać do prawdziwego kodu.

## Sprawdź się

:::quiz_single{id=ile-krokow}
question: "Posortowana lista ma miliard elementów. Ile mniej więcej porównań wykona binary search w najgorszym przypadku?"
options:
  - {text: "ok. 30", correct: true, why: "2^30 to ok. 1,07 mld. Każdy krok dzieli przedział na pół, więc wystarczy ok. log₂(10^9) ≈ 30 kroków."}
  - {text: "ok. 1000", correct: false, why: "To byłby pierwiastek z miliona, nie logarytm z miliarda."}
  - {text: "ok. 500 mln", correct: false, why: "Tyle średnio wymaga przeszukanie liniowe, które idzie element po elemencie."}
  - {text: "ok. 9", correct: false, why: "9 to liczba cyfr dziesiętnych po jedynce. Binary search dzieli na pół, nie na dziesięć."}
:::

:::true_false{id=tylko-posortowane}
statement: "Binary search da się użyć tylko na posortowanej liście."
answer: false
why: "Wystarczy warunek monotoniczny: False, ..., False, True, ..., True. Tak szuka się pierwszego zepsutego wydania, najmniejszego limitu (szukanie po wartości odpowiedzi) albo lokalnego szczytu w nieposortowanej liście."
:::

:::code_output{id=bisect-lewy-prawy}
code: |
  import bisect
  a = [10, 20, 20, 30]
  print(bisect.bisect_left(a, 20), bisect.bisect_right(a, 20))
answer: "1 3"
distractors: ["1 2", "2 3", "0 3"]
why: "`bisect_left` zwraca pierwszą pozycję z wartością >= 20 (indeks 1). `bisect_right` zwraca pierwszą pozycję z wartością > 20 (indeks 3). Różnica 3 - 1 to liczba wystąpień 20."
:::

:::code_output{id=szablon-kroki}
code: |
  lewo, prawo, kroki = 0, 1000, 0
  while lewo < prawo:
      srodek = (lewo + prawo) // 2
      if srodek >= 700:
          prawo = srodek
      else:
          lewo = srodek + 1
      kroki += 1
  print(lewo, kroki)
answer: "700 10"
distractors: ["699 10", "700 1000", "700 700"]
why: "Szablon zwraca pierwszą liczbę, dla której warunek jest prawdziwy, czyli 700. Przedział 1000 kandydatów maleje o połowę w każdym kroku, a 2^10 = 1024, więc kroków jest 10."
:::

:::find_bug{id=petla-nieskonczona}
question: "Szukanie pierwszego indeksu z wartością >= t. Dla `[1, 2]` i `t = 1` funkcja zwraca 0, ale dla `t = 2` (a także dla `[5]` i `t = 6`) nigdy się nie kończy. Gdzie jest błąd?"
code: |
  def pierwszy_od(a, t):
      lewo, prawo = 0, len(a)
      while lewo < prawo:
          srodek = (lewo + prawo) // 2
          if a[srodek] >= t:
              prawo = srodek
          else:
              lewo = srodek
      return lewo
bug_lines: [8]
fix: "lewo = srodek + 1"
why: "Gdy w przedziale zostają dwa elementy, `srodek == lewo`. Jeśli warunek jest fałszywy, `lewo = srodek` niczego nie zmienia i przedział przestaje się zmniejszać. Środek, dla którego warunek jest fałszywy, na pewno nie jest odpowiedzią, więc można go pominąć."
:::

:::find_bug{id=domkniety-warunek}
question: "Szukanie wartości w posortowanej liście bez powtórzeń. Dla `[1, 3, 5]` funkcja znajduje 3, ale dla 1 i 5 zwraca -1. Dla `[7]` i 7 też zwraca -1. Gdzie jest błąd?"
code: |
  def znajdz(a, x):
      lewo, prawo = 0, len(a) - 1
      while lewo < prawo:
          srodek = (lewo + prawo) // 2
          if a[srodek] == x:
              return srodek
          if a[srodek] < x:
              lewo = srodek + 1
          else:
              prawo = srodek - 1
      return -1
bug_lines: [3]
fix: "while lewo <= prawo:"
why: "Przedział jest domknięty: `prawo = len(a) - 1` i `prawo = srodek - 1`. Gdy `lewo == prawo`, w przedziale jest jeszcze jeden kandydat, ale warunek `<` kończy pętlę bez sprawdzenia go."
:::

:::quiz_single{id=czas-wiele-zapytan}
question: "Lista `posortowana` ma n elementów, a `zapytania` ma q elementów. Jaka jest złożoność czasowa?"
code: |
  import bisect

  def pozycje(posortowana, zapytania):
      return [bisect.bisect_left(posortowana, z)
              for z in zapytania]
language: python
options:
  - {text: "O(q · log n)", correct: true, why: "Każde z q zapytań to jeden binary search po n elementach."}
  - {text: "O(q · n)", correct: false, why: "Tyle kosztowałoby przeszukanie liniowe dla każdego zapytania. `bisect` dzieli przedział na pół."}
  - {text: "O(n log n + q)", correct: false, why: "Lista jest już posortowana, nikt jej tu nie sortuje. Koszt zależy od liczby zapytań razy log n."}
:::

:::quiz_single{id=czas-wycinki}
question: "Jaka jest złożoność czasowa tej wersji binary search dla listy o n elementach?"
code: |
  def jest(a, x):
      if not a:
          return False
      s = len(a) // 2
      if a[s] == x:
          return True
      if a[s] < x:
          return jest(a[s + 1:], x)
      return jest(a[:s], x)
language: python
options:
  - {text: "O(n)", correct: true, why: "Wycinek kopiuje elementy. Kopie mają ok. n/2, n/4, n/8, ... elementów, razem ok. n. Porównań jest tylko O(log n), ale kopiowanie dominuje."}
  - {text: "O(log n)", correct: false, why: "Porównań jest O(log n), ale każdy wycinek `a[s + 1:]` tworzy nową listę i kopiuje połowę danych."}
  - {text: "O(n log n)", correct: false, why: "Kopie nie mają po n elementów: maleją o połowę, więc ich suma to O(n), a nie log n razy n."}
explanation: "Na rozmowie przekazuj indeksy `lewo` i `prawo` zamiast wycinków. Wtedy czas to O(log n)."
:::

:::quiz_single{id=pamiec-wycinki}
question: "Ta sama funkcja z wycinkami. Ile dodatkowej pamięci zajmuje w najgorszym przypadku?"
code: |
  def jest(a, x):
      if not a:
          return False
      s = len(a) // 2
      if a[s] == x:
          return True
      if a[s] < x:
          return jest(a[s + 1:], x)
      return jest(a[:s], x)
language: python
options:
  - {text: "O(n)", correct: true, why: "Każde wywołanie trzyma swój wycinek, dopóki głębsze wywołania się nie skończą. Naraz żyją kopie o rozmiarach ok. n/2 + n/4 + ..., czyli O(n)."}
  - {text: "O(log n)", correct: false, why: "Tyle zajmowałyby same ramki rekurencji. Do tego dochodzą kopie list z wycinków."}
  - {text: "O(1)", correct: false, why: "Zarówno rekurencja, jak i wycinki zajmują pamięć."}
:::

:::quiz_single{id=pamiec-rekurencja-indeksy}
question: "Wersja rekurencyjna z indeksami zamiast wycinków. Ile zajmuje dodatkowej pamięci?"
code: |
  def szukaj(a, x, lewo, prawo):
      if lewo > prawo:
          return -1
      s = (lewo + prawo) // 2
      if a[s] == x:
          return s
      if a[s] < x:
          return szukaj(a, x, s + 1, prawo)
      return szukaj(a, x, lewo, s - 1)
language: python
options:
  - {text: "O(log n)", correct: true, why: "Nie ma kopii, ale na stosie wywołań jest naraz tyle ramek, ile kroków, czyli O(log n). Wersja z pętlą `while` zajmuje O(1)."}
  - {text: "O(1)", correct: false, why: "Python nie usuwa ramek przy wywołaniu na końcu funkcji (nie ma optymalizacji tail call), więc każde wywołanie zajmuje pamięć do końca."}
  - {text: "O(n)", correct: false, why: "Głębokość rekurencji to liczba kroków binary search, czyli ok. log₂ n, a nie n."}
:::

:::match{id=przedzialy}
question: "Dopasuj wybór w kodzie do tego, co z niego wynika."
pairs:
  - {left: "przedział domknięty `[lewo, prawo]`", right: "`while lewo <= prawo` i `prawo = srodek - 1`"}
  - {left: "przedział półotwarty `[lewo, prawo)`", right: "`while lewo < prawo` i `prawo = srodek`"}
  - {left: "`lewo = srodek` bez `+ 1`", right: "ryzyko pętli nieskończonej"}
explanation: "Wybierz jeden rodzaj przedziału na początku i trzymaj się go w całej funkcji."
:::

:::flashcard{id=przepelnienie-srodka}
front: "Dlaczego w Javie albo C++ pisze się `lewo + (prawo - lewo) / 2`, a nie `(lewo + prawo) / 2`?"
back: "Bo `lewo + prawo` może przekroczyć zakres typu `int` (przepełnienie) i dać ujemny środek. W Pythonie liczby całkowite nie mają limitu, więc `(lewo + prawo) // 2` jest bezpieczne, ale warto to powiedzieć na rozmowie."
:::


## Praktyka

Zadania robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.
Limit: 25 min na zadanie. Najpierw rozpisz przykład na kartce, potem pisz kod.

:::task{ref=tasks/t1-znajdz}
:::

:::task{ref=tasks/t2-pierwszy-od}
:::

:::task{ref=tasks/t3-pierwszy-zepsuty}
:::

:::task{ref=tasks/t4-indeks-najmniejszego}
:::

:::task{ref=tasks/t5-najmniejszy-limit}
:::

:::task{ref=tasks/t6-lokalny-szczyt}
:::

## Do zeszytu

- Dlaczego binary search potrzebuje O(log n) kroków? Ile mniej więcej kroków dla miliarda elementów?
- Co to znaczy, że warunek jest monotoniczny, i dlaczego to wystarcza, żeby użyć binary search?
- Czym różni się przedział `[lewo, prawo]` od `[lewo, prawo)` i jak to zmienia pętlę?
- Jakie trzy przypadki brzegowe sprawdzasz zawsze w binary search?

### Po rozwiązaniu zadań
- Zadanie 5: po czym szukasz binarnie, skoro lista tokenów nie jest posortowana? Jaki jest najmniejszy
  i największy sensowny kandydat?
- Zadanie 6: dlaczego wystarczy porównać środek z jednym sąsiadem, żeby wiedzieć, w której połowie na pewno
  jest szczyt?

## Po angielsku (2 min, na głos)

Wyjaśnij rozwiązanie zadania 2. Zwroty: *"The input is sorted, so I can use binary search"*, *"I keep
a half-open interval and shrink it until it is empty"*, *"Each step halves the search space, so it runs in
O(log n)"*.
