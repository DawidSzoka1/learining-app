---
id: py01-model-danych.l02
title: "Zakresy, domknięcia, iteratory i generatory"
estimated_minutes: 45
objectives:
  - "Stosuję regułę LEGB i wiem, kiedy potrzebne są `global` i `nonlocal`"
  - "Wyjaśniam, co zapamiętuje domknięcie i skąd bierze się późne wiązanie w pętli"
  - "Odróżniam obiekt iterowalny od iteratora i wiem, że iterator jest jednorazowy"
  - "Piszę generatory i leniwe potoki zamiast budować duże listy w pamięci"
sources:
  - title: "Dokumentacja Pythona: Execution model (Naming and binding)"
    url: "https://docs.python.org/3/reference/executionmodel.html"
    kind: docs
  - title: "Python FAQ: Why do lambdas defined in a loop with different values all return the same result?"
    url: "https://docs.python.org/3/faq/programming.html"
    kind: docs
  - title: "Dokumentacja Pythona: Functional Programming HOWTO (Iterators, Generators)"
    url: "https://docs.python.org/3/howto/functional.html"
    kind: docs
  - title: "Dokumentacja Pythona: itertools"
    url: "https://docs.python.org/3/library/itertools.html"
    kind: docs
---

**Cel lekcji:** wiedzieć, gdzie Python szuka nazwy, co pamięta funkcja zagnieżdżona i jak działa pętla `for`
od środka.

## Gdzie Python szuka nazwy: LEGB

Gdy używasz nazwy, Python szuka jej po kolei w czterech zakresach (scope):

1. **L**ocal: wnętrze bieżącej funkcji,
2. **E**nclosing: funkcje, w których bieżąca jest zagnieżdżona,
3. **G**lobal: poziom modułu (pliku),
4. **B**uiltins: nazwy wbudowane, np. `len`, `print`.

Najważniejsza reguła: **jeśli funkcja gdziekolwiek przypisuje do nazwy, ta nazwa jest lokalna w całej funkcji.**
Python ustala to podczas kompilacji funkcji, zanim wykona pierwszą linię. Dlatego odczyt przed przypisaniem
kończy się `UnboundLocalError`, nawet jeśli istnieje zmienna globalna o tej samej nazwie.

Dwa słowa kluczowe zmieniają to zachowanie:
- `global x`: przypisania do `x` w tej funkcji dotyczą zmiennej modułu,
- `nonlocal x`: przypisania dotyczą zmiennej z funkcji otaczającej.

Uwaga: zakres tworzą funkcje, klasy i moduły. Pętle `for` i bloki `if` **nie** tworzą własnego zakresu, więc
zmienna pętli istnieje po pętli.

:::code_output{id=unbound-local}
code: |
  licznik = 10

  def zwieksz():
      try:
          licznik += 1
      except UnboundLocalError:
          return "UnboundLocalError"
      return licznik

  print(zwieksz(), licznik)
answer: "UnboundLocalError 10"
distractors: ["11 11", "11 10", "NameError 10"]
why: "`licznik += 1` to przypisanie, więc `licznik` jest w tej funkcji nazwą lokalną. Lokalna jeszcze nie ma wartości, gdy `+=` próbuje ją odczytać. Globalne `licznik` pozostaje nietknięte. Naprawa: `global licznik` albo lepiej przekazanie wartości argumentem."
:::

:::quiz_single{id=legb-kolejnosc}
question: "Funkcja `wew` jest zdefiniowana wewnątrz `zew`. W `wew` używasz nazwy `dane`, do której `wew` niczego nie przypisuje. W jakiej kolejności Python jej szuka?"
options:
  - {text: "lokalne `wew` → lokalne `zew` → moduł → nazwy wbudowane", correct: true}
  - {text: "moduł → lokalne `zew` → lokalne `wew` → nazwy wbudowane", correct: false, why: "Szukanie idzie od najbardziej wewnętrznego zakresu na zewnątrz, nie odwrotnie."}
  - {text: "lokalne `wew` → moduł → nazwy wbudowane (funkcja otaczająca jest pomijana)", correct: false, why: "Zakres funkcji otaczającej (E w LEGB) jest sprawdzany przed globalnym. Na tym opierają się domknięcia."}
  - {text: "lokalne `wew` → funkcja, która wywołała `wew` → moduł", correct: false, why: "Liczy się miejsce DEFINICJI funkcji w kodzie (zakres leksykalny), a nie to, kto ją wywołał."}
explanation: "LEGB: Local, Enclosing, Global, Builtins. Zakresy są leksykalne: wynikają z tego, gdzie funkcja jest napisana."
:::

## Domknięcia

Funkcja zagnieżdżona może używać zmiennych funkcji otaczającej **także po tym, jak tamta się zakończyła**.
Taka funkcja razem z zapamiętanymi zmiennymi to **domknięcie** (closure).

```python
def stworz_mnoznik(k):
    def pomnoz(x):
        return x * k      # k pochodzi z funkcji otaczającej
    return pomnoz

razy3 = stworz_mnoznik(3)
print(razy3(5))           # 15
```

Domknięcie to tani sposób na funkcję ze stanem: licznik, cache, konfiguracja. Na domknięciach zbudowane są
dekoratory (moduł py02).

Żeby funkcja wewnętrzna mogła **przypisać** nową wartość zmiennej z funkcji otaczającej, potrzebuje `nonlocal`.
Bez tego przypisanie tworzy nową zmienną lokalną (reguła z poprzedniego kroku). Samo wywołanie metody
zmieniającej obiekt, np. `lista.append(x)`, nie jest przypisaniem i `nonlocal` nie wymaga.

:::find_bug{id=licznik-bez-nonlocal}
question: "Wywołanie `nastepny()` kończy się wyjątkiem `UnboundLocalError`. Czego brakuje i w której linii leży problem?"
code: |
  def stworz_licznik():
      n = 0
      def nastepny():
          n += 1
          return n
      return nastepny

  nastepny = stworz_licznik()
  print(nastepny())
bug_lines: [4]
fix: "Dodaj `nonlocal n` jako pierwszą linię funkcji `nastepny`."
why: "`n += 1` to przypisanie, więc `n` staje się zmienną lokalną funkcji `nastepny` i nie ma jeszcze wartości w chwili odczytu. Python zgłasza `UnboundLocalError`. Deklaracja `nonlocal n` mówi, że chodzi o `n` z funkcji `stworz_licznik`."
:::

## Późne wiązanie: domknięcie pamięta zmienną, nie wartość

Domknięcie nie kopiuje wartości zmiennej. Trzyma odwołanie do **zmiennej**, a jej wartość odczytuje dopiero
**w chwili wywołania**. To się nazywa późne wiązanie (late binding).

Typowa wpadka: funkcje tworzone w pętli. Wszystkie dzielą tę samą zmienną pętli, więc po zakończeniu pętli
wszystkie widzą jej **ostatnią** wartość.

Dwie naprawy:
- zamrozić wartość w argumencie domyślnym: `lambda x, i=i: x * i` (wartość domyślna jest obliczana przy
  definicji, to ta sama reguła co przy pułapce z `lista=[]`, tym razem użyta celowo),
- użyć `functools.partial(funkcja, i)` albo funkcji fabrykującej, jak `stworz_mnoznik(i)` wyżej.

:::code_output{id=pozne-wiazanie}
code: |
  funkcje = []
  for i in range(3):
      funkcje.append(lambda: i * 10)
  print([f() for f in funkcje])

  poprawione = [lambda i=i: i * 10 for i in range(3)]
  print([f() for f in poprawione])
answer: |
  [20, 20, 20]
  [0, 10, 20]
distractors:
  - "[0, 10, 20]\n[0, 10, 20]"
  - "[20, 20, 20]\n[20, 20, 20]"
  - "[0, 0, 0]\n[0, 10, 20]"
why: "Każda lambda z pierwszej pętli odczytuje `i` dopiero przy wywołaniu, a wtedy `i` ma już wartość 2. W drugiej wersji `i=i` zapamiętuje bieżącą wartość jako domyślny argument w chwili tworzenia lambdy."
:::

## Iterowalny a iterator

Pętla `for` działa na wszystkim, co spełnia **protokół iteracji**:

- **Obiekt iterowalny** (iterable) ma metodę `__iter__`, która zwraca iterator. Przykłady: lista, napis, słownik,
  plik, `range`.
- **Iterator** ma metodę `__next__`, która zwraca kolejny element albo rzuca `StopIteration`, gdy elementy się
  skończyły. Iterator jest też iterowalny: jego `__iter__` zwraca jego samego.

Pętla `for x in dane:` robi w środku to:

```python
it = iter(dane)            # dane.__iter__()
while True:
    try:
        x = next(it)       # it.__next__()
    except StopIteration:
        break
    ...                    # ciało pętli
```

Kluczowa różnica praktyczna: **listę możesz przejść wiele razy, iterator tylko raz.** Po wyczerpaniu jest
pusty na zawsze. Iteratorami są m.in. wyniki `zip`, `map`, `filter`, `enumerate`, `reversed`, otwarty plik
oraz generatory. Nie mają `len()` i nie da się ich indeksować.

:::code_output{id=iterator-jednorazowy}
code: |
  liczby = [1, 2, 3]
  kwadraty = map(lambda x: x * x, liczby)
  print(sum(kwadraty), sum(kwadraty), sum(liczby), sum(liczby))
answer: "14 0 6 6"
distractors: ["14 14 6 6", "14 0 6 0", "TypeError"]
why: "`map` zwraca iterator. Pierwsze `sum` zużywa wszystkie elementy, więc drugie dostaje pusty iterator i zwraca 0. Lista jest iterowalna wielokrotnie: każde `sum(liczby)` dostaje nowy iterator."
:::

:::code_output{id=zip-ten-sam-iterator}
code: |
  it = iter([1, 2, 3, 4, 5, 6])
  print(next(it))
  print(list(zip(it, it)))
answer: |
  1
  [(2, 3), (4, 5)]
distractors:
  - "1\n[(2, 2), (3, 3), (4, 4), (5, 5), (6, 6)]"
  - "1\n[(2, 3), (4, 5), (6, None)]"
  - "1\n[(1, 2), (3, 4), (5, 6)]"
why: "`next(it)` zużywa 1. `zip(it, it)` pobiera na zmianę z TEGO SAMEGO iteratora: 2 i 3, potem 4 i 5. Przy trzeciej parze bierze 6, ale dla drugiego elementu dostaje `StopIteration`, więc `zip` kończy i 6 przepada."
:::

## Generatory

**Generator** to najprostszy sposób na napisanie iteratora. Funkcja ze słowem `yield` po wywołaniu **nie wykonuje
swojego ciała**, tylko zwraca obiekt generatora. Kod rusza dopiero przy `next()`, biegnie do najbliższego `yield`,
oddaje wartość i **zamraża się** z zachowaniem zmiennych lokalnych. Następne `next()` wznawia go od tego miejsca.
Gdy funkcja się skończy, generator rzuca `StopIteration`.

```python
def odliczaj(n):
    while n > 0:
        yield n
        n -= 1

for x in odliczaj(3):
    print(x)          # 3, 2, 1
```

Krótsza forma to **wyrażenie generatorowe**: `(x * x for x in dane)`. Wygląda jak list comprehension w nawiasach
okrągłych, ale niczego nie liczy z góry.

Po co to wszystko:
- **pamięć**: `sum(x * x for x in range(10**8))` trzyma w pamięci jedną liczbę naraz, a wersja z `[...]`
  zbudowałaby listę stu milionów elementów,
- **leniwość** (lazy evaluation): liczysz tylko tyle, ile ktoś zużyje; można przerwać wcześniej,
- **strumienie bez końca**: generator może nigdy się nie kończyć (`itertools.count()`).

`yield from inny_iterowalny` oddaje po kolei wszystkie elementy innego obiektu iterowalnego.

:::code_output{id=generator-leniwy}
code: |
  def gen():
      print("start")
      yield 1
      print("dalej")
      yield 2

  g = gen()
  print("mam generator")
  print(next(g))
  print(next(g))
answer: |
  mam generator
  start
  1
  dalej
  2
distractors:
  - "start\nmam generator\n1\ndalej\n2"
  - "start\ndalej\nmam generator\n1\n2"
  - "mam generator\nstart\ndalej\n1\n2"
why: "Wywołanie `gen()` tylko tworzy generator, ciało jeszcze nie rusza. Pierwsze `next` wykonuje kod do pierwszego `yield` (wypisuje „start”), drugie wznawia od tego miejsca (wypisuje „dalej”)."
:::

:::quiz_single{id=pamiec-generator}
question: "Plik logów ma 20 GB. Chcesz policzyć linie zawierające „ERROR”. Która wersja nie wczyta całego pliku do pamięci?"
options:
  - {text: "`sum(1 for linia in plik if 'ERROR' in linia)`", correct: true, why: "Obiekt pliku jest iteratorem po liniach, a wyrażenie generatorowe przetwarza je po jednej."}
  - {text: "`len([l for l in plik.readlines() if 'ERROR' in l])`", correct: false, why: "`readlines()` wczytuje wszystkie linie do listy, a comprehension buduje drugą listę."}
  - {text: "`plik.read().count('ERROR')`", correct: false, why: "`read()` wczytuje cały plik jako jeden napis. Dodatkowo liczy wystąpienia, a nie linie."}
  - {text: "`len(list(filter(lambda l: 'ERROR' in l, plik)))`", correct: false, why: "`filter` jest leniwy, ale `list(...)` zbiera wszystkie pasujące linie do pamięci tylko po to, żeby je policzyć."}
explanation: "Iteracja po pliku linia po linii plus wyrażenie generatorowe to stała pamięć niezależnie od rozmiaru pliku."
:::

## Leniwe potoki i itertools

Generatory można łączyć w **potok** (pipeline): każdy etap bierze iterator i oddaje iterator. Dane płyną po
jednym elemencie przez wszystkie etapy, nic nie jest gromadzone.

```python
linie = (l.rstrip("\n") for l in plik)
bledy = (l for l in linie if "ERROR" in l)
pierwsze = itertools.islice(bledy, 10)   # tylko 10 pierwszych
```

Przydatne narzędzia z `itertools` (wszystkie leniwe):
- `islice(it, n)`: pierwsze `n` elementów (iteratora nie da się ciąć przez `it[:n]`),
- `chain(a, b)`: najpierw elementy `a`, potem `b`,
- `count(start)`: nieskończony licznik,
- `groupby`, `accumulate`, `pairwise`, `batched` (od Pythona 3.12): warto przejrzeć dokumentację.

Kiedy jednak lista: gdy potrzebujesz `len()`, indeksu, sortowania albo **kilku przejść** po tych samych danych.

Typowy błąd: przejść generator raz (np. żeby coś policzyć), a potem próbować drugi raz. Drugie przejście nie
zgłasza błędu, po prostu nic nie robi. Takie ciche błędy są najgorsze.

:::find_bug{id=generator-dwa-razy}
question: "Funkcja ma zwrócić udział każdej liczby w sumie, ale zwraca pustą listę. Która linia sprawia, że pętla z linii 3 nie ma czego przetwarzać?"
code: |
  def udzialy(liczby):
      suma = sum(liczby)
      return [x / suma for x in liczby]

  dane = (int(s) for s in "1 1 2".split())
  print(udzialy(dane))
bug_lines: [5]
fix: "Przekaż listę: `dane = [int(s) for s in \"1 1 2\".split()]`. Druga możliwość to `liczby = list(liczby)` na początku funkcji, jeśli ma ona przyjmować dowolny obiekt iterowalny."
why: "`dane` to generator, czyli iterator jednorazowy. `sum(liczby)` zużywa go w całości (suma to 4), więc list comprehension w linii 3 dostaje już pusty iterator. Kod wypisuje `[]` bez żadnego błędu."
:::

## Sprawdź się

:::code_output{id=nonlocal-licznik}
code: |
  def stworz():
      suma = 0
      def dodaj(x):
          nonlocal suma
          suma += x
          return suma
      return dodaj

  a, b = stworz(), stworz()
  a(5)
  print(a(1), b(1))
answer: "6 1"
distractors: ["6 7", "1 1", "6 6"]
why: "Każde wywołanie `stworz()` tworzy nową zmienną `suma` i nowe domknięcie. `a` i `b` mają niezależny stan: `a` widziało 5 i 1, `b` tylko 1."
:::

:::code_output{id=genexp-kiedy}
code: |
  dane = [1, 2, 3]
  g = (x * 2 for x in dane)
  dane.append(4)
  print(list(g), list(g))
answer: "[2, 4, 6, 8] []"
distractors: ["[2, 4, 6] []", "[2, 4, 6, 8] [2, 4, 6, 8]", "[2, 4, 6] [2, 4, 6]"]
why: "Wyrażenie generatorowe jest leniwe: elementy listy czyta dopiero przy `list(g)`, a wtedy lista ma już cztery elementy. Drugie `list(g)` dostaje wyczerpany generator."
:::

:::cloze{id=protokol-iteracji}
text: "Funkcja wbudowana {{c1::iter}} zwraca iterator dla obiektu iterowalnego, a funkcja {{c2::next}} pobiera z niego kolejny element. Koniec elementów iterator zgłasza wyjątkiem {{c3::StopIteration}}."
accept: {c1: ["iter()"], c2: ["next()"], c3: ["stopiteration"]}
explanation: "Pętla `for` robi dokładnie to: woła `iter()` raz, potem `next()` do skutku i łapie `StopIteration`."
:::

:::match{id=co-jest-czym}
question: "Dopasuj wyrażenie do tego, co zwraca."
pairs:
  - {left: "`[x for x in dane]`", right: "Lista: wszystko policzone od razu, wiele przejść"}
  - {left: "`(x for x in dane)`", right: "Generator: liczy leniwie, jedno przejście"}
  - {left: "`range(10**9)`", right: "Leniwy obiekt iterowalny: wiele przejść, zna swoją długość"}
  - {left: "`iter(dane)`", right: "Nowy iterator po istniejącym pojemniku"}
explanation: "`range` nie jest iteratorem: nie zużywa się, ma `len()` i indeksowanie, a pamięci zajmuje tyle samo niezależnie od rozmiaru."
:::

:::flashcard{id=fiszka-domkniecie}
front: "Co to jest domknięcie (closure) i co dokładnie zapamiętuje?"
back: "Funkcja zagnieżdżona razem ze zmiennymi funkcji otaczającej, których używa. Zapamiętuje zmienne, a nie ich wartości z chwili definicji: wartość jest odczytywana przy wywołaniu (późne wiązanie). Do przypisania takiej zmiennej potrzebne jest `nonlocal`."
:::

## Praktyka

Zadania robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.

:::task{ref=tasks/t1-okno-przesuwne}
:::

:::task{ref=tasks/t2-srednia-kroczaca}
:::

## Do zeszytu

- Dlaczego odczyt zmiennej globalnej w funkcji działa, a `x += 1` już nie?
- Co wypisze lista lambd utworzonych w pętli i jak to naprawić?
- Czym różni się obiekt iterowalny od iteratora? Podaj po dwa przykłady.
- Co się dzieje przy wywołaniu funkcji z `yield`, a co przy `next()`?

### Po angielsku (2 min, na głos)

Wyjaśnij, czym generator różni się od listy. Zwroty: *"A generator produces values lazily, one at a time"*,
*"An iterator can only be consumed once"*, *"The closure captures the variable, not its value"*,
*"Python resolves names using the LEGB rule"*.
