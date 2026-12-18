---
id: py02-oop-typy.l01
title: "Klasy, metody specjalne, dataclasses i MRO"
estimated_minutes: 45
objectives:
  - "Odróżniam atrybut klasy od atrybutu instancji i wiem, w jakiej kolejności Python ich szuka"
  - "Implementuję metody specjalne, żeby obiekt współpracował z `len`, `in`, `for`, `==` i `print`"
  - "Używam `@dataclass` (w tym `frozen`, `order`, `field(default_factory=...)`) zamiast pisać boilerplate"
  - "Wyjaśniam, jak działa `super()` i jak Python wyznacza MRO przy dziedziczeniu wielokrotnym"
sources:
  - title: "Dokumentacja Pythona: Tutorial, Classes"
    url: "https://docs.python.org/3/tutorial/classes.html"
    kind: docs
  - title: "Dokumentacja Pythona: Data model (Special method names)"
    url: "https://docs.python.org/3/reference/datamodel.html"
    kind: docs
  - title: "Dokumentacja Pythona: dataclasses"
    url: "https://docs.python.org/3/library/dataclasses.html"
    kind: docs
  - title: "The Python 2.3 Method Resolution Order (opis algorytmu C3)"
    url: "https://docs.python.org/3/howto/mro.html"
    kind: docs
---

**Cel lekcji:** rozumieć, co się dzieje, gdy piszesz `obiekt.atrybut`, i umieć zbudować klasę, która zachowuje
się jak typ wbudowany.

## Atrybuty klasy i instancji

Klasa to obiekt-fabryka. Wywołanie `Klasa(...)` tworzy **instancję** i uruchamia `__init__`, który ją wypełnia.

- **Atrybut instancji** powstaje przez `self.x = ...` i należy do jednego obiektu.
- **Atrybut klasy** jest zapisany w ciele klasy i jest **wspólny** dla wszystkich instancji.

Odczyt `obiekt.x` szuka po kolei: w instancji, potem w klasie, potem w klasach bazowych. **Przypisanie**
`obiekt.x = ...` zawsze zapisuje w instancji i ewentualnie przesłania atrybut klasy o tej samej nazwie.

Wniosek praktyczny: mutowalny atrybut klasy (lista, słownik) to jeden obiekt dzielony przez wszystkie instancje.
Prawie zawsze to błąd. Stan instancji twórz w `__init__`.

Metoda to zwykła funkcja zapisana w klasie. `obiekt.metoda(a)` jest skrótem dla `Klasa.metoda(obiekt, a)`,
stąd pierwszy parametr `self`.

:::code_output{id=atrybut-klasy-lista}
code: |
  class Koszyk:
      produkty = []
      def dodaj(self, p):
          self.produkty.append(p)

  a, b = Koszyk(), Koszyk()
  a.dodaj("mleko")
  print(b.produkty, a.produkty is b.produkty)
answer: "['mleko'] True"
distractors: ["[] False", "[] True", "['mleko'] False"]
why: "`produkty` jest atrybutem klasy, więc `self.produkty` w obu instancjach znajduje tę samą listę. `append` zmienia ją w miejscu. Naprawa: `def __init__(self): self.produkty = []`."
:::

:::code_output{id=przeslanianie-atrybutu}
code: |
  class Licznik:
      n = 0
      def zwieksz(self):
          self.n += 1

  a, b = Licznik(), Licznik()
  a.zwieksz()
  a.zwieksz()
  print(a.n, b.n, Licznik.n)
answer: "2 0 0"
distractors: ["2 2 2", "2 0 2", "0 0 0"]
why: "`self.n += 1` to `self.n = self.n + 1`: odczyt znajduje `n` w klasie (0), a przypisanie tworzy atrybut w instancji `a`. Klasa i instancja `b` nic o tym nie wiedzą. Inaczej niż przy liście, tu nie ma zmiany w miejscu."
:::

## Metody specjalne (dunder methods)

Metody z podwójnym podkreśleniem (double underscore, stąd „dunder”) to haczyki, przez które Twoja klasa
podłącza się pod składnię języka. Nie wywołujesz ich ręcznie, robi to Python.

| Piszesz | Python wywołuje |
|---|---|
| `repr(x)`, wyświetlenie w konsoli i w liście | `x.__repr__()` |
| `str(x)`, `print(x)`, f-string | `x.__str__()`, a gdy go nie ma, `__repr__` |
| `x == y` | `x.__eq__(y)` |
| `x < y` | `x.__lt__(y)` |
| `len(x)` | `x.__len__()` |
| `x[k]` | `x.__getitem__(k)` |
| `k in x` | `x.__contains__(k)` |
| `for e in x` | `x.__iter__()` |
| `x + y` | `x.__add__(y)` |
| `if x:` | `x.__bool__()`, a gdy go nie ma, `__len__() != 0` |

Zasady, o które pytają:
- `__repr__` jest dla programisty (jednoznaczny, najlepiej wyglądający jak kod tworzący obiekt), `__str__` dla
  użytkownika. Jeśli piszesz tylko jedną, pisz `__repr__`.
- Metody porównania dla nieobsługiwanego typu powinny zwracać `NotImplemented` (to stała, nie wyjątek).
  Python spróbuje wtedy zapytać drugi obiekt.
- Obiekt bez `__bool__` i bez `__len__` jest zawsze prawdziwy.

:::code_output{id=repr-w-liscie}
code: |
  class Punkt:
      def __init__(self, x):
          self.x = x
      def __repr__(self):
          return f"Punkt({self.x})"
      def __str__(self):
          return f"<{self.x}>"

  p = Punkt(1)
  print(p, [p], f"{p!r}")
answer: "<1> [Punkt(1)] Punkt(1)"
distractors: ["<1> [<1>] Punkt(1)", "Punkt(1) [Punkt(1)] Punkt(1)", "<1> [<1>] <1>"]
why: "`print(p)` używa `__str__`. Pojemniki pokazują swoje elementy przez `__repr__`, dlatego w liście widać `Punkt(1)`. `!r` w f-stringu wymusza `repr`."
:::

:::code_output{id=len-a-bool}
code: |
  class Kolejka:
      def __init__(self):
          self.elementy = []
      def __len__(self):
          return len(self.elementy)

  k = Kolejka()
  print(bool(k), end=" ")
  k.elementy.append(0)
  print(bool(k), bool(k.elementy[0]))
answer: "False True False"
distractors: ["True True False", "False True True", "True True True"]
why: "Klasa nie ma `__bool__`, więc Python używa `__len__`: pusta kolejka jest fałszywa, niepusta prawdziwa. Liczba 0 jest fałszywa. Dlatego `if not kolejka:` i `if kolejka is None:` znaczą co innego."
:::

## Dataclasses

Klasa, która głównie trzyma dane, wymaga pisania w kółko tego samego: `__init__`, `__repr__`, `__eq__`.
Dekorator `@dataclass` generuje je z adnotacji pól.

```python
from dataclasses import dataclass, field

@dataclass
class Zamowienie:
    id: int
    klient: str
    pozycje: list[str] = field(default_factory=list)
    oplacone: bool = False
```

Najważniejsze opcje:
- `field(default_factory=list)`: nowa lista dla każdej instancji. Zapis `pozycje: list = []` jest zabroniony:
  dataclass zgłosi `ValueError` już przy definicji klasy, właśnie po to, żeby ochronić Cię przed wspólną listą.
- `@dataclass(frozen=True)`: przypisanie do pola rzuca `FrozenInstanceError`. Razem z domyślnym `eq=True`
  daje też `__hash__` liczony z pól, więc obiekt może być kluczem słownika.
- `@dataclass(order=True)`: generuje `<`, `<=`, `>`, `>=`, porównując pola po kolei jak krotki.
- `@dataclass(slots=True)` (od Pythona 3.10): klasa z `__slots__`, czyli mniej pamięci na instancję i brak
  możliwości dopisania atrybutu spoza listy pól.
- `__post_init__(self)`: miejsce na walidację, wywoływane na końcu wygenerowanego `__init__`.

Zwykła (niezamrożona) dataclass z `eq=True` **nie jest hashowalna**: ma `__eq__`, więc `__hash__` jest ustawiony
na `None`. To ta sama reguła co w lekcji o hashach.

:::find_bug{id=dataclass-mutowalny-default}
question: "Ten kod nie dochodzi nawet do linii 8: kończy się wyjątkiem `ValueError` podczas definiowania klasy. W której linii jest błąd?"
code: |
  from dataclasses import dataclass

  @dataclass
  class Zespol:
      nazwa: str
      czlonkowie: list = []

  z = Zespol("infra")
  print(z)
bug_lines: [6]
fix: "Zaimportuj `field` i napisz `czlonkowie: list = field(default_factory=list)`."
why: "Dataclass odmawia mutowalnej wartości domyślnej typu `list`, `dict` lub `set` i zgłasza `ValueError: mutable default <class 'list'> for field czlonkowie is not allowed: use default_factory`. Inaczej wszystkie instancje dzieliłyby jedną listę."
:::

:::code_output{id=frozen-w-zbiorze}
code: |
  from dataclasses import dataclass

  @dataclass(frozen=True)
  class Punkt:
      x: int
      y: int

  a, b = Punkt(1, 2), Punkt(1, 2)
  print(a == b, a is b, len({a, b}), a)
answer: "True False 1 Punkt(x=1, y=2)"
distractors: ["True False 2 Punkt(x=1, y=2)", "False False 2 Punkt(1, 2)", "True True 1 Punkt(x=1, y=2)"]
why: "Wygenerowane `__eq__` porównuje pola, więc obiekty są równe, choć to dwa różne obiekty. `frozen=True` dodaje `__hash__` z pól, więc zbiór traktuje je jako jeden element. `__repr__` też jest wygenerowany."
:::

## Dziedziczenie i super()

Klasa pochodna dziedziczy atrybuty i metody klasy bazowej i może je **nadpisać** (override). `super()` daje
dostęp do wersji z klasy bazowej, najczęściej po to, żeby ją rozszerzyć, a nie zastąpić.

```python
class Pracownik:
    def __init__(self, imie):
        self.imie = imie

class Inzynier(Pracownik):
    def __init__(self, imie, zespol):
        super().__init__(imie)     # najpierw część bazowa
        self.zespol = zespol
```

Jeśli nadpisujesz `__init__` i nie wywołasz `super().__init__(...)`, kod klasy bazowej się **nie wykona** i jej
atrybuty nie powstaną. Python nie robi tego automatycznie.

`isinstance(x, Pracownik)` jest prawdziwe także dla obiektów klas pochodnych. Dlatego do sprawdzania typu używaj
`isinstance`, a nie `type(x) == Pracownik`.

Dziedziczenie oznacza relację „jest” (inżynier **jest** pracownikiem). Gdy relacja to „ma” (samochód **ma**
silnik), użyj **kompozycji**: trzymaj drugi obiekt w atrybucie. Zasada z rozmów: *favor composition over
inheritance*, bo głębokie hierarchie trudno zmieniać.

:::find_bug{id=brak-super-init}
question: "Linia 12 kończy się wyjątkiem `AttributeError: 'Admin' object has no attribute 'login'`. Gdzie trzeba dopisać brakujące wywołanie?"
code: |
  class Uzytkownik:
      def __init__(self, login):
          self.login = login
      def opis(self):
          return f"uzytkownik {self.login}"

  class Admin(Uzytkownik):
      def __init__(self, login, poziom):
          self.poziom = poziom

  a = Admin("ala", 3)
  print(a.opis())
bug_lines: [9]
fix: "W `Admin.__init__` dopisz `super().__init__(login)` przed `self.poziom = poziom`."
why: "`Admin` nadpisuje `__init__`, więc `Uzytkownik.__init__` nie jest wywoływany i atrybut `login` nigdy nie powstaje. Odziedziczona metoda `opis` próbuje go odczytać i dostaje `AttributeError`."
:::

## Dziedziczenie wielokrotne i MRO

Klasa może mieć kilka klas bazowych. Kolejność, w jakiej Python szuka atrybutu, to **MRO** (Method Resolution
Order). Zobaczysz ją w `Klasa.__mro__`. Python wylicza ją algorytmem **C3**, który gwarantuje, że:
- klasa pochodna jest zawsze przed swoimi bazami,
- bazy zachowują kolejność z nagłówka `class D(B, C)`,
- każda klasa występuje dokładnie raz, nawet w „diamencie” (B i C dziedziczą po A, a D po B i C).

Dla diamentu MRO to `D, B, C, A, object`.

Najczęstsze nieporozumienie: **`super()` nie znaczy „moja klasa bazowa”**. Znaczy „następna klasa w MRO obiektu,
na którym działam”. W diamencie `super()` wywołane w `B` na obiekcie typu `D` trafi do `C`, a nie do `A`.
Dzięki temu, jeśli każda klasa woła `super()`, każda metoda w łańcuchu wykona się dokładnie raz.

W praktyce dziedziczenie wielokrotne spotkasz głównie jako **mixiny**: małe klasy dodające jedną umiejętność
(np. `LoginRequiredMixin` w Django). Mixin stoi w nagłówku przed klasą główną, żeby był wcześniej w MRO.

:::code_output{id=mro-diament}
code: |
  class A:
      def kto(self):
          return ["A"]
  class B(A):
      def kto(self):
          return ["B"] + super().kto()
  class C(A):
      def kto(self):
          return ["C"] + super().kto()
  class D(B, C):
      pass

  print(D().kto(), B().kto())
answer: "['B', 'C', 'A'] ['B', 'A']"
distractors: ["['B', 'A'] ['B', 'A']", "['B', 'A', 'C', 'A'] ['B', 'A']", "['D', 'B', 'C', 'A'] ['B', 'A']"]
why: "MRO klasy `D` to D, B, C, A. `D` nie ma własnego `kto`, więc startuje `B.kto`. Jego `super()` na obiekcie typu `D` wskazuje następną klasę w MRO, czyli `C`, a dopiero `super()` w `C` trafia do `A`. Dla obiektu typu `B` MRO to B, A."
:::

:::quiz_single{id=super-znaczenie}
question: "Co dokładnie robi `super().metoda()` wywołane w klasie `B`?"
options:
  - {text: "Szuka `metoda` w klasach, które w MRO typu obiektu `self` stoją po `B`", correct: true}
  - {text: "Zawsze wywołuje `metoda` z pierwszej klasy bazowej wpisanej w nagłówku `class B(...)`", correct: false, why: "Tak jest tylko przy dziedziczeniu pojedynczym. W diamencie następną klasą w MRO może być „rodzeństwo”, a nie baza."}
  - {text: "Tworzy nowy, tymczasowy obiekt klasy bazowej i wywołuje metodę na nim", correct: false, why: "Żaden nowy obiekt nie powstaje. Metoda dostaje ten sam `self`."}
  - {text: "Wywołuje `metoda` we wszystkich klasach bazowych po kolei", correct: false, why: "Wywołuje jedną metodę: z następnej klasy w MRO. Cały łańcuch wykona się tylko wtedy, gdy każda klasa sama zawoła `super()`."}
explanation: "`super()` idzie po MRO obiektu, nie po nagłówku klasy, w której jest napisane."
:::

## property, classmethod, staticmethod

- `@property` zamienia metodę w atrybut tylko do odczytu: `konto.saldo` zamiast `konto.saldo()`. Z setterem
  (`@saldo.setter`) pozwala dodać walidację bez zmiany sposobu użycia klasy. Dlatego w Pythonie nie pisze się
  na zapas metod `get_x` i `set_x`: zaczynasz od zwykłego atrybutu, a property dodajesz, gdy jest potrzebne.
- `@classmethod` dostaje klasę (`cls`) zamiast instancji. Główne zastosowanie: alternatywne konstruktory,
  np. `Wersja.z_napisu("1.2.3")` albo `datetime.fromtimestamp(...)`. Dzięki `cls(...)` działa poprawnie także
  w klasach pochodnych.
- `@staticmethod` nie dostaje ani `self`, ani `cls`. To zwykła funkcja, która leży w klasie dla porządku.

Konwencja: nazwa z jednym podkreśleniem (`_saldo`) oznacza „szczegół wewnętrzny, nie ruszaj z zewnątrz”.
Python tego nie wymusza. To umowa między programistami.

:::code_output{id=property-walidacja}
code: |
  class Konto:
      _saldo = 0
      @property
      def saldo(self):
          return self._saldo
      @saldo.setter
      def saldo(self, v):
          if v < 0:
              raise ValueError("ujemne saldo")
          self._saldo = v

  k = Konto()
  k.saldo = 50
  try:
      k.saldo = -1
  except ValueError as e:
      print(k.saldo, e)
answer: "50 ujemne saldo"
distractors: ["-1 ujemne saldo", "0 ujemne saldo", "AttributeError"]
why: "Przypisanie `k.saldo = ...` wywołuje setter. Pierwsze przechodzi walidację, drugie rzuca `ValueError` przed zapisem, więc saldo zostaje 50."
:::

## Sprawdź się

:::quiz_multi{id=dataclass-generuje}
question: "Co wygeneruje samo `@dataclass` (bez żadnych opcji) dla klasy z polami `x: int` i `y: int`?"
options:
  - {text: "`__init__(self, x, y)`", correct: true}
  - {text: "`__repr__` w postaci `Klasa(x=1, y=2)`", correct: true}
  - {text: "`__eq__` porównujące pola", correct: true}
  - {text: "`__lt__` i pozostałe porównania porządkujące", correct: false, why: "Dopiero z opcją `order=True`."}
  - {text: "`__hash__` liczony z pól", correct: false, why: "Przeciwnie: skoro jest `__eq__`, a klasa nie jest zamrożona, `__hash__` zostaje ustawiony na `None`. Hash z pól daje `frozen=True`."}
:::

:::match{id=dunder-dopasuj}
question: "Dopasuj zapis do metody specjalnej, którą wywoła Python."
pairs:
  - {left: "`x in pojemnik`", right: "`__contains__`"}
  - {left: "`pojemnik[x]`", right: "`__getitem__`"}
  - {left: "`for x in pojemnik`", right: "`__iter__`"}
  - {left: "`print(pojemnik)`", right: "`__str__`"}
  - {left: "`pojemnik == inny`", right: "`__eq__`"}
explanation: "Gdy klasa nie ma `__contains__`, operator `in` przechodzi po elementach przez `__iter__`. Gdy nie ma `__str__`, `print` używa `__repr__`."
:::

:::cloze{id=mro-luka}
text: "Kolejność przeszukiwania klas przy dostępie do atrybutu to {{c1::MRO}}. Dla klas A, B(A), C(A) i D(B, C) wynosi ona: D, B, {{c2::C}}, A, object."
accept: {c1: ["mro", "method resolution order", "__mro__"], c2: ["c"]}
explanation: "Algorytm C3 stawia klasę pochodną przed bazami i zachowuje kolejność baz z nagłówka, więc wspólna baza A trafia na koniec, za B i C."
:::

:::flashcard{id=fiszka-repr-str}
front: "Czym różnią się `__repr__` i `__str__`? Którą napisać, jeśli tylko jedną?"
back: "`__repr__`: jednoznaczny opis dla programisty (debugowanie, logi, konsola, elementy w liście). `__str__`: czytelny tekst dla użytkownika (`print`, f-string). Gdy brakuje `__str__`, Python używa `__repr__`, więc jeśli piszesz jedną, pisz `__repr__`."
:::

## Praktyka

Zadanie robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.
To klasyk z rozmów: połączenie słownika z kolejnością użycia.

:::task{ref=tasks/t1-lru-cache}
:::

## Do zeszytu

- Gdzie Python szuka `obiekt.x` i gdzie zapisuje przy `obiekt.x = 1`?
- Co generuje `@dataclass`, a co dopiero `frozen=True` i `order=True`?
- Co oznacza `super()` w klasie, która jest częścią diamentu?
- Kiedy dziedziczenie, a kiedy kompozycja?

### Po angielsku (2 min, na głos)

Wyjaśnij MRO na przykładzie diamentu. Zwroty: *"super() delegates to the next class in the MRO, not necessarily
the parent"*, *"Class attributes are shared by all instances"*, *"A frozen dataclass is hashable because its
fields can't change"*, *"I'd favor composition over inheritance here"*.
