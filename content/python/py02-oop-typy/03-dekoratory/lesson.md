---
id: py02-oop-typy.l03
title: "Dekoratory"
estimated_minutes: 35
objectives:
  - "Wyjaśniam, że `@dekorator` to zwykłe podstawienie `f = dekorator(f)` wykonywane przy definicji funkcji"
  - "Piszę dekorator z `*args, **kwargs` i `functools.wraps`, który zwraca wynik oryginalnej funkcji"
  - "Piszę dekorator z parametrami (trzy poziomy funkcji) i wiem, w jakiej kolejności działają dekoratory ułożone w stos"
  - "Używam `functools.lru_cache` i znam jego ograniczenia"
sources:
  - title: "Dokumentacja Pythona: Glossary, decorator"
    url: "https://docs.python.org/3/glossary.html"
    kind: docs
  - title: "Dokumentacja Pythona: functools (wraps, lru_cache, cache)"
    url: "https://docs.python.org/3/library/functools.html"
    kind: docs
  - title: "Dokumentacja Pythona: Function definitions (składnia dekoratorów)"
    url: "https://docs.python.org/3/reference/compound_stmts.html"
    kind: docs
---

**Cel lekcji:** umieć napisać z pamięci poprawny dekorator, bo to częste zadanie „na rozgrzewkę” na rozmowach
i codzienne narzędzie we frameworkach (`@app.route`, `@login_required`, `@pytest.fixture`, `@dataclass`).

## Dekorator to funkcja, która bierze funkcję

W Pythonie funkcja jest obiektem: można ją przypisać do zmiennej, przekazać jako argument i zwrócić z innej
funkcji. **Dekorator** to funkcja, która przyjmuje funkcję i zwraca (zwykle inną) funkcję.

Zapis z małpą to tylko skrót:

```python
@dekorator
def f(): ...

# znaczy dokładnie to samo co:
def f(): ...
f = dekorator(f)
```

Dwie konsekwencje:
- Dekorator wykonuje się **raz, w chwili definicji funkcji** (zwykle przy imporcie modułu), a nie przy każdym
  jej wywołaniu. Przy wywołaniach działa to, co dekorator zwrócił.
- Po dekoracji nazwa `f` wskazuje na to, co zwrócił dekorator. Jeśli dekorator zwróci `None`, to `f` będzie `None`.

Najprostsze dekoratory tylko rejestrują funkcję i oddają ją bez zmian. Tak działa np. `@app.route("/")` we
Flasku: zapisuje funkcję w tabeli tras.

:::code_output{id=dekorator-kiedy}
code: |
  def rejestruj(f):
      print("dekoruje", f.__name__)
      return f

  @rejestruj
  def start():
      print("start")

  print("przed")
  start()
answer: |
  dekoruje start
  przed
  start
distractors:
  - "przed\ndekoruje start\nstart"
  - "przed\nstart"
  - "dekoruje start\nprzed\ndekoruje start\nstart"
why: "Dekorator uruchamia się w chwili wykonania instrukcji `def`, czyli zanim program dojdzie do `print(\"przed\")`. Samo wywołanie `start()` już go nie uruchamia, bo `rejestruj` zwrócił oryginalną funkcję."
:::

## Wrapper: kod przed i po wywołaniu

Żeby zmienić zachowanie funkcji, dekorator zwraca nową funkcję (wrapper), która woła oryginał i robi coś
przed albo po. Wrapper jest **domknięciem**: pamięta `f` z funkcji otaczającej.

Szablon, który warto umieć na pamięć:

```python
import functools

def loguj(f):
    @functools.wraps(f)
    def wrapper(*args, **kwargs):
        print("wywołuję", f.__name__)
        wynik = f(*args, **kwargs)
        return wynik
    return wrapper
```

Trzy rzeczy, o których łatwo zapomnieć:
1. `*args, **kwargs`: wrapper musi przyjąć i przekazać dalej dowolne argumenty, bo nie wie, jaką funkcję ozdabia.
2. `return`: wrapper musi **zwrócić wynik** oryginalnej funkcji. Bez tego ozdobiona funkcja zawsze zwraca `None`.
3. `@functools.wraps(f)`: kopiuje na wrapper nazwę, docstring i inne metadane oryginału. Bez tego
   `f.__name__` to `"wrapper"`, co psuje logi, tracebacki i dokumentację. `wraps` ustawia też atrybut
   `__wrapped__`, przez który można dostać się do oryginału.

:::find_bug{id=wrapper-bez-return}
question: "Kod wypisuje `None` zamiast `5`. W której linii jest błąd?"
code: |
  def loguj(f):
      def wrapper(*args, **kwargs):
          print("wywoluje", f.__name__)
          f(*args, **kwargs)
      return wrapper

  @loguj
  def dodaj(a, b):
      return a + b

  print(dodaj(2, 3))
bug_lines: [4]
fix: "Zwróć wynik: `return f(*args, **kwargs)`."
why: "Wrapper wywołuje oryginalną funkcję, ale gubi jej wynik. Funkcja bez `return` zwraca `None`, więc program wypisuje `wywoluje dodaj`, a potem `None`."
:::

:::code_output{id=wraps-nazwa}
code: |
  import functools
  def bez(f):
      def wrapper(*args, **kwargs):
          return f(*args, **kwargs)
      return wrapper
  def z(f):
      @functools.wraps(f)
      def wrapper(*args, **kwargs):
          return f(*args, **kwargs)
      return wrapper

  @bez
  def a(): pass
  @z
  def b(): pass
  print(a.__name__, b.__name__)
answer: "wrapper b"
distractors: ["a b", "wrapper wrapper", "bez z"]
why: "Po dekoracji nazwa `a` wskazuje na funkcję `wrapper`, więc jej `__name__` to „wrapper”. `functools.wraps(f)` kopiuje metadane oryginału na wrapper, dlatego `b.__name__` to nadal „b”."
:::

## Dekorator z parametrami

`@ponawiaj(proby=3)` wygląda jak dekorator z argumentami, ale reguła się nie zmienia: Python najpierw oblicza
wyrażenie po małpie, a wynik stosuje jako dekorator. Czyli `ponawiaj(proby=3)` musi **zwrócić dekorator**.
Stąd trzy poziomy funkcji:

```python
def powtorz(n):                    # 1. przyjmuje parametry
    def dekorator(f):              # 2. przyjmuje funkcję
        @functools.wraps(f)
        def wrapper(*args, **kwargs):   # 3. działa przy wywołaniu
            for _ in range(n):
                wynik = f(*args, **kwargs)
            return wynik
        return wrapper
    return dekorator

@powtorz(3)
def ping(): ...
# ping = powtorz(3)(ping)
```

Typowa pomyłka: napisać `@powtorz` bez nawiasów. Wtedy funkcja `ping` trafia jako `n`, a nazwa `ping` zaczyna
wskazywać na wewnętrzny `dekorator`. Błąd wychodzi dopiero przy wywołaniu i wygląda dziwnie.

**Kilka dekoratorów naraz** stosuje się od dołu do góry: najbliższy funkcji działa pierwszy.

```python
@a
@b
def f(): ...
# f = a(b(f))
```

Przy wywołaniu kolejność jest więc odwrotna: najpierw rusza kod wrappera z `a` (zewnętrznego), on woła wrapper
z `b`, a ten oryginalną funkcję.

:::code_output{id=stos-dekoratorow}
code: |
  def pogrub(f):
      return lambda: "<b>" + f() + "</b>"

  def kursywa(f):
      return lambda: "<i>" + f() + "</i>"

  @pogrub
  @kursywa
  def tekst():
      return "hej"

  print(tekst())
answer: "<b><i>hej</i></b>"
distractors: ["<i><b>hej</b></i>", "<b>hej</b>", "<b><i>hej</b></i>"]
why: "`tekst = pogrub(kursywa(tekst))`. Dekorator bliżej funkcji (`kursywa`) owija ją pierwszy, więc jest w środku. `pogrub` owija wynik i jest na zewnątrz."
:::

:::find_bug{id=dekorator-bez-nawiasow}
question: "Kod miał wypisać `[2, 2, 2]`, a wypisuje opis obiektu funkcji, coś w rodzaju `<function powtorz.<locals>.dekorator.<locals>.wrapper at 0x...>`. W której linii jest błąd?"
code: |
  def powtorz(n=3):
      def dekorator(f):
          def wrapper(*args):
              return [f(*args) for _ in range(n)]
          return wrapper
      return dekorator

  @powtorz
  def podwoj(x):
      return x * 2

  print(podwoj(1))
bug_lines: [8]
fix: "Dodaj nawiasy: `@powtorz()` albo `@powtorz(3)`."
why: "Bez nawiasów Python wykonuje `podwoj = powtorz(podwoj)`: funkcja trafia jako `n`, a nazwa `podwoj` wskazuje teraz na `dekorator`. Wywołanie `podwoj(1)` to `dekorator(1)`, które zwraca `wrapper`, i właśnie ten obiekt funkcji jest wypisywany."
:::

## Dekoratory ze stanem i gotowe dekoratory

Wrapper jest domknięciem, więc dekorator może trzymać **stan** między wywołaniami: licznik, cache, czas
ostatniego wywołania. Stan żyje w zmiennej funkcji dekorującej (z `nonlocal`) albo w atrybucie wrappera.
Każda ozdobiona funkcja ma własny stan, bo dla każdej dekorator wykonuje się osobno.

Najważniejszy gotowy dekorator ze stanem to `functools.lru_cache`, czyli **memoizacja**: zapamiętuje wyniki
dla danych argumentów.

```python
from functools import lru_cache

@lru_cache(maxsize=1024)
def kurs_waluty(kod: str) -> float: ...
```

Co trzeba o nim wiedzieć:
- Domyślnie `maxsize=128`. Po przekroczeniu wyrzucany jest wpis najdawniej używany (LRU). `maxsize=None`
  oznacza brak limitu, a `functools.cache` (od Pythona 3.9) to skrót dla `lru_cache(maxsize=None)`.
- Argumenty są kluczem słownika, więc muszą być **hashowalne**. Lista jako argument to `TypeError`.
- Nadaje się tylko do funkcji **czystych**: ten sam argument zawsze daje ten sam wynik, bez efektów ubocznych.
  Cache nie wie, że dane w bazie się zmieniły (nie ma wygasania po czasie).
- `f.cache_info()` pokazuje trafienia i pudła, `f.cache_clear()` czyści cache.
- Na metodzie instancji cache trzyma referencję do `self`, więc obiekt nie zostanie zwolniony, dopóki wpis
  jest w cache. To znane źródło wycieków pamięci.

Inne dekoratory, które już znasz: `@property`, `@classmethod`, `@staticmethod`, `@dataclass`,
`@contextmanager`, `@functools.total_ordering`.

:::code_output{id=lru-cache-licznik}
code: |
  from functools import lru_cache

  wywolania = 0

  @lru_cache(maxsize=None)
  def kwadrat(x):
      global wywolania
      wywolania += 1
      return x * x

  kwadrat(4), kwadrat(4), kwadrat(5), kwadrat(4)
  info = kwadrat.cache_info()
  print(wywolania, info.hits, info.misses)
answer: "2 2 2"
distractors: ["4 0 4", "2 1 2", "1 3 1"]
why: "Ciało funkcji wykonało się tylko dla dwóch różnych argumentów (4 i 5): to dwa pudła (misses). Pozostałe dwa wywołania z argumentem 4 zostały obsłużone z cache: to dwa trafienia (hits)."
:::

:::code_output{id=lru-cache-lista}
code: |
  from functools import lru_cache

  @lru_cache
  def suma(liczby):
      return sum(liczby)

  print(suma((1, 2)))
  try:
      print(suma([1, 2]))
  except TypeError:
      print("TypeError")
answer: |
  3
  TypeError
distractors:
  - "3\n3"
  - "TypeError"
  - "TypeError\nTypeError"
why: "`lru_cache` używa argumentów jako klucza słownika. Krotka jest hashowalna, lista nie, więc drugie wywołanie kończy się `TypeError: unhashable type: 'list'` jeszcze przed uruchomieniem funkcji."
:::

:::code_output{id=stan-w-dekoratorze}
code: |
  def licz(f):
      def wrapper(*args):
          wrapper.ile += 1
          return f(*args)
      wrapper.ile = 0
      return wrapper

  @licz
  def a(): pass
  @licz
  def b(): pass

  a(), a(), b()
  print(a.ile, b.ile)
answer: "2 1"
distractors: ["3 3", "2 2", "0 0"]
why: "Dekorator `licz` wykonał się dwa razy, raz dla `a` i raz dla `b`, i za każdym razem utworzył nowy wrapper z własnym atrybutem `ile`. Liczniki są niezależne."
:::

## Sprawdź się

:::quiz_single{id=rozwin-malpe}
question: "Czemu równoważny jest ten kod?"
code: |
  @cache(ttl=60)
  @loguj
  def pobierz(url): ...
options:
  - {text: "`pobierz = cache(ttl=60)(loguj(pobierz))`", correct: true}
  - {text: "`pobierz = loguj(cache(ttl=60)(pobierz))`", correct: false, why: "Kolejność jest odwrotna: dekorator położony najbliżej funkcji (`loguj`) jest stosowany pierwszy."}
  - {text: "`pobierz = cache(loguj(pobierz), ttl=60)`", correct: false, why: "Najpierw obliczane jest wyrażenie `cache(ttl=60)`. Jego wynik, czyli właściwy dekorator, dostaje funkcję jako jedyny argument."}
  - {text: "`pobierz = cache(ttl=60); pobierz = loguj(pobierz)`", correct: false, why: "Wtedy oryginalna funkcja w ogóle nie byłaby użyta."}
explanation: "Dekoratory stosuje się od dołu do góry, a dekorator z parametrami to wywołanie, które zwraca właściwy dekorator."
:::

:::quiz_multi{id=lru-cache-kiedy}
question: "Dla których funkcji `@lru_cache` jest bezpiecznym wyborem?"
options:
  - {text: "`fib(n)`: rekurencyjny ciąg Fibonacciego", correct: true, why: "Funkcja czysta z hashowalnym argumentem. Cache zmienia tu złożoność z wykładniczej na liniową."}
  - {text: "`czy_pierwsza(n)`: kosztowny test pierwszości", correct: true, why: "Wynik zależy tylko od argumentu i nigdy się nie zmienia."}
  - {text: "`saldo_konta(id)`: odczyt z bazy danych", correct: false, why: "Saldo się zmienia, a cache zwracałby stary wynik w nieskończoność. Tu potrzebny jest cache z wygasaniem i unieważnianiem."}
  - {text: "`wyslij_email(adres)`: wysyłka wiadomości", correct: false, why: "Funkcja ma efekt uboczny. Z cache drugi e-mail na ten sam adres nigdy by nie wyszedł."}
  - {text: "`srednia(lista_pomiarow)`: argument jest listą", correct: false, why: "Lista nie jest hashowalna, wywołanie skończy się `TypeError`."}
:::

:::order{id=dekorator-parametry-kolejnosc}
question: "Ułóż w kolejności, co się dzieje dla kodu `@powtorz(3)` nad `def ping()` i późniejszego `ping()`."
steps:
  - "Wywołanie `powtorz(3)` zwraca funkcję `dekorator`"
  - "Python tworzy obiekt funkcji `ping` z instrukcji `def`"
  - "Wywołanie `dekorator(ping)` zwraca `wrapper`, który zostaje przypisany do nazwy `ping`"
  - "Wywołanie `ping()` uruchamia `wrapper`"
  - "`wrapper` woła oryginalną funkcję zapamiętaną w domknięciu"
explanation: "Wyrażenie po małpie jest obliczane najpierw, przed utworzeniem funkcji. Pierwsze trzy kroki dzieją się raz, przy definicji. Dwa ostatnie przy każdym wywołaniu."
:::

:::cloze{id=wraps-luka}
text: "Żeby ozdobiona funkcja zachowała swoją nazwę i docstring, wrapper ozdabia się dekoratorem functools.{{c1::wraps}}. Zapamiętywanie wyników funkcji dla danych argumentów to {{c2::memoizacja}}."
accept: {c1: ["wraps(f)", "@wraps"], c2: ["memoization", "memoizacją", "cache", "cachowanie"]}
explanation: "`functools.wraps(f)` kopiuje m.in. `__name__`, `__doc__` i ustawia `__wrapped__`. Memoizację daje `functools.lru_cache` albo `functools.cache`."
:::

:::flashcard{id=fiszka-szablon-dekoratora}
front: "Wyrecytuj szablon dekoratora bez parametrów (4 elementy, o których nie wolno zapomnieć)."
back: "1) funkcja `dekorator(f)` zwraca `wrapper`; 2) `wrapper(*args, **kwargs)` przyjmuje dowolne argumenty; 3) `wrapper` zwraca `f(*args, **kwargs)`, czyli nie gubi wyniku; 4) nad wrapperem stoi `@functools.wraps(f)`. Dekorator z parametrami to jeszcze jedna funkcja na zewnątrz, która zwraca ten dekorator."
:::

## Praktyka

Zadanie robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.
Ponawianie z rosnącą przerwą (retry with exponential backoff) to wzorzec, którego używa każdy klient sieciowy.

:::task{ref=tasks/t1-ponawiaj}
:::

## Do zeszytu

- Na co dokładnie Python zamienia zapis `@d` nad funkcją? A `@d(x)`?
- Kiedy wykonuje się kod dekoratora, a kiedy kod wrappera?
- Po co `functools.wraps`?
- Jakie warunki musi spełniać funkcja, żeby `lru_cache` był bezpieczny?

### Po angielsku (2 min, na głos)

Wyjaśnij, jak działa dekorator z parametrami. Zwroty: *"A decorator is a function that takes a function and
returns a new one"*, *"The wrapper closes over the original function"*, *"Decorators are applied bottom-up"*,
*"lru_cache memoizes results, so the arguments must be hashable"*.
