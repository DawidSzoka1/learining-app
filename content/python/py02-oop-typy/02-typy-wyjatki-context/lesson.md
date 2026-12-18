---
id: py02-oop-typy.l02
title: "Type hints, protokoły, wyjątki i context managery"
estimated_minutes: 45
objectives:
  - "Czytam i piszę adnotacje typów i wiem, że Python nie sprawdza ich w czasie działania"
  - "Odróżniam klasę abstrakcyjną (ABC) od protokołu (`typing.Protocol`)"
  - "Znam kolejność `try` / `except` / `else` / `finally` i łapię wyjątki możliwie wąsko"
  - "Piszę context manager jako klasę i jako generator z `@contextmanager`"
sources:
  - title: "Dokumentacja Pythona: typing"
    url: "https://docs.python.org/3/library/typing.html"
    kind: docs
  - title: "Dokumentacja Pythona: Tutorial, Errors and Exceptions"
    url: "https://docs.python.org/3/tutorial/errors.html"
    kind: docs
  - title: "Dokumentacja Pythona: Built-in Exceptions (hierarchia wyjątków)"
    url: "https://docs.python.org/3/library/exceptions.html"
    kind: docs
  - title: "Dokumentacja Pythona: contextlib"
    url: "https://docs.python.org/3/library/contextlib.html"
    kind: docs
---

**Cel lekcji:** pisać kod, który jasno mówi, czego oczekuje (typy), jasno zgłasza problemy (wyjątki) i zawsze
po sobie sprząta (context managery).

## Type hints: dokumentacja, którą sprawdza narzędzie

Adnotacje typów (type hints) opisują, jakich typów spodziewa się funkcja:

```python
def srednia(liczby: list[float]) -> float: ...
def znajdz(login: str) -> Uzytkownik | None: ...
def zastosuj(f: Callable[[int], str], x: int) -> str: ...
```

Najważniejszy fakt: **interpreter ich nie sprawdza.** W czasie działania adnotacje są tylko metadanymi.
Sprawdza je osobne narzędzie, czyli **statyczny analizator typów** (type checker), np. mypy albo pyright,
uruchamiany w edytorze i w CI. Wyjątkiem są biblioteki, które same czytają adnotacje w czasie działania,
np. pydantic, FastAPI i `dataclasses`.

Składnia, którą trzeba znać:
- `list[int]`, `dict[str, int]`, `tuple[int, str]`, `set[str]`: typy wbudowane z parametrami (od Pythona 3.9),
- `int | None`: „`int` albo `None`” (od Pythona 3.10; starszy zapis to `Optional[int]`),
- `Any`: wyłącza sprawdzanie, używaj oszczędnie,
- `Callable[[int, str], bool]`: funkcja przyjmująca `int` i `str`, zwracająca `bool`,
- `Iterable[T]`, `Sequence[T]`, `Mapping[K, V]` z `collections.abc`: w parametrach przyjmuj typ możliwie
  ogólny (wystarczy Ci iteracja? pisz `Iterable[int]`, nie `list[int]`).

Po co: analizator łapie literówki w nazwach atrybutów, zapomniane `None`, pomylone argumenty. Edytor lepiej
podpowiada. W dużych firmach kod Pythona bez typów zwykle nie przejdzie code review.

:::code_output{id=typy-nie-sa-sprawdzane}
code: |
  def podwoj(x: int) -> int:
      return x * 2

  print(podwoj("ab"), podwoj([1]))
answer: "abab [1, 1]"
distractors: ["TypeError", "4 2", "abab TypeError"]
why: "Adnotacje nie są sprawdzane w czasie działania. Funkcja dostaje napis i listę, a `*` działa dla obu. Niezgodność typu argumentu zgłosiłby dopiero type checker (mypy albo pyright), jeszcze przed uruchomieniem programu."
:::

:::quiz_single{id=optional-znaczenie}
question: "Co oznacza adnotacja parametru `limit: int | None` (dawniej `Optional[int]`)?"
options:
  - {text: "Wartością może być liczba całkowita albo `None`", correct: true}
  - {text: "Parametr jest opcjonalny i można go pominąć przy wywołaniu", correct: false, why: "O tym decyduje wartość domyślna (`limit: int | None = None`), a nie adnotacja. Sama adnotacja mówi tylko o dozwolonych typach."}
  - {text: "Python rzuci `TypeError`, gdy przekażesz coś innego niż `int` lub `None`", correct: false, why: "Interpreter nie sprawdza adnotacji. Zrobi to dopiero type checker."}
  - {text: "Wartość zostanie automatycznie zamieniona na `int`", correct: false, why: "Adnotacje niczego nie konwertują. Konwersję robią biblioteki takie jak pydantic, ale to ich funkcja, nie języka."}
explanation: "`X | None` opisuje typ wartości. Type checker wymusi potem sprawdzenie `if limit is None` przed użyciem jej jak liczby."
:::

## Kacze typowanie, ABC i protokoły

Python tradycyjnie stosuje **kacze typowanie** (duck typing): nie pytasz, jakiej klasy jest obiekt, tylko
używasz metod, których potrzebujesz. „Jeśli chodzi jak kaczka i kwacze jak kaczka, to jest kaczką”.

Gdy chcesz ten kontrakt zapisać wprost, masz dwa narzędzia:

**Klasa abstrakcyjna** (`abc.ABC` z `@abstractmethod`): typowanie **nominalne**. Klasa musi jawnie dziedziczyć
po bazie. Nie da się utworzyć instancji, dopóki wszystkie metody abstrakcyjne nie są zaimplementowane: Python
zgłosi `TypeError` przy próbie utworzenia obiektu. Dobre, gdy masz własną hierarchię i wspólny kod w bazie.

**Protokół** (`typing.Protocol`): typowanie **strukturalne**, czyli kacze typowanie sprawdzane statycznie.
Klasa nie musi po niczym dziedziczyć. Wystarczy, że ma metody o pasujących sygnaturach, a type checker uzna ją
za zgodną. Dobre, gdy opisujesz, czego potrzebuje Twoja funkcja od cudzych obiektów.

```python
from typing import Protocol

class Zamykalny(Protocol):
    def close(self) -> None: ...

def posprzataj(zasoby: list[Zamykalny]) -> None:
    for z in zasoby:
        z.close()          # pasuje plik, gniazdo, połączenie z bazą
```

Protokoły z biblioteki standardowej znasz z poprzednich lekcji: `Iterable` (ma `__iter__`), `Sized` (ma
`__len__`), `Hashable` (ma `__hash__`).

:::code_output{id=abc-instancja}
code: |
  from abc import ABC, abstractmethod

  class Magazyn(ABC):
      @abstractmethod
      def zapisz(self, k, v): ...

  class WPamieci(Magazyn):
      def __init__(self):
          self.dane = {}

  for klasa in (Magazyn, WPamieci):
      try:
          klasa()
          print("ok")
      except TypeError:
          print("TypeError")
answer: |
  TypeError
  TypeError
distractors:
  - "TypeError\nok"
  - "ok\nok"
  - "ok\nTypeError"
why: "Nie da się utworzyć instancji klasy, która ma niezaimplementowaną metodę abstrakcyjną. Dotyczy to bazy `Magazyn`, ale też `WPamieci`, bo ta nie nadpisała `zapisz`. Błąd pojawia się przy tworzeniu obiektu, nie przy definicji klasy."
:::

:::quiz_single{id=abc-czy-protocol}
question: "Piszesz funkcję `wyslij(kanal)`, która woła tylko `kanal.send(bytes)`. Ma działać z gniazdami sieciowymi, z obiektami z cudzej biblioteki i z atrapą w testach. Jak opisać typ parametru?"
options:
  - {text: "`Protocol` z metodą `send`: zgodna jest każda klasa, która ma taką metodę", correct: true}
  - {text: "Klasa abstrakcyjna `Kanal(ABC)`: wszystkie te klasy będą po niej dziedziczyć", correct: false, why: "Nie zmienisz klas z biblioteki standardowej ani z cudzej biblioteki tak, żeby dziedziczyły po Twojej bazie."}
  - {text: "`Any`, bo typów jest za dużo", correct: false, why: "`Any` wyłącza sprawdzanie: literówka `kanal.sned(...)` przejdzie bez ostrzeżenia."}
  - {text: "`socket.socket`, bo to najczęstszy przypadek", correct: false, why: "Type checker odrzuci wtedy atrapę z testów i obiekty innych klas, chociaż kod by z nimi działał."}
explanation: "Protokół opisuje wymagania funkcji wobec argumentu bez wymuszania dziedziczenia. To statycznie sprawdzane kacze typowanie."
:::

## Wyjątki: przepływ sterowania

Pełna konstrukcja ma cztery części:

```python
try:
    wynik = operacja()        # kod, który może się nie udać
except KeyError as e:         # obsługa konkretnego błędu
    ...
else:                         # tylko gdy NIE było wyjątku
    ...
finally:                      # zawsze: po sukcesie, po błędzie, nawet przy return
    ...
```

Hierarchia, którą trzeba kojarzyć:
- `BaseException` jest na szczycie. Dziedziczą po nim bezpośrednio `KeyboardInterrupt` (Ctrl+C), `SystemExit`
  (`sys.exit()`) i `Exception`.
- Po `Exception` dziedziczą zwykłe błędy: `ValueError`, `TypeError`, `KeyError` i `IndexError` (oba przez
  `LookupError`), `OSError` (m.in. `FileNotFoundError`, `PermissionError`) i Twoje własne wyjątki.

Zasady:
- Klauzule `except` są sprawdzane **od góry** i wygrywa pierwsza pasująca. Klasa bazowa łapie też wszystkie
  pochodne, więc konkretne wyjątki muszą stać **przed** ogólnymi.
- Łap **najwęższy** wyjątek, który umiesz obsłużyć. `except Exception: pass` ukrywa literówki i błędy logiki.
  Samo `except:` jest jeszcze gorsze: łapie także Ctrl+C.
- Własne wyjątki definiuj przez dziedziczenie po `Exception`: `class BrakSrodkow(Exception): ...`.
- `raise NowyBlad(...) from e` zachowuje pierwotny wyjątek jako przyczynę (`__cause__`) w tracebacku.
  Samo `raise` w bloku `except` ponownie rzuca złapany wyjątek.

W Pythonie częstszy jest styl **EAFP** (*easier to ask forgiveness than permission*): spróbuj i obsłuż wyjątek,
zamiast sprawdzać z góry (**LBYL**, *look before you leap*). Przykład: `try: d[k]` zamiast `if k in d`.

:::code_output{id=try-kolejnosc}
code: |
  def dziel(x):
      try:
          wynik = 10 // x
      except ZeroDivisionError:
          print("except", end=" ")
          return -1
      else:
          print("else", end=" ")
          return wynik
      finally:
          print("finally", end=" ")

  a = dziel(0)
  b = dziel(5)
  print(a, b)
answer: "except finally else finally -1 2"
distractors: ["except else finally -1 2", "except finally else finally finally -1 2", "except else -1 2"]
why: "Dla 0 działa `except`, a `finally` wykonuje się mimo `return`, tuż przed oddaniem wartości. Dla 5 wyjątku nie ma, więc działa `else`, a potem znów `finally`. `else` nigdy nie wykonuje się razem z `except`."
:::

:::find_bug{id=except-kolejnosc}
question: "Dla brakującego klucza funkcja ma zwrócić `None`, a dla wartości, której nie da się zamienić na liczbę, `0`. Tymczasem dla brakującego klucza zwraca `0`. Która klauzula jest w złym miejscu?"
code: |
  def port(konfig, klucz):
      try:
          return int(konfig[klucz])
      except Exception:
          return 0
      except KeyError:
          return None

  print(port({}, "port"))
bug_lines: [4]
fix: "Zamień kolejność: najpierw `except KeyError: return None`, potem `except ValueError: return 0` (wąsko, zamiast `Exception`)."
why: "`KeyError` dziedziczy po `Exception`, a klauzule są sprawdzane od góry. Pierwsza pasuje, więc `except KeyError` jest martwym kodem i funkcja wypisuje `0`. Python nie ostrzega o nieosiągalnej klauzuli."
:::

## Context managery: sprzątanie gwarantowane

Zasoby trzeba zwalniać: plik zamknąć, blokadę oddać, transakcję zakończyć. Instrukcja `with` gwarantuje, że
sprzątanie się wykona, **także gdy w środku poleci wyjątek albo `return`**.

```python
with open("dane.txt") as f:    # f = wynik __enter__()
    tekst = f.read()
# tu plik jest już zamknięty, nawet jeśli read() rzuciło wyjątek
```

Protokół ma dwie metody:
- `__enter__(self)`: uruchamiana na wejściu. To, co zwróci, trafia do zmiennej po `as`.
- `__exit__(self, typ, wartosc, traceback)`: uruchamiana **zawsze** na wyjściu. Gdy blok zakończył się
  wyjątkiem, dostaje jego typ, obiekt i traceback, a w przeciwnym razie trzy razy `None`.
  Jeśli zwróci wartość prawdziwą, wyjątek zostaje **stłumiony**. Zwykle zwraca `None`, czyli wyjątek leci dalej.

Krótsza droga to `contextlib.contextmanager`: piszesz generator z jednym `yield`. Kod przed `yield` to
`__enter__`, kod po `yield` to `__exit__`. Wyjątek z bloku `with` jest wrzucany do generatora w miejscu `yield`,
dlatego sprzątanie **musi** być w `finally`:

```python
from contextlib import contextmanager

@contextmanager
def tymczasowy_katalog(sciezka):
    stary = os.getcwd()
    os.chdir(sciezka)
    try:
        yield
    finally:
        os.chdir(stary)       # wykona się także po wyjątku
```

Przykłady z codziennej pracy: `open`, `threading.Lock`, połączenie i transakcja bazy danych
(`transaction.atomic()` w Django), `tempfile.TemporaryDirectory`, `pytest.raises`.

:::code_output{id=exit-tlumi}
code: |
  class Blok:
      def __enter__(self):
          print("enter", end=" ")
          return self
      def __exit__(self, typ, exc, tb):
          print("exit", typ.__name__, end=" ")
          return True

  with Blok():
      print("cialo", end=" ")
      raise ValueError("ups")
      print("nigdy", end=" ")
  print("po")
answer: "enter cialo exit ValueError po"
distractors: ["enter cialo exit ValueError", "enter cialo nigdy exit ValueError po", "enter cialo ValueError: ups"]
why: "Wyjątek przerywa ciało bloku (napis „nigdy” się nie pojawia) i trafia do `__exit__`. Ponieważ `__exit__` zwraca `True`, wyjątek jest stłumiony i program idzie dalej. Tłumienie wyjątków to rzadki, świadomy wybór: zwykle `__exit__` nic nie zwraca."
:::

:::find_bug{id=contextmanager-bez-finally}
question: "Po błędzie w bloku `with` połączenie zostaje na liście otwartych: kod wypisuje `['db']` zamiast `[]`. Która linia powinna być objęta konstrukcją `try`/`finally`?"
code: |
  from contextlib import contextmanager

  otwarte = []

  @contextmanager
  def polaczenie(nazwa):
      otwarte.append(nazwa)
      yield nazwa
      otwarte.remove(nazwa)

  try:
      with polaczenie("db"):
          raise RuntimeError("blad zapytania")
  except RuntimeError:
      pass
  print(otwarte)
bug_lines: [8]
fix: "Napisz `try: yield nazwa`, a `otwarte.remove(nazwa)` przenieś do bloku `finally`."
why: "Wyjątek z bloku `with` jest wrzucany do generatora w miejscu `yield`. Bez `try`/`finally` generator kończy się na tym wyjątku i linia sprzątająca nigdy się nie wykonuje. To samo dotyczy fixture z `yield` w pytest."
:::

## Sprawdź się

:::quiz_multi{id=co-lapie-exception}
question: "Które wyjątki złapie klauzula `except Exception:`?"
options:
  - {text: "`KeyError`", correct: true, why: "Dziedziczy po `LookupError`, a ten po `Exception`."}
  - {text: "`FileNotFoundError`", correct: true, why: "Dziedziczy po `OSError`, a ten po `Exception`."}
  - {text: "`KeyboardInterrupt`", correct: false, why: "Dziedziczy bezpośrednio po `BaseException`, żeby Ctrl+C nie było przypadkiem połykane."}
  - {text: "`SystemExit`", correct: false, why: "Też dziedziczy bezpośrednio po `BaseException`. Inaczej `sys.exit()` nie kończyłoby programu w kodzie z szerokim `except`."}
  - {text: "Własny `class BrakSrodkow(Exception)`", correct: true}
:::

:::order{id=with-kolejnosc}
question: "Ułóż w kolejności, co się dzieje przy `with menedzer() as x:`, gdy ciało bloku rzuca wyjątek, a `__exit__` zwraca `None`."
steps:
  - "Wywołanie `__enter__`, wynik trafia do `x`"
  - "Wykonanie ciała bloku do miejsca wyjątku"
  - "Wywołanie `__exit__` z typem, obiektem i tracebackiem wyjątku"
  - "Wyjątek leci dalej, do kodu wywołującego"
explanation: "`__exit__` wykonuje się zawsze. Ponieważ zwrócił wartość fałszywą, wyjątek nie jest stłumiony."
:::

:::true_false{id=finally-po-return}
statement: "Blok `finally` nie wykona się, jeśli w bloku `try` jest instrukcja `return`."
answer: false
why: "`finally` wykonuje się zawsze przy opuszczaniu `try`: po normalnym zakończeniu, po wyjątku, po `return`, `break` i `continue`. Przy `return` działa tuż przed oddaniem wartości."
:::

:::cloze{id=eafp-luka}
text: "Styl „spróbuj, a w razie czego obsłuż wyjątek” nazywa się {{c1::EAFP}}. Wyjątek {{c2::KeyboardInterrupt}} (Ctrl+C) nie dziedziczy po Exception, tylko bezpośrednio po {{c3::BaseException}}."
accept: {c1: ["eafp"], c2: ["keyboardinterrupt"], c3: ["baseexception"]}
explanation: "EAFP to *easier to ask forgiveness than permission*. Dzięki osobnej gałęzi hierarchii `except Exception` nie blokuje przerwania programu."
:::

:::flashcard{id=fiszka-protocol}
front: "Typowanie nominalne a strukturalne: czym różni się ABC od `typing.Protocol`?"
back: "ABC (nominalne): klasa musi jawnie dziedziczyć po bazie; brak metody abstrakcyjnej to `TypeError` przy tworzeniu obiektu. Protocol (strukturalne): wystarczy mieć pasujące metody, bez dziedziczenia; zgodność sprawdza type checker. Protocol to kacze typowanie zapisane w typach."
:::

## Praktyka

Zadania robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.

:::task{ref=tasks/t1-stoper}
:::

:::task{ref=tasks/t2-transakcja-slownika}
:::

## Do zeszytu

- Kto sprawdza adnotacje typów i kiedy?
- Kiedy `Protocol`, a kiedy klasa abstrakcyjna?
- W jakiej kolejności wykonują się `try`, `except`, `else`, `finally`? Co z `return` w środku?
- Jakie argumenty dostaje `__exit__` i co znaczy jego wartość zwracana?

### Po angielsku (2 min, na głos)

Wyjaśnij, po co jest `with`. Zwroty: *"A context manager guarantees cleanup even if an exception is raised"*,
*"Type hints are not enforced at runtime, a type checker verifies them"*, *"Catch the most specific exception
you can handle"*, *"Protocols give you static duck typing"*.
