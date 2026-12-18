---
id: a15-zachlanne-przedzialy.l01
title: "Algorytmy zachłanne i przedziały"
estimated_minutes: 75
objectives:
  - "Odróżniam zadanie, w którym wybór „najlepsze teraz” jest poprawny, od zadania, które wymaga DP, i szukam kontrprzykładu, zanim zaufam regule"
  - "Uzasadniam regułę zachłanną dowodem przez zamianę (exchange argument)"
  - "Rozwiązuję zadania na przedziałach: scalanie, wybór aktywności, liczba sal (kopiec albo zamiatanie)"
  - "Rozwiązuję jump game i trasę ze stacjami w O(n) czasu i O(1) pamięci"
sources:
  - title: "Jeff Erickson, Algorithms, rozdz. 4 „Greedy Algorithms”"
    url: "https://jeffe.cs.illinois.edu/teaching/algorithms/"
    kind: book
  - title: "Dokumentacja Pythona: heapq"
    url: "https://docs.python.org/3/library/heapq.html"
    kind: docs
---

**Cel lekcji:** umieć napisać szybkie rozwiązanie zachłanne, uzasadnić, dlaczego jest poprawne, i rozpoznać
sytuację, w której zachłanność zawodzi.

## Algorytm zachłanny i jego pułapka

**Algorytm zachłanny (greedy algorithm)** buduje rozwiązanie krok po kroku i w każdym kroku bierze to, co
wygląda najlepiej teraz. Nie wraca do decyzji i nie sprawdza alternatyw. Dlatego jest szybki: zwykle to
sortowanie i jedno przejście, czyli O(n log n), a często samo O(n).

Programowanie dynamiczne (moduł a13) sprawdza każdą możliwą ostatnią decyzję. Algorytm zachłanny ufa jednej.
To działa tylko wtedy, gdy zadanie ma **własność wyboru zachłannego (greedy choice property)**: istnieje
optymalne rozwiązanie, które zaczyna się od wyboru zachłannego.

Klasyczna pułapka to wydawanie reszty „największą monetą”:

```python
def zachlanne_monety(nominaly, kwota):
    wziete = []
    for c in sorted(nominaly, reverse=True):
        while kwota >= c:
            kwota -= c
            wziete.append(c)
    return wziete
```

Dla monet 1, 2, 5 działa. Dla innych nominałów potrafi dać zły wynik albo nie wydać reszty, choć się da.

Praktyczna zasada na rozmowie: zanim napiszesz algorytm zachłanny, spróbuj przez minutę znaleźć
kontrprzykład na małych danych. Jeśli go nie ma, powiedz, dlaczego reguła jest poprawna (o tym następny krok).

:::code_output{id=monety-zachlannie}
code: |
  def zachlanne_monety(nominaly, kwota):
      wziete = []
      for c in sorted(nominaly, reverse=True):
          while kwota >= c:
              kwota -= c
              wziete.append(c)
      return wziete

  print(len(zachlanne_monety([1, 3, 4], 6)), zachlanne_monety([1, 3, 4], 6))
answer: "3 [4, 1, 1]"
distractors: ["2 [3, 3]", "2 [4, 2]", "3 [3, 3]"]
why: "Reguła bierze 4, bo to największa moneta, a potem musi dopłacić dwiema jedynkami. Najlepszy wynik to 3 + 3, czyli 2 monety, ale żeby go znaleźć, trzeba sprawdzić inne pierwsze monety. To robi DP z modułu a13."
:::

:::true_false{id=testy-to-nie-dowod}
statement: "Jeśli reguła zachłanna daje dobry wynik na wszystkich przykładach z treści zadania, to jest poprawna."
answer: false
why: "Przykłady w treści są często dobrane tak, że zachłanność przypadkiem działa. Dla monet 1, 3, 4 reguła „największa moneta” jest poprawna dla kwot 1, 2, 3, 4, 5, 7 i myli się dopiero przy 6. Potrzebny jest dowód albo przynajmniej uczciwe szukanie kontrprzykładu."
:::

## Dowód przez zamianę

Najczęstszy sposób uzasadnienia algorytmu zachłannego to **dowód przez zamianę (exchange argument)**:

1. Weź dowolne rozwiązanie optymalne O.
2. Jeśli O nie zaczyna się od wyboru zachłannego g, zamień w O pierwszy element na g.
3. Pokaż, że po zamianie rozwiązanie dalej jest poprawne i nie jest gorsze.
4. Wniosek: istnieje rozwiązanie optymalne zaczynające się od g. Powtórz rozumowanie dla reszty zadania.

Przykład: **wybór aktywności (activity selection)**. Masz spotkania `[początek, koniec)` i jedną salę.
Chcesz zmieścić ich jak najwięcej. Reguła: **bierz spotkanie, które kończy się najwcześniej**, potem
następne, które kończy się najwcześniej spośród niekolidujących, i tak dalej.

Zamiana: niech g kończy się najwcześniej ze wszystkich, a pierwsze spotkanie w O to x. Ponieważ g kończy
się nie później niż x, każde kolejne spotkanie z O, które zaczynało się po końcu x, zaczyna się też po końcu g.
Zamiana x na g nie tworzy kolizji, a liczba spotkań się nie zmienia.

Inne reguły, które brzmią rozsądnie, mają kontrprzykłady:
- **najwcześniejszy początek:** `(0, 10), (1, 3), (4, 6), (7, 9)`: długie spotkanie blokuje trzy krótkie,
- **najkrótsze spotkanie:** `(0, 5), (4, 7), (6, 11)`: krótkie `(4, 7)` koliduje z oboma pozostałymi.

:::quiz_single{id=ktory-klucz}
question: "Spotkania `(0, 10), (1, 3), (4, 6), (7, 9)` i jedna sala. Reguła „bierz spotkania według najwcześniejszego początku, jeśli nie kolidują” wybierze 1 spotkanie. Którą regułę trzeba zastosować, żeby wybrać 3?"
options:
  - {text: "Według najwcześniejszego końca", correct: true, why: "Najpierw (1, 3), potem (4, 6) i (7, 9). Spotkanie, które kończy się najwcześniej, zostawia najwięcej czasu na pozostałe, co pokazuje dowód przez zamianę."}
  - {text: "Według najkrótszego czasu trwania", correct: false, why: "Tu akurat zadziała, ale ogólnie nie. Dla (0, 5), (4, 7), (6, 11) wybierze tylko (4, 7), a da się wziąć dwa spotkania."}
  - {text: "Według najpóźniejszego końca", correct: false, why: "Najpierw weźmie (0, 10), które kończy się najpóźniej i koliduje ze wszystkimi pozostałymi. Wynik to znowu 1."}
  - {text: "Według najwcześniejszego początku, ale z dłuższymi spotkaniami na końcu przy remisie", correct: false, why: "Zmiana rozstrzygania remisów nie pomaga: (0, 10) i tak zaczyna się najwcześniej i blokuje resztę."}
:::

:::order{id=kroki-zamiany}
question: "Ułóż kroki dowodu przez zamianę w kolejności."
steps:
  - "Weź dowolne optymalne rozwiązanie O"
  - "Znajdź w O element, który różni się od wyboru zachłannego g"
  - "Zamień ten element na g"
  - "Pokaż, że nowe rozwiązanie jest poprawne i nie gorsze od O"
  - "Wywnioskuj, że istnieje optimum zaczynające się od g, i powtórz dla reszty"
explanation: "Nie dowodzisz, że zachłanny wybór jest jedyny dobry, tylko że nie przeszkadza w osiągnięciu optimum. Powtórzenie dla reszty zadania daje poprawność całego algorytmu."
:::

## Wybór aktywności w kodzie

```python
def najwiecej_spotkan(spotkania):
    ile = 0
    koniec_ostatniego = float("-inf")
    for p, k in sorted(spotkania, key=lambda s: s[1]):
        if p >= koniec_ostatniego:      # przedziały półotwarte: styk nie koliduje
            ile += 1
            koniec_ostatniego = k
    return ile
```

Warto pamiętać o wariantach tego samego zadania:
- „ile spotkań trzeba **usunąć**, żeby reszta nie kolidowała” to `n − najwiecej_spotkan`,
- „ile najmniej strzał przebije wszystkie balony (przedziały)” to też sortowanie po końcu: strzelasz
  w koniec pierwszego nieprzebitego przedziału.

Zwróć uwagę na **granice przedziałów**. Przy przedziałach półotwartych `[p, k)` spotkanie do 10 i spotkanie
od 10 nie kolidują, więc warunek to `p >= koniec`. Przy domkniętych `[p, k]` dzielą chwilę 10 i warunek
to `p > koniec`. Na rozmowie zapytaj o to wprost.

:::quiz_single{id=czas-aktywnosci}
question: "Jaka jest złożoność czasowa i pamięciowa tej funkcji dla n spotkań?"
code: |
  def najwiecej_spotkan(spotkania):
      ile = 0
      koniec_ostatniego = float("-inf")
      for p, k in sorted(spotkania,
                         key=lambda s: s[1]):
          if p >= koniec_ostatniego:
              ile += 1
              koniec_ostatniego = k
      return ile
options:
  - {text: "Czas O(n log n), pamięć O(n)", correct: true, why: "`sorted` kosztuje O(n log n) i tworzy nową listę n elementów. Pętla po posortowanych spotkaniach to tylko O(n)."}
  - {text: "Czas O(n), pamięć O(1)", correct: false, why: "Pętla jest liniowa, ale przed nią jest sortowanie, a `sorted` zwraca kopię listy."}
  - {text: "Czas O(n²), pamięć O(n)", correct: false, why: "Żadne spotkanie nie jest porównywane z każdym innym. Po sortowaniu każde jest sprawdzane raz, względem jednej liczby."}
  - {text: "Czas O(n log n), pamięć O(1)", correct: false, why: "Czas się zgadza, ale `sorted` buduje nową listę. O(1) dodatkowej pamięci miałoby `spotkania.sort(...)`, które jednak zmienia dane wejściowe."}
:::

## Scalanie przedziałów

**Scalanie przedziałów (merge intervals)**: z listy przedziałów zrób listę rozłącznych, scalając te, które na
siebie nachodzą. Pomysł: posortuj po **początku**. Wtedy przedziały do scalenia leżą obok siebie i wystarczy
porównać bieżący przedział z ostatnim w wyniku.

```python
def scal(przedzialy):
    wynik = []
    for p, k in sorted(przedzialy):
        if wynik and p <= wynik[-1][1]:
            wynik[-1][1] = max(wynik[-1][1], k)
        else:
            wynik.append([p, k])
    return wynik
```

To samo daje się zastosować do okien serwisowych, rezerwacji, zakresów adresów IP czy zakresów linii w pliku.
Pokrewne zadanie „wstaw przedział do posortowanej listy rozłącznych przedziałów” robi się w O(n) bez
sortowania: przepisz przedziały przed nowym, scal te, które na niego nachodzą, i przepisz resztę.

:::code_output{id=scalanie-wynik}
code: |
  def scal(przedzialy):
      wynik = []
      for p, k in sorted(przedzialy):
          if wynik and p <= wynik[-1][1]:
              wynik[-1][1] = max(wynik[-1][1], k)
          else:
              wynik.append([p, k])
      return wynik

  print(scal([(8, 10), (1, 3), (2, 6), (6, 7)]))
answer: "[[1, 7], [8, 10]]"
distractors: ["[[1, 6], [6, 7], [8, 10]]", "[[1, 3], [2, 7], [8, 10]]", "[[8, 10], [1, 7]]"]
why: "Po sortowaniu: (1, 3), (2, 6), (6, 7), (8, 10). (2, 6) nachodzi na (1, 3), więc powstaje (1, 6). (6, 7) zaczyna się w chwili 6, a warunek `p <= koniec` scala też przedziały stykające się, więc wychodzi (1, 7). (8, 10) zaczyna się po 7, więc jest osobno."
:::

:::find_bug{id=scalanie-bez-max}
question: "Dla `[(1, 10), (2, 3), (5, 6)]` funkcja zwraca `[[1, 3], [5, 6]]` zamiast `[[1, 10]]`. W której linii jest błąd?"
code: |
  def scal(przedzialy):
      wynik = []
      for p, k in sorted(przedzialy):
          if wynik and p <= wynik[-1][1]:
              wynik[-1][1] = k
          else:
              wynik.append([p, k])
      return wynik
bug_lines: [5]
fix: "wynik[-1][1] = max(wynik[-1][1], k)"
why: "Przedział (2, 3) leży w środku (1, 10). Kod nadpisuje koniec wartością 3 i scalony przedział się skraca, a potem (5, 6) wygląda na osobny. Nowy koniec to maksimum obu końców, bo sortowanie po początku nie mówi nic o kolejności końców."
:::

## Ile sal potrzeba: kopiec albo zamiatanie

Teraz spotkań nie wybierasz, tylko musisz zmieścić **wszystkie**. Ile sal potrzeba? Odpowiedź to największa
liczba spotkań, które trwają w tej samej chwili. Dwa standardowe sposoby, oba O(n log n):

**Kopiec końców.** Obsługuj spotkania według początku. W kopcu (moduł a10) trzymaj końce spotkań, które
zajmują sale. Jeśli najwcześniejszy koniec jest nie późniejszy niż bieżący początek, ta sala się zwolniła:
zastąp jej koniec nowym (`heapreplace`). W przeciwnym razie dołóż nową salę (`heappush`). Wynik to rozmiar kopca.

**Zamiatanie (sweep line).** Zamień każde spotkanie na dwa zdarzenia: `(początek, +1)` i `(koniec, −1)`.
Posortuj zdarzenia i przejdź po nich, licząc, ile spotkań trwa. Największy licznik to odpowiedź.

```python
zdarzenia = []
for p, k in spotkania:
    zdarzenia.append((p, 1))
    zdarzenia.append((k, -1))
teraz = najwiecej = 0
for _, zmiana in sorted(zdarzenia):
    teraz += zmiana
    najwiecej = max(najwiecej, teraz)
```

Remisy rozstrzyga sortowanie krotek: `(10, -1)` jest przed `(10, 1)`, więc spotkanie kończące się o 10
zwalnia salę, zanim zacznie się to od 10. Dla przedziałów półotwartych to dokładnie to, czego chcesz.
Zamiatanie przydaje się też poza salami: szczytowa liczba połączeń, maksymalne obciążenie w oknach czasu.

:::code_output{id=zamiatanie-remis}
code: |
  spotkania = [(0, 10), (10, 20), (5, 15), (15, 25)]
  zdarzenia = []
  for p, k in spotkania:
      zdarzenia.append((p, 1))
      zdarzenia.append((k, -1))
  teraz = najwiecej = 0
  for _, zmiana in sorted(zdarzenia):
      teraz += zmiana
      najwiecej = max(najwiecej, teraz)
  print(najwiecej)
answer: "2"
distractors: ["3", "4", "1"]
why: "W chwili 10 zdarzenie (10, -1) jest przetwarzane przed (10, 1), więc licznik spada do 1 i wraca do 2. Tak samo w chwili 15. Gdyby końce szły po początkach, wyszłoby 3, choć dwie sale wystarczą."
:::

:::quiz_single{id=czas-sale-kopiec}
question: "Jaka jest złożoność czasowa tej funkcji dla n spotkań?"
code: |
  import heapq

  def ile_sal(spotkania):
      zajete = []
      for p, k in sorted(spotkania):
          if zajete and zajete[0] <= p:
              heapq.heapreplace(zajete, k)
          else:
              heapq.heappush(zajete, k)
      return len(zajete)
options:
  - {text: "O(n log n)", correct: true, why: "Sortowanie to O(n log n), a potem każde z n spotkań robi jedną operację na kopcu o rozmiarze najwyżej n, czyli O(log n)."}
  - {text: "O(n)", correct: false, why: "Odczyt `zajete[0]` jest O(1), ale włożenie do kopca i zastąpienie szczytu kosztują O(log n), a przed pętlą jest sortowanie."}
  - {text: "O(n²)", correct: false, why: "Tyle kosztowałoby sprawdzanie każdej sali po kolei. Kopiec od razu podaje salę, która zwalnia się najwcześniej."}
  - {text: "O(n · s), gdzie s to liczba sal", correct: false, why: "Nigdzie nie ma pętli po salach. Kopiec zastępuje przeglądanie sal operacją w czasie logarytmicznym."}
:::

## Jump game i stacje ładowania: zachłanność w O(n)

**Jump game:** `skoki[i]` to największy skok z pola `i`. Czy dojdziesz z pola 0 do ostatniego? Wystarczy
jedna liczba, **zasięg**: najdalsze pole, do którego da się dojść. Jeśli da się dojść do pola j, to do każdego
pola przed nim też (skok może być krótszy). Idź po polach i poprawiaj `zasieg = max(zasieg, i + skoki[i])`.
Gdy `i > zasieg`, utknąłeś. Czas O(n), pamięć O(1).

**Najmniej skoków (jump game II):** to BFS, w którym „poziomy” są spójnymi odcinkami listy. Pola osiągalne
w k skokach kończą się na `koniec`. Przechodząc po nich, liczysz `najdalej`. Na końcu odcinka robisz skok:

```python
def najmniej_skokow(skoki):
    skokow = koniec = najdalej = 0
    for i in range(len(skoki) - 1):
        najdalej = max(najdalej, i + skoki[i])
        if i == koniec:
            skokow += 1
            koniec = najdalej
    return skokow
```

**Stacje na okręgu (gas station):** startujesz od kandydata i sumujesz `energia[i] − koszt[i]`. Gdy bilans
spadnie poniżej zera na stacji i, żadna stacja od kandydata do i nie jest dobrym startem, więc nowym
kandydatem jest i + 1. Jeśli suma wszystkich różnic jest nieujemna, ostatni kandydat jest poprawny.

:::code_output{id=skoki-poziomy}
code: |
  def najmniej_skokow(skoki):
      skokow = koniec = najdalej = 0
      for i in range(len(skoki) - 1):
          najdalej = max(najdalej, i + skoki[i])
          if i == koniec:
              skokow += 1
              koniec = najdalej
      return skokow

  print(najmniej_skokow([2, 3, 1, 1, 4]), najmniej_skokow([1, 1, 1, 1]))
answer: "2 3"
distractors: ["3 3", "2 4", "1 3"]
why: "W pierwszej liście poziom 1 to pola 1 i 2, z pola 1 da się sięgnąć do pola 4, więc wystarczą 2 skoki. W drugiej każdy skok ma długość 1, więc potrzeba 3 skoków. Pętla kończy się przed ostatnim polem, żeby nie liczyć skoku z celu."
:::

:::quiz_single{id=czas-zaznaczanie}
question: "To poprawna, ale wolna wersja jump game. Jaka jest jej złożoność czasowa i pamięciowa dla n pól, gdy skoki mogą mieć długość do n?"
code: |
  def czy_dojdzie(skoki):
      n = len(skoki)
      osiagalne = [False] * n
      osiagalne[0] = True
      for i in range(n):
          if osiagalne[i]:
              koniec = min(n, i + skoki[i] + 1)
              for j in range(i + 1, koniec):
                  osiagalne[j] = True
      return osiagalne[-1]
options:
  - {text: "Czas O(n²), pamięć O(n)", correct: true, why: "Każde osiągalne pole może zaznaczać do n pól za sobą, więc w najgorszym razie wychodzi około n² / 2 kroków. Lista `osiagalne` ma n elementów. Wersja z jedną liczbą `zasieg` ma czas O(n) i pamięć O(1)."}
  - {text: "Czas O(n), pamięć O(n)", correct: false, why: "Zewnętrzna pętla jest liniowa, ale wewnętrzna przechodzi po całym zasięgu skoku, który może mieć długość rzędu n."}
  - {text: "Czas O(n log n), pamięć O(1)", correct: false, why: "Nie ma tu sortowania ani dzielenia na pół, a lista `osiagalne` rośnie razem z n."}
  - {text: "Czas O(2ⁿ), pamięć O(n)", correct: false, why: "Wykładniczo działałaby rekurencja próbująca każdego skoku bez zapamiętywania. Tu każde pole jest obsługiwane raz."}
:::

## Sprawdź się

:::match{id=zadanie-regula}
question: "Dopasuj zadanie do reguły, od której zaczyna się rozwiązanie."
pairs:
  - {left: "Najwięcej niekolidujących spotkań w jednej sali", right: "Sortuj po końcu, bierz pierwsze pasujące"}
  - {left: "Scal nachodzące na siebie przedziały", right: "Sortuj po początku, porównuj z ostatnim w wyniku"}
  - {left: "Ile sal dla wszystkich spotkań", right: "Zdarzenia +1 i −1 albo kopiec końców"}
  - {left: "Czy da się dojść do końca listy skoków", right: "Jedna liczba: najdalszy zasięg"}
  - {left: "Najmniej monet dla dowolnych nominałów", right: "Programowanie dynamiczne, nie zachłanność"}
explanation: "W zadaniach na przedziałach najpierw ustal, po czym sortować: po końcu, gdy wybierasz przedziały, po początku, gdy je scalasz. Monety pokazują, że nie każde zadanie optymalizacyjne ma rozwiązanie zachłanne."
:::

:::quiz_multi{id=fakty-zachlanne}
question: "Które zdania są prawdziwe?"
options:
  - {text: "Algorytm zachłanny nie wraca do podjętych decyzji", correct: true, why: "To jego definicja i źródło szybkości. Dlatego poprawność trzeba uzasadnić osobno."}
  - {text: "Przy przedziałach półotwartych spotkanie (1, 5) i spotkanie (5, 8) mogą odbyć się w jednej sali", correct: true, why: "[1, 5) kończy się tuż przed chwilą 5, a [5, 8) zaczyna się w chwili 5, więc się nie nakładają."}
  - {text: "Sortowanie po długości przedziału daje największą liczbę niekolidujących spotkań", correct: false, why: "Kontrprzykład: (0, 5), (4, 7), (6, 11). Najkrótsze (4, 7) koliduje z dwoma pozostałymi, które razem się mieszczą."}
  - {text: "Liczba potrzebnych sal to największa liczba spotkań trwających naraz", correct: true, why: "Mniej sal nie wystarczy w chwili szczytu, a kopiec albo zamiatanie pokazuje, że tyle sal wystarcza."}
  - {text: "Jeśli zadanie da się rozwiązać zachłannie, to DP da w nim zły wynik", correct: false, why: "DP też da dobry wynik, tylko zwykle wolniej i z większą pamięcią. Zachłanność to szybszy skrót, gdy wolno go użyć."}
:::

:::cloze{id=scalanie-liczby}
text: "Po scaleniu przedziałów domkniętych [1, 4], [2, 3], [4, 6] i [8, 9] zostają {{c1::2}} przedziały. Do zmieszczenia spotkań [0, 5), [1, 3), [2, 6) i [5, 7) potrzeba {{c2::3}} sal."
accept: {c1: ["dwa"], c2: ["trzy"]}
explanation: "[1, 4], [2, 3] i [4, 6] sklejają się w [1, 6], a [8, 9] zostaje osobno. Spotkania [0, 5), [1, 3) i [2, 6) trwają naraz w chwili 2, a [5, 7) dostaje salę zwolnioną w chwili 5."
:::

## Praktyka

Zadania robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.
Limit: 25 min na zadanie. Przy każdej regule zachłannej najpierw spróbuj ją obalić małym kontrprzykładem.

:::task{ref=tasks/t1-scal-okna}
:::

:::task{ref=tasks/t2-najwiecej-spotkan}
:::

:::task{ref=tasks/t3-liczba-sal}
:::

:::task{ref=tasks/t4-czy-dojdzie}
:::

:::task{ref=tasks/t5-najmniej-skokow}
:::

:::task{ref=tasks/t6-trasa-ladowarek}
:::

## Do zeszytu i po angielsku

- Czym różni się algorytm zachłanny od programowania dynamicznego? Podaj przykład, w którym zachłanność zawodzi.
- Opisz dowód przez zamianę dla wyboru aktywności.
- Po czym sortujesz przy scalaniu przedziałów, a po czym przy wyborze aktywności? Dlaczego?
- Jak rozstrzygasz remis „koniec jednego spotkania = początek drugiego” przy liczeniu sal?
- Dlaczego w jump game wystarczy jedna liczba zamiast listy osiągalnych pól?

### Po rozwiązaniu zadań
- Zadanie 1: co się psuje, gdy przy scalaniu wpiszesz koniec bieżącego przedziału zamiast maksimum?
- Zadanie 6: dlaczego po spadku bilansu poniżej zera można pominąć wszystkie stacje od kandydata do bieżącej?

### Po angielsku (2 min, na głos)

Wyjaśnij rozwiązanie zadania 2. Zwroty: *"I sort the meetings by their end time"*, *"I always pick the meeting
that finishes first, because it leaves the most room for the rest"*, *"By an exchange argument, any optimal
schedule can be changed to start with this meeting without losing anything"*, *"Sorting dominates, so the
time complexity is O of n log n"*.
