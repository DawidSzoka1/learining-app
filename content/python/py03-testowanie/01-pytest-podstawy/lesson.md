---
id: py03-testowanie.l01
title: "pytest: asercje, fixtures i parametrize"
estimated_minutes: 40
objectives:
  - "Piszę test w układzie przygotuj, wykonaj, sprawdź i uruchamiam wybrane testy z terminala"
  - "Sprawdzam wyjątki przez `pytest.raises` i liczby zmiennoprzecinkowe przez `pytest.approx`"
  - "Przygotowuję dane i zasoby w fixtures i wiem, jak działa ich zasięg (scope) i sprzątanie po `yield`"
  - "Zamieniam kopiowane testy na jeden test z `parametrize`"
sources:
  - title: "Dokumentacja pytest: Get Started"
    url: "https://docs.pytest.org/en/stable/getting-started.html"
    kind: docs
  - title: "Dokumentacja pytest: How to use fixtures"
    url: "https://docs.pytest.org/en/stable/how-to/fixtures.html"
    kind: docs
  - title: "Dokumentacja pytest: How to parametrize fixtures and test functions"
    url: "https://docs.pytest.org/en/stable/how-to/parametrize.html"
    kind: docs
  - title: "Dokumentacja pytest: How to write and report assertions in tests"
    url: "https://docs.pytest.org/en/stable/how-to/assert.html"
    kind: docs
---

**Cel lekcji:** umieć napisać i uruchomić porządny zestaw testów w pytest. W Big Techu kod bez testów nie
przechodzi review, a na rozmowie pytanie „jak byś to przetestował?” pada prawie zawsze.

## Jak wygląda test

Test to funkcja, która uruchamia fragment kodu i sprawdza wynik instrukcją `assert`.

```python
# test_koszyk.py
from koszyk import suma

def test_suma_z_rabatem():
    ceny = [10, 20]                 # przygotuj (arrange)
    wynik = suma(ceny, rabat=0.5)   # wykonaj (act)
    assert wynik == 15              # sprawdź (assert)
```

Ten układ nazywa się **AAA** (arrange, act, assert). Jeden test sprawdza jedno zachowanie, a jego nazwa mówi
jakie: `test_suma_z_rabatem`, nie `test_1`.

Jak pytest znajduje testy (domyślne reguły):
- pliki o nazwach `test_*.py` albo `*_test.py`,
- w nich funkcje o nazwach zaczynających się od `test`,
- oraz metody `test...` w klasach o nazwach zaczynających się od `Test` (bez metody `__init__`).

Zwykły `assert` wystarcza, bo pytest przepisuje go tak, żeby przy porażce pokazać wartości obu stron
porównania. Test kończy się na **pierwszej** nieudanej asercji: kolejne linie tego testu już się nie wykonają.
Pozostałe testy uruchamiają się normalnie.

Uwaga na dwie pułapki, przez które test **zawsze przechodzi**:
- porównanie bez słowa `assert` (`wynik == 15`) niczego nie sprawdza,
- `assert (warunek, "komunikat")` sprawdza krotkę, a niepusta krotka jest zawsze prawdziwa. Komunikat pisze
  się po przecinku bez nawiasów: `assert warunek, "komunikat"`.

:::code_output{id=assert-krotka}
code: |
  try:
      assert (1 == 2, "liczby sa rozne")
      print("przeszlo")
  except AssertionError:
      print("AssertionError")
answer: "przeszlo"
distractors: ["AssertionError", "AssertionError: liczby sa rozne", "False"]
why: "W nawiasie jest dwuelementowa krotka `(False, \"liczby sa rozne\")`. Niepusta krotka jest prawdziwa, więc asercja przechodzi. Python wypisuje przy tym tylko ostrzeżenie `SyntaxWarning: assertion is always true`."
:::

:::find_bug{id=porownanie-bez-assert}
question: "Funkcja `dodaj` jest ewidentnie zepsuta, a pytest pokazuje, że test przeszedł. W której linii jest błąd testu?"
code: |
  def dodaj(a, b):
      return a - b

  def test_dodaj():
      wynik = dodaj(2, 3)
      wynik == 5
bug_lines: [6]
fix: "Dopisz słowo kluczowe: `assert wynik == 5`."
why: "Linia 6 oblicza `-1 == 5`, dostaje `False` i wyrzuca tę wartość. Bez `assert` nic nie zgłasza błędu, więc test przechodzi niezależnie od tego, co zwraca `dodaj`. Po poprawce test słusznie oblewa i wskazuje błąd w linii 2."
:::

## Wyjątki i liczby zmiennoprzecinkowe

**Wyjątki.** Jeśli funkcja ma zgłosić błąd, sprawdź to wprost:

```python
import pytest

def test_ujemny_rabat():
    with pytest.raises(ValueError, match="rabat"):
        suma([10], rabat=-1)
```

Test przechodzi tylko wtedy, gdy blok rzuci `ValueError` (albo wyjątek klasy pochodnej). Parametr `match` to
wyrażenie regularne dopasowywane do komunikatu wyjątku. W bloku `with pytest.raises` umieszczaj **tylko jedną
linię**, tę, która ma rzucić wyjątek. Wszystko po niej w tym bloku już się nie wykona.

**Liczby zmiennoprzecinkowe.** `0.1 + 0.2` w arytmetyce binarnej nie daje dokładnie `0.3`. Dlatego wyników
typu `float` nie porównuje się przez gołe `==`:

```python
assert suma([0.1, 0.2]) == pytest.approx(0.3)
```

`pytest.approx` porównuje z tolerancją (domyślnie względną `1e-6`). Poza testami to samo robi `math.isclose`.

:::code_output{id=float-rowne}
code: |
  import math
  x = 0.1 + 0.2
  print(x == 0.3, math.isclose(x, 0.3), x)
answer: "False True 0.30000000000000004"
distractors: ["True True 0.3", "False False 0.30000000000000004", "False True 0.3"]
why: "Ułamków 0.1 i 0.2 nie da się zapisać dokładnie w systemie dwójkowym, więc suma różni się od 0.3 na siedemnastym miejscu. Porównanie z tolerancją (`math.isclose`, w testach `pytest.approx`) daje `True`."
:::

:::find_bug{id=raises-za-duzo}
question: "Ten test przechodzi, chociaż asercja w linii 11 jest fałszywa (`wyplac(100, 50)` zwraca 50, nie 999). Która linia nigdy się nie wykonuje?"
code: |
  import pytest

  def wyplac(saldo, kwota):
      if kwota > saldo:
          raise ValueError("brak srodkow")
      return saldo - kwota

  def test_brak_srodkow():
      with pytest.raises(ValueError):
          wyplac(100, 500)
          assert wyplac(100, 50) == 999
bug_lines: [11]
fix: "Wyjmij asercję z bloku `with` (cofnij wcięcie) albo przenieś ją do osobnego testu. W bloku `pytest.raises` zostaw tylko wywołanie, które ma rzucić wyjątek."
why: "Linia 10 rzuca `ValueError`, co natychmiast kończy blok `with`. `pytest.raises` uznaje to za sukces, a linia 11 jest martwym kodem. Test przechodzi i niczego nie sprawdza w kwestii poprawnej wypłaty."
:::

## Fixtures: przygotowanie i sprzątanie

Testy często potrzebują tego samego przygotowania: obiektu, pliku, połączenia z bazą. W pytest robi to
**fixture**: funkcja z dekoratorem `@pytest.fixture`. Test prosi o nią, wpisując **jej nazwę jako parametr**.
To prosta forma wstrzykiwania zależności (dependency injection).

```python
@pytest.fixture
def baza():
    polaczenie = sqlite3.connect(":memory:")   # przygotowanie
    polaczenie.execute("CREATE TABLE t (x)")
    yield polaczenie                           # to dostaje test
    polaczenie.close()                         # sprzątanie, także gdy test obleje

def test_wstawianie(baza):
    baza.execute("INSERT INTO t VALUES (1)")
    assert baza.execute("SELECT count(*) FROM t").fetchone() == (1,)
```

Najważniejsze fakty:
- Kod przed `yield` to przygotowanie (setup), kod po `yield` to sprzątanie (teardown).
- **Zasięg** (scope) mówi, jak często fixture jest tworzona. Domyślny to `function`: **nowa dla każdego testu**,
  co daje izolację. Pozostałe: `class`, `module`, `package`, `session` (raz na całe uruchomienie). Szerszy
  zasięg ma sens dla drogich zasobów, ale wtedy testy dzielą stan i mogą na siebie wpływać.
- Fixture może prosić o inne fixtures, tak samo: przez parametry.
- Fixtures wspólne dla wielu plików umieszcza się w pliku `conftest.py`. Pytest wczytuje go sam, bez importu.
- Wbudowane, które warto znać: `tmp_path` (pusty katalog tymczasowy jako `pathlib.Path`), `monkeypatch`
  (tymczasowa podmiana atrybutów i zmiennych środowiskowych), `capsys` (przechwycone wyjście `print`).

Zasada nadrzędna: **testy muszą być niezależne**. Każdy ma przejść uruchomiony sam i w dowolnej kolejności.

:::quiz_single{id=test-zalezy-od-kolejnosci}
question: "`test_pusta` przechodzi uruchomiony sam, a oblewa, gdy uruchomisz cały plik. Dlaczego?"
code: |
  BAZA = []

  def test_dodaj():
      BAZA.append("ala")
      assert len(BAZA) == 1

  def test_pusta():
      assert BAZA == []
options:
  - {text: "Oba testy dzielą jedną listę na poziomie modułu, a `test_dodaj` zostawia w niej element", correct: true}
  - {text: "pytest uruchamia testy równolegle i dochodzi do wyścigu", correct: false, why: "Domyślnie pytest uruchamia testy po kolei, w jednym procesie, w kolejności z pliku."}
  - {text: "pytest importuje moduł osobno dla każdego testu, więc lista jest tworzona dwa razy", correct: false, why: "Moduł jest importowany raz. Gdyby był importowany dla każdego testu, lista byłaby za każdym razem pusta i test by przechodził."}
  - {text: "`assert BAZA == []` porównuje tożsamość, a to dwa różne obiekty listy", correct: false, why: "`==` porównuje wartości. Problemem jest zawartość listy, nie tożsamość."}
explanation: "Współdzielony stan mutowalny psuje izolację testów. Naprawa: fixture o zasięgu `function`, która tworzy świeżą listę dla każdego testu."
:::

:::order{id=fixture-yield-kolejnosc}
question: "Dwa testy używają fixture `baza` o domyślnym zasięgu, napisanej z `yield`. Ułóż zdarzenia w kolejności."
steps:
  - "Kod fixture przed `yield` (pierwsze przygotowanie)"
  - "Ciało pierwszego testu"
  - "Kod fixture po `yield` (pierwsze sprzątanie)"
  - "Kod fixture przed `yield` (drugie przygotowanie)"
  - "Ciało drugiego testu"
  - "Kod fixture po `yield` (drugie sprzątanie)"
explanation: "Zasięg `function` oznacza osobne przygotowanie i sprzątanie dla każdego testu. Przy `scope=\"module\"` przygotowanie byłoby jedno, przed pierwszym testem, a sprzątanie jedno, po ostatnim teście z pliku."
:::

## Parametrize: jeden test, wiele przypadków

Gdy ten sam test ma sprawdzić wiele zestawów danych, nie kopiuj go. Użyj `parametrize`:

```python
@pytest.mark.parametrize(
    "ceny, rabat, oczekiwane",
    [
        ([10, 20], 0.0, 30),
        ([10, 20], 0.5, 15),
        ([], 0.0, 0),
    ],
)
def test_suma(ceny, rabat, oczekiwane):
    assert suma(ceny, rabat) == pytest.approx(oczekiwane)
```

Każdy zestaw to **osobny test** w raporcie: jeden może oblać, a pozostałe przejść, i od razu widać który.
Zwykła pętla `for` w teście zatrzymałaby się na pierwszym błędzie i ukryła resztę.

Przydatne szczegóły:
- pojedynczy przypadek można nazwać i oznaczyć: `pytest.param([], 0.0, 0, id="pusty")`,
- dwa dekoratory `parametrize` na jednym teście dają **wszystkie kombinacje** (iloczyn kartezjański),
- znaczniki (markers) sterują uruchamianiem: `@pytest.mark.skip(reason=...)` pomija test,
  `@pytest.mark.skipif(warunek, reason=...)` pomija warunkowo, `@pytest.mark.xfail` oznacza test, o którym
  wiadomo, że na razie obleje.

:::quiz_single{id=parametrize-ile-testow}
question: "Ile testów pojawi się w raporcie pytest dla tego kodu?"
code: |
  @pytest.mark.parametrize("a", [1, 2, 3])
  @pytest.mark.parametrize("b", ["x", "y"])
  def test_p(a, b):
      assert str(a) != b
options:
  - {text: "6", correct: true}
  - {text: "5", correct: false, why: "Wartości nie są dodawane (3 + 2), tylko łączone w każdy z każdym."}
  - {text: "3", correct: false, why: "Wartości nie są parowane pozycyjnie. Do parowania służy jeden dekorator z krotkami `(a, b)`."}
  - {text: "1", correct: false, why: "`parametrize` tworzy osobny test dla każdego zestawu argumentów."}
explanation: "Dwa ułożone w stos dekoratory `parametrize` dają iloczyn kartezjański: 3 wartości `a` razy 2 wartości `b`."
:::

## Ćwiczenia w terminalu (na komputerze)

Potrzebujesz pytest: `python -m pip install pytest` (najlepiej w wirtualnym środowisku).

Utwórz plik `koszyk.py`:

```python
def suma(ceny, rabat=0.0):
    if not 0 <= rabat <= 1:
        raise ValueError("rabat musi być w zakresie 0-1")
    return round(sum(ceny) * (1 - rabat), 2)
```

i plik `test_koszyk.py`:

```python
import pytest
from koszyk import suma

def test_pusty_koszyk():
    assert suma([]) == 0

@pytest.mark.parametrize(
    "ceny, rabat, oczekiwane",
    [([10, 20], 0.0, 30), ([10, 20], 0.5, 15), ([0.1, 0.2], 0.0, 0.3)],
)
def test_suma(ceny, rabat, oczekiwane):
    assert suma(ceny, rabat) == pytest.approx(oczekiwane)

def test_zly_rabat():
    with pytest.raises(ValueError, match="rabat"):
        suma([10], rabat=2)

@pytest.fixture
def plik_cen(tmp_path):
    sciezka = tmp_path / "ceny.txt"
    sciezka.write_text("10\n20\n")
    return sciezka

def test_ceny_z_pliku(plik_cen):
    ceny = [float(x) for x in plik_cen.read_text().split()]
    assert suma(ceny) == 30
```

```bash
python -m pytest -q
```
Powinno się pokazać `6 passed`: sześć testów, bo `test_suma` liczy się trzy razy.

```bash
python -m pytest -v
```
Każdy test w osobnej linii, a przypadki z `parametrize` z identyfikatorem w nawiasie kwadratowym, np.
`test_suma[ceny1-0.5-15]`.

```bash
python -m pytest -q -k "rabat or pusty"
```
Uruchamia tylko testy, których nazwa pasuje do wyrażenia: `2 passed, 4 deselected`.

```bash
python -m pytest -q "test_koszyk.py::test_pusty_koszyk"
```
Jeden konkretny test: `1 passed`.

Teraz zepsuj kod: w `koszyk.py` zamień `(1 - rabat)` na `rabat` i uruchom:

```bash
python -m pytest -q
python -m pytest -q -x
python -m pytest -q --lf
```
Pierwsza komenda pokazuje `3 failed, 3 passed` i dla każdej porażki wartości z obu stron asercji. Druga
zatrzymuje się na pierwszej porażce (`-x`). Trzecia uruchamia tylko testy, które ostatnio oblały
(`--lf`, czyli last failed). Na koniec cofnij zmianę w `koszyk.py`.

## Sprawdź się

:::quiz_multi{id=co-znajdzie-pytest}
question: "Które z tych rzeczy pytest uzna za testy przy domyślnej konfiguracji?"
options:
  - {text: "Funkcję `test_logowanie` w pliku `test_auth.py`", correct: true}
  - {text: "Funkcję `test_logowanie` w pliku `auth_test.py`", correct: true, why: "Wzorzec `*_test.py` też jest domyślnie zbierany."}
  - {text: "Funkcję `test_logowanie` w pliku `sprawdz_auth.py`", correct: false, why: "Nazwa pliku nie pasuje ani do `test_*.py`, ani do `*_test.py`, więc pytest w ogóle go nie otworzy (chyba że podasz ten plik jawnie w komendzie)."}
  - {text: "Funkcję `sprawdz_logowanie` w pliku `test_auth.py`", correct: false, why: "Plik zostanie wczytany, ale nazwa funkcji nie zaczyna się od `test`."}
  - {text: "Metodę `test_wylogowanie` w klasie `TestSesja` w pliku `test_auth.py`", correct: true}
:::

:::match{id=flagi-pytest}
question: "Dopasuj opcję pytest do jej działania."
pairs:
  - {left: "`-x`", right: "Zatrzymaj się po pierwszym nieudanym teście"}
  - {left: "`-k \"wyrazenie\"`", right: "Uruchom tylko testy o pasujących nazwach"}
  - {left: "`--lf`", right: "Uruchom tylko testy, które oblały ostatnim razem"}
  - {left: "`-v`", right: "Pokaż każdy test w osobnej linii"}
  - {left: "`-q`", right: "Skrócony raport"}
explanation: "Najczęstsza pętla pracy przy naprawianiu błędu: `pytest -x --lf`, czyli tylko ostatnio oblane, stop na pierwszym."
:::

:::true_false{id=fixture-domyslny-zasieg}
statement: "Fixture bez podanego `scope` jest tworzona raz i dzielona przez wszystkie testy w pliku."
answer: false
why: "Domyślny zasięg to `function`: fixture jest tworzona od nowa dla każdego testu, który o nią prosi. Jedną instancję na plik daje dopiero `scope=\"module\"`."
:::

:::cloze{id=fixtures-luka}
text: "Test prosi o fixture, wpisując jej nazwę jako {{c1::parametr}} funkcji testowej. Fixtures wspólne dla wielu plików umieszcza się w pliku {{c2::conftest.py}}. Wbudowana fixture dająca pusty katalog tymczasowy to {{c3::tmp_path}}."
accept: {c1: ["argument", "parametr funkcji"], c2: ["conftest"], c3: ["tmp_path()", "tmpdir"]}
explanation: "Pytest dopasowuje parametry testu do fixtures po nazwie. `conftest.py` jest wczytywany automatycznie dla katalogu, w którym leży, i dla podkatalogów."
:::

:::flashcard{id=fiszka-aaa}
front: "Co oznacza AAA w testach i dlaczego jeden test powinien sprawdzać jedno zachowanie?"
back: "Arrange (przygotuj dane), Act (wykonaj jedną operację), Assert (sprawdź wynik). Jedno zachowanie na test, bo wtedy nazwa oblanego testu od razu mówi, co się zepsuło, a pierwsza nieudana asercja nie zasłania kolejnych sprawdzeń."
:::

## Praktyka

Zadanie robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.
Tym razem to Ty piszesz testy, a zestaw testów zadania sprawdza, czy Twoje testy łapią błędne implementacje.

:::task{ref=tasks/t1-zabij-mutanty}
:::

## Do zeszytu

- Jakie dwie pomyłki sprawiają, że test zawsze przechodzi?
- Co robi kod fixture przed `yield`, a co po nim? Jak często się wykonuje przy domyślnym zasięgu?
- Czym test z `parametrize` różni się od pętli `for` w teście?
- Dlaczego testy muszą być niezależne od kolejności?

### Po angielsku (2 min, na głos)

Opowiedz, jak przetestowałbyś funkcję `suma`. Zwroty: *"I'd start with the happy path, then cover the edge
cases"*, *"Each test should be independent and check one behavior"*, *"I'd use a fixture for the setup and
parametrize the inputs"*, *"For floats I'd compare with a tolerance"*.
