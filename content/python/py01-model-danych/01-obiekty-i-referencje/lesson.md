---
id: py01-model-danych.l01
title: "Obiekty, referencje i mutowalność"
estimated_minutes: 45
objectives:
  - "Wyjaśniam, że przypisanie wiąże nazwę z obiektem i niczego nie kopiuje"
  - "Odróżniam zmianę obiektu w miejscu od przypisania nazwie nowego obiektu"
  - "Wybieram między aliasem, kopią płytką i kopią głęboką"
  - "Wiem, jaki kontrakt łączy `__eq__` i `__hash__` i dlaczego klucz słownika nie może się zmieniać"
sources:
  - title: "Dokumentacja Pythona: Data model (Objects, values and types)"
    url: "https://docs.python.org/3/reference/datamodel.html"
    kind: docs
  - title: "Dokumentacja Pythona: moduł copy"
    url: "https://docs.python.org/3/library/copy.html"
    kind: docs
  - title: "Python FAQ: Why are default values shared between objects?"
    url: "https://docs.python.org/3/faq/programming.html"
    kind: docs
  - title: "Ned Batchelder: Python Names and Values"
    url: "https://nedbatchelder.com/text/names.html"
    kind: article
---

**Cel lekcji:** umieć przewidzieć, co zrobi kod z listami, słownikami i własnymi obiektami, bo rozumiesz,
co jest nazwą, a co obiektem.

## Nazwa to etykieta, nie pudełko

W Pythonie każda wartość jest **obiektem**. Obiekt ma trzy rzeczy:
- **tożsamość** (identity): numer, który nie zmienia się przez całe życie obiektu; zwraca go `id(x)`,
- **typ**: `type(x)`,
- **wartość**.

**Zmienna to tylko nazwa** przyczepiona do obiektu. Przypisanie `b = a` nie kopiuje listy. Przyczepia drugą
nazwę do **tego samego** obiektu. Dwie nazwy jednego obiektu to **alias**.

```python
a = [1, 2]
b = a          # ta sama lista, druga nazwa
b.append(3)
print(a)       # [1, 2, 3]
```

Dwa różne porównania:
- `a == b` pyta: czy **wartości** są równe? (wywołuje `__eq__`)
- `a is b` pyta: czy to **ten sam obiekt**? (porównuje tożsamość)

`is` stosuj do `None`: `if x is None`. Do liczb i napisów używaj `==`. To, czy dwie równe liczby albo dwa
równe napisy są jednym obiektem, zależy od wewnętrznych optymalizacji interpretera i nie wolno na tym polegać.

:::code_output{id=alias-append}
code: |
  a = [1, 2]
  b = a
  c = [1, 2]
  b.append(3)
  print(a, a is b, a == c)
answer: "[1, 2, 3] True False"
distractors: ["[1, 2] True True", "[1, 2, 3] True True", "[1, 2] False True"]
why: "`b = a` tworzy alias, więc `append` przez `b` zmienia jedyną listę, którą widać też pod nazwą `a`. Lista `c` to osobny obiekt i nadal ma wartość `[1, 2]`, więc `a == c` daje `False`."
:::

:::quiz_single{id=is-czy-eq}
question: "Masz `x = [1, 2]` i `y = [1, 2]`. Co jest prawdą?"
options:
  - {text: "`x == y` jest `True`, a `x is y` jest `False`", correct: true}
  - {text: "Oba porównania dają `True`", correct: false, why: "Każdy literał listy tworzy nowy obiekt. Wartości są równe, ale to dwa różne obiekty."}
  - {text: "Oba porównania dają `False`", correct: false, why: "`==` dla list porównuje elementy po kolei, a te są równe."}
  - {text: "`x is y` jest `True`, bo Python łączy równe listy w jeden obiekt", correct: false, why: "Python nigdy nie łączy obiektów mutowalnych. Gdyby to robił, zmiana `x` zmieniałaby `y`."}
explanation: "`==` porównuje wartości, `is` tożsamość. Dwa literały `[1, 2]` to dwa obiekty o równej wartości."
:::

## Mutowalne i niemutowalne

- **Niemutowalne** (immutable), czyli wartości nie da się zmienić po utworzeniu: `int`, `float`, `bool`, `str`,
  `tuple`, `frozenset`, `bytes`, `None`.
- **Mutowalne** (mutable), czyli można je zmieniać w miejscu: `list`, `dict`, `set`, `bytearray` i domyślnie
  obiekty Twoich klas.

Operacja na obiekcie niemutowalnym zawsze tworzy **nowy obiekt**. `s.upper()` nie zmienia `s`, tylko zwraca
nowy napis. Dlatego `s.upper()` bez przypisania nic nie daje.

Uwaga na `+=`:
- dla listy `a += [3]` zmienia listę **w miejscu** (działa jak `a.extend([3])`), więc widzą to wszystkie aliasy,
- dla `int`, `str` i `tuple` operator `+=` tworzy nowy obiekt i przyczepia do niego nazwę. Aliasy zostają przy starym.

Krotka jest niemutowalna „płytko”: nie zmienisz tego, **na które obiekty wskazuje**, ale jeśli jednym z nich jest
lista, to tę listę nadal można zmieniać.

:::code_output{id=plus-rowna-sie}
code: |
  a = [1, 2]
  b = a
  b += [3]
  x = (1, 2)
  y = x
  y += (3,)
  print(a, x)
answer: "[1, 2, 3] (1, 2)"
distractors: ["[1, 2] (1, 2)", "[1, 2, 3] (1, 2, 3)", "[1, 2] (1, 2, 3)"]
why: "Dla listy `+=` zmienia obiekt w miejscu, więc alias `a` widzi zmianę. Krotki nie da się zmienić, więc `y += (3,)` tworzy nową krotkę i przypina ją tylko do `y`. Nazwa `x` nadal wskazuje starą."
:::

:::code_output{id=krotka-z-lista}
code: |
  t = (1, [2, 3])
  t[1].append(4)
  print(t)
  try:
      t[0] = 9
  except TypeError:
      print("TypeError")
answer: |
  (1, [2, 3, 4])
  TypeError
distractors:
  - "TypeError"
  - "(1, [2, 3])\nTypeError"
  - "(9, [2, 3, 4])"
why: "Krotka nie pozwala podmienić swoich elementów (`t[0] = 9` to `TypeError`), ale lista w środku jest zwykłą, mutowalną listą. Taka krotka nie jest też hashowalna, więc nie może być kluczem słownika."
:::

## Argumenty funkcji: przekazujesz obiekt, nie kopię

Python przekazuje do funkcji **ten sam obiekt**, na który wskazuje argument. Parametr jest po prostu nową
nazwą (aliasem) w środku funkcji. Po angielsku mówi się na to *call by sharing* albo *pass by object reference*.

Skutki:
- jeśli funkcja **zmienia obiekt w miejscu** (`lista.append`, `slownik[k] = v`), wywołujący to zobaczy,
- jeśli funkcja **przypisuje parametrowi nowy obiekt** (`lista = []`), zmienia tylko swoją lokalną nazwę.
  Wywołujący nic nie zauważy.

Dobra praktyka: funkcja albo zmienia argument w miejscu i zwraca `None` (jak `list.sort()`), albo zostawia
argument w spokoju i zwraca nowy obiekt (jak `sorted()`). Mieszanie obu stylów myli czytelnika.

:::code_output{id=argument-alias}
code: |
  def f(lista):
      lista.append(1)
      lista = [9, 9]
      lista.append(2)

  dane = [0]
  f(dane)
  print(dane)
answer: "[0, 1]"
distractors: ["[0]", "[9, 9, 2]", "[0, 1, 2]"]
why: "`append(1)` zmienia obiekt wywołującego. Potem `lista = [9, 9]` przepina lokalną nazwę na nową listę, więc `append(2)` trafia już do niej i znika po wyjściu z funkcji."
:::

## Pułapka: mutowalna wartość domyślna

Wartość domyślna parametru jest obliczana **raz, w chwili wykonania `def`**, a nie przy każdym wywołaniu.
Jeśli jest nią lista albo słownik, wszystkie wywołania bez tego argumentu dzielą **jeden obiekt**.

Poprawny wzorzec: domyślnie `None`, a nowy obiekt tworzysz w ciele funkcji.

```python
def dodaj(x, lista=None):
    if lista is None:
        lista = []
    lista.append(x)
    return lista
```

To jedno z najczęstszych pytań o Pythona na rozmowach. Ta sama zasada dotyczy wartości takich jak
`czas=time.time()`: zostanie policzona raz, przy definicji funkcji.

:::find_bug{id=domyslna-lista}
question: "Drugie wywołanie zwraca `['a', 'b']` zamiast `['b']`. W której linii jest błąd?"
code: |
  def dodaj_tag(tag, tagi=[]):
      tagi.append(tag)
      return tagi

  print(dodaj_tag("a"))
  print(dodaj_tag("b"))
bug_lines: [1]
fix: "Użyj `tagi=None`, a w ciele funkcji: `if tagi is None: tagi = []`."
why: "Lista `[]` powstaje raz, przy wykonaniu `def`, i jest przechowywana w obiekcie funkcji. Każde wywołanie bez argumentu `tagi` dopisuje do tej samej listy. Kod wypisuje `['a']`, a potem `['a', 'b']`."
:::

## Kopia płytka i głęboka

Gdy chcesz niezależny obiekt, musisz go **skopiować**. Są dwa poziomy:

- **Kopia płytka** (shallow copy): nowy pojemnik, ale w środku **te same** obiekty. Robią ją `lista[:]`,
  `list(lista)`, `lista.copy()`, `dict(d)`, `copy.copy(x)`.
- **Kopia głęboka** (deep copy): nowy pojemnik i rekurencyjnie skopiowane wszystko w środku: `copy.deepcopy(x)`.

Dla listy liczb albo napisów kopia płytka wystarcza, bo elementów niemutowalnych i tak nie da się zepsuć.
Różnica wychodzi przy **zagnieżdżeniu**: lista list, słownik list, lista obiektów.

Klasyczna pułapka z mnożeniem listy:

```python
plansza = [[0] * 3] * 3    # ZLE: 3 razy ta sama lista wiersza
plansza = [[0] * 3 for _ in range(3)]   # dobrze: 3 osobne listy
```

`[x] * 3` wkłada do nowej listy trzy razy **ten sam** obiekt `x`. Dla liczb to bez znaczenia, dla listy oznacza
trzy aliasy jednego wiersza.

:::code_output{id=mnozenie-listy}
code: |
  plansza = [[0] * 2] * 2
  plansza[0][0] = 7
  print(plansza)
answer: "[[7, 0], [7, 0]]"
distractors: ["[[7, 0], [0, 0]]", "[[7, 7], [7, 7]]", "[[0, 0], [0, 0]]"]
why: "Zewnętrzne `* 2` nie kopiuje wiersza, tylko wstawia dwa razy ten sam obiekt listy. Zmiana przez `plansza[0]` jest więc widoczna także w `plansza[1]`. Wewnętrzne `[0] * 2` jest bezpieczne, bo `0` jest niemutowalne."
:::

:::code_output{id=kopia-plytka}
code: |
  import copy
  a = [[1], [2]]
  b = a.copy()
  c = copy.deepcopy(a)
  a.append([3])
  a[0].append(9)
  print(b, c)
answer: "[[1, 9], [2]] [[1], [2]]"
distractors: ["[[1], [2]] [[1], [2]]", "[[1, 9], [2], [3]] [[1], [2]]", "[[1, 9], [2]] [[1, 9], [2]]"]
why: "`b` to nowa lista zewnętrzna, więc nie widzi `append([3])`. Ale jej elementy to te same listy wewnętrzne co w `a`, więc widzi `9`. Kopia głęboka `c` skopiowała także listy wewnętrzne."
:::

## Równość, hash i klucze słownika

`dict` i `set` znajdują element w dwóch krokach: najpierw `hash(klucz)` wskazuje miejsce w tablicy, potem `==`
potwierdza, że to ten klucz. Stąd **kontrakt**:

> Jeśli `a == b`, to musi być `hash(a) == hash(b)`. (W drugą stronę nie musi: różne obiekty mogą mieć ten sam hash.)

Druga zasada: **hash nie może się zmieniać, dopóki obiekt siedzi w słowniku albo zbiorze**. Dlatego wbudowane
typy mutowalne (`list`, `dict`, `set`) w ogóle nie są hashowalne.

Jak to wygląda we własnej klasie:
- Domyślnie obiekty porównują się po **tożsamości** (`==` działa jak `is`) i mają hash zgodny z tożsamością.
- Gdy zdefiniujesz `__eq__` i nie zdefiniujesz `__hash__`, Python ustawi `__hash__ = None`. Obiekt przestaje być
  hashowalny. To celowe zabezpieczenie przed złamaniem kontraktu.
- Chcesz porównywać po wartości i używać obiektu jako klucza? Zdefiniuj oba, licząc hash z **tych samych pól**,
  które porównuje `__eq__`, np. `hash((self.x, self.y))`. I nie zmieniaj tych pól po utworzeniu obiektu.

W lekcji o klasach zobaczysz, że `@dataclass(frozen=True)` generuje obie metody za Ciebie.

:::code_output{id=eq-bez-hash}
code: |
  class Punkt:
      def __init__(self, x):
          self.x = x
      def __eq__(self, inny):
          return self.x == inny.x

  print(Punkt(1) == Punkt(1))
  try:
      print(len({Punkt(1), Punkt(1)}))
  except TypeError:
      print("TypeError")
answer: |
  True
  TypeError
distractors:
  - "True\n1"
  - "True\n2"
  - "False\n2"
why: "Klasa definiuje `__eq__`, ale nie `__hash__`, więc Python ustawia `__hash__ = None` i próba włożenia obiektu do zbioru kończy się `TypeError: unhashable type: 'Punkt'`."
:::

:::find_bug{id=zmienny-klucz}
question: "Po zmianie pola obiekt „znika” ze zbioru: kod wypisuje `False`. Która linia jest przyczyną?"
code: |
  class Uzytkownik:
      def __init__(self, login):
          self.login = login
      def __eq__(self, inny):
          return self.login == inny.login
      def __hash__(self):
          return hash(self.login)

  u = Uzytkownik("ala")
  zbior = {u}
  u.login = "ola"
  print(u in zbior)
bug_lines: [11]
fix: "Nie zmieniaj pól, z których liczony jest hash, gdy obiekt jest w zbiorze lub jest kluczem. Usuń obiekt ze zbioru przed zmianą i dodaj po niej albo zrób klasę niemutowalną (`@dataclass(frozen=True)`)."
why: "Zbiór zapamiętał obiekt w miejscu wyliczonym z `hash('ala')`. Po zmianie loginu `hash(u)` wskazuje inne miejsce, więc wyszukiwanie tam nie trafia i `u in zbior` daje `False`, chociaż obiekt nadal fizycznie jest w zbiorze."
:::

## Sprawdź się

:::quiz_single{id=ktora-kopia}
question: "Masz `konfig = {'porty': [80, 443]}`. Funkcja testowa ma dostać wersję, którą może dowolnie zmieniać bez wpływu na oryginał. Co przekazać?"
options:
  - {text: "`copy.deepcopy(konfig)`", correct: true}
  - {text: "`konfig.copy()`", correct: false, why: "Kopia płytka: nowy słownik, ale lista portów jest wspólna. `kopia['porty'].append(8080)` zmieni oryginał."}
  - {text: "`dict(konfig)`", correct: false, why: "To też kopia płytka, z tą samą listą w środku."}
  - {text: "`konfig`", correct: false, why: "To ten sam obiekt, każda zmiana trafi do oryginału."}
explanation: "Słownik zawiera obiekt mutowalny (listę), więc potrzebna jest kopia głęboka."
:::

:::cloze{id=kontrakt-hash}
text: "Kontrakt: jeśli dwa obiekty są równe według ==, to ich {{c1::hash}} też musi być równy. Klasa, która definiuje tylko metodę porównania, przestaje być {{c2::hashowalna}}."
accept: {c1: ["hasz", "hashe", "hash()"], c2: ["hashowalne", "haszowalna", "hashable"]}
explanation: "`dict` i `set` najpierw szukają po hashu, a dopiero potem porównują przez `==`. Równe obiekty z różnymi hashami trafiałyby w różne miejsca."
:::

:::match{id=operacja-skutek}
question: "Lista `a` ma alias `b`. Dopasuj operację do skutku."
pairs:
  - {left: "`b.append(1)`", right: "Zmiana widoczna przez obie nazwy"}
  - {left: "`b = b + [1]`", right: "Powstaje nowa lista, `a` bez zmian"}
  - {left: "`b = copy.deepcopy(a)`", right: "Niezależna kopia razem z zagnieżdżonymi obiektami"}
  - {left: "`b = a[:]`", right: "Nowa lista, ale elementy w środku wspólne"}
explanation: "`b + [1]` tworzy nowy obiekt, a `b += [1]` zmieniłoby listę w miejscu. To jedyny przypadek, gdy te dwa zapisy różnią się skutkiem."
:::

:::flashcard{id=fiszka-przekazywanie}
front: "Jak Python przekazuje argumenty do funkcji: przez wartość czy przez referencję?"
back: "Ani jedno, ani drugie w sensie znanym z C. Funkcja dostaje ten sam obiekt pod nową, lokalną nazwą (call by sharing). Zmiana obiektu w miejscu jest widoczna na zewnątrz, a przypisanie parametrowi nowego obiektu nie jest."
:::

## Praktyka

Zadania robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.

:::task{ref=tasks/t1-gleboka-kopia}
:::

:::task{ref=tasks/t2-wersja}
:::

## Do zeszytu

- Co dokładnie robi `b = a`, gdy `a` jest listą?
- Dlaczego `def f(x, lista=[])` jest błędem i jak wygląda poprawny wzorzec?
- Kiedy kopia płytka nie wystarcza?
- Co łączy `__eq__` i `__hash__`? Co się stanie, gdy zdefiniujesz tylko `__eq__`?

### Po angielsku (2 min, na głos)

Wyjaśnij pułapkę z domyślną listą. Zwroty: *"Assignment binds a name to an object, it never copies"*,
*"Default arguments are evaluated once, at function definition time"*, *"This is a shallow copy, so the nested
lists are still shared"*, *"Objects that compare equal must have the same hash"*.
