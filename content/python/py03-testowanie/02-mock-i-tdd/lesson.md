---
id: py03-testowanie.l02
title: "Dublery testowe, monkeypatch, co testować i TDD"
estimated_minutes: 45
objectives:
  - "Odcinam test od sieci, czasu i bazy przez wstrzykiwanie zależności albo podmianę"
  - "Używam `Mock` (`return_value`, `side_effect`, asercje wywołań) i wiem, po co jest `spec`"
  - "Podmieniam nazwę tam, gdzie kod jej szuka, przez `monkeypatch` albo `patch`"
  - "Dobieram przypadki testowe i opisuję cykl TDD: red, green, refactor"
sources:
  - title: "Dokumentacja Pythona: unittest.mock"
    url: "https://docs.python.org/3/library/unittest.mock.html"
    kind: docs
  - title: "Dokumentacja pytest: How to monkeypatch/mock modules and environments"
    url: "https://docs.pytest.org/en/stable/how-to/monkeypatch.html"
    kind: docs
  - title: "Martin Fowler: Mocks Aren't Stubs"
    url: "https://martinfowler.com/articles/mocksArentStubs.html"
    kind: article
  - title: "Software Engineering at Google, rozdz. 12 „Unit Testing”"
    url: "https://abseil.io/resources/swe-book/html/ch12.html"
    kind: book
---

**Cel lekcji:** testować kod, który rozmawia ze światem (sieć, zegar, baza, e-mail), tak żeby testy były szybkie
i powtarzalne. I wiedzieć, co w ogóle warto testować.

## Problem: zależności zewnętrzne

Dobry test jednostkowy jest **szybki** (milisekundy) i **deterministyczny** (zawsze ten sam wynik). Psują to:
- sieć i cudze API (wolne, zawodne, płatne),
- zegar i data (`datetime.now()` daje co chwilę inny wynik),
- losowość,
- baza danych i system plików,
- efekty uboczne, których nie chcesz w teście (wysłanie e-maila, obciążenie karty).

Test, który raz przechodzi, a raz nie, bez zmiany kodu, nazywa się **flaky test**. Takie testy uczą zespół
ignorować czerwone wyniki, więc są gorsze niż brak testu.

Rozwiązanie: w teście zastępujesz prawdziwą zależność **dublerem** (test double). Rodzaje, o które pytają:

| Dubler | Co robi |
|---|---|
| **stub** | zwraca z góry ustalone odpowiedzi („kurs EUR to 4.0”) |
| **fake** | działająca, uproszczona implementacja (baza w pamięci, sztuczny zegar) |
| **mock** | zapamiętuje wywołania, a test sprawdza potem, czy i jak go wywołano |
| **spy** | prawdziwy obiekt, który dodatkowo zapisuje wywołania |

W Pythonie klasa `unittest.mock.Mock` potrafi grać rolę stuba i mocka naraz, dlatego potocznie wszystko nazywa
się „mockiem”.

:::find_bug{id=flaky-zegar}
question: "Ten test przechodzi rano, a oblewa wieczorem. Która linia kodu produkcyjnego sprawia, że wyniku nie da się kontrolować z testu?"
code: |
  import datetime

  def powitanie():
      godzina = datetime.datetime.now().hour
      if godzina < 18:
          return "Dzien dobry"
      return "Dobry wieczor"

  def test_powitanie():
      assert powitanie() == "Dzien dobry"
bug_lines: [4]
fix: "Wstrzyknij czas jako parametr, np. `def powitanie(teraz=datetime.datetime.now)` i `godzina = teraz().hour`. Test przekazuje wtedy `lambda: datetime.datetime(2026, 1, 1, 9, 0)` i osobno sprawdza godzinę 20."
why: "Funkcja sama sięga po prawdziwy zegar, więc wynik zależy od pory uruchomienia: przed 18:00 test przechodzi, od 18:00 oblewa. Do tego gałąź „Dobry wieczor” nie jest testowana nigdy."
:::

## Najprościej: wstrzykiwanie zależności

Zanim sięgniesz po mocki, sprawdź, czy zależności nie da się po prostu **przekazać jako argumentu**. To jest
wstrzykiwanie zależności (dependency injection): funkcja nie tworzy sobie zegara ani klienta API, tylko je
dostaje.

```python
import time

class Cache:
    def __init__(self, ttl, zegar=time.monotonic):
        self._ttl = ttl
        self._zegar = zegar        # w produkcji prawdziwy zegar
    ...

def test_wpis_wygasa():
    czas = [0.0]
    cache = Cache(ttl=60, zegar=lambda: czas[0])   # w teście sztuczny
    cache.ustaw("k", 1)
    czas[0] = 61.0                                 # „mija” 61 sekund, natychmiast
    assert cache.pobierz("k") is None
```

Zalety: test nie czeka naprawdę 61 sekund, nie potrzebuje żadnej biblioteki do podmiany i widać w sygnaturze,
od czego kod zależy. Tak były zbudowane zadania `Stoper` i `ponawiaj` z modułu py02.

:::code_output{id=sztuczny-zegar}
code: |
  def czy_wygasl(token, teraz):
      return teraz() >= token["wygasa"]

  token = {"wygasa": 1000}
  zegar = iter([999, 1000, 1001])
  print([czy_wygasl(token, lambda: next(zegar)) for _ in range(3)])
answer: "[False, True, True]"
distractors: ["[False, False, True]", "[True, True, True]", "[False, True, False]"]
why: "Funkcja dostaje zegar jako argument, więc test podaje dowolne wskazania: 999, 1000 i 1001. Dla 1000 warunek `>=` jest już spełniony. Taki przypadek brzegowy trudno byłoby złapać prawdziwym zegarem."
:::

## Mock: atrapa, która wszystko zapamiętuje

`Mock` to obiekt, który przyjmie **każde** wywołanie i każdy odczyt atrybutu, a wszystko zapisuje.

```python
from unittest.mock import Mock

api = Mock()
api.pobierz_kurs.return_value = 4.0             # stub: co ma zwrócić
api.pobierz_kurs("EUR")                         # 4.0
api.pobierz_kurs.assert_called_once_with("EUR") # mock: sprawdzenie wywołania
```

Najważniejsze elementy:
- `return_value`: wartość zwracana przy wywołaniu,
- `side_effect`: wyjątek do rzucenia, funkcja do wywołania albo lista kolejnych wyników (wyjątek na liście
  zostanie rzucony, a nie zwrócony),
- `call_count`, `call_args`, `call_args_list`: co zostało zapisane,
- `assert_called_once()`, `assert_called_once_with(...)`, `assert_called_with(...)`, `assert_not_called()`.

Pułapka: zwykły `Mock()` zgadza się na wszystko, także na metodę, która w prawdziwej klasie **nie istnieje**.
Test przechodzi, produkcja pada. Obrona to `Mock(spec=Klasa)` albo `create_autospec(Klasa)`: taki mock rzuca
`AttributeError` przy odwołaniu do nieistniejącego atrybutu, a `create_autospec` sprawdza dodatkowo liczbę
i nazwy argumentów metod.

Druga pułapka to nadużycie: test, który sprawdza dokładną sekwencję wewnętrznych wywołań, pęka przy każdym
refaktorze, chociaż zachowanie się nie zmieniło. Mockuj **granice systemu** (sieć, czas, e-mail), nie własne
klasy pomocnicze.

:::code_output{id=mock-side-effect}
code: |
  from unittest.mock import Mock

  api = Mock(side_effect=[TimeoutError, "dane"])
  for proba in range(2):
      try:
          print(api("x"))
      except TimeoutError:
          print("timeout")
  print(api.call_count)
answer: |
  timeout
  dane
  2
distractors:
  - "<class 'TimeoutError'>\ndane\n2"
  - "timeout\ntimeout\n2"
  - "dane\ndane\n2"
why: "Lista w `side_effect` to wyniki kolejnych wywołań. Element będący wyjątkiem (klasą albo instancją) jest rzucany, pozostałe są zwracane. Tak testuje się logikę ponawiania: pierwsze wywołanie zawodzi, drugie się udaje."
:::

:::code_output{id=mock-assert-called}
code: |
  from unittest.mock import Mock

  poczta = Mock()
  poczta.wyslij("ala@x.pl", temat="Witaj")
  try:
      poczta.wyslij.assert_called_once_with("ola@x.pl", temat="Witaj")
      print("ok")
  except AssertionError:
      print("AssertionError")
  print(poczta.wyslij.call_args.kwargs)
answer: |
  AssertionError
  {'temat': 'Witaj'}
distractors:
  - "ok\n{'temat': 'Witaj'}"
  - "AssertionError\n('ala@x.pl',)"
  - "ok\n{}"
why: "Mock zapamiętał wywołanie z adresem `ala@x.pl`, a asercja oczekuje `ola@x.pl`, więc zgłasza `AssertionError` z opisem różnicy. `call_args.kwargs` to argumenty nazwane ostatniego wywołania, a `call_args.args` pozycyjne."
:::

:::find_bug{id=mock-bez-spec}
question: "Kod produkcyjny ma literówkę w nazwie metody (linia 7), a mimo to test przechodzi i program wypisuje `test przeszedl`. Która linia TESTU sprawia, że literówka nie została wykryta?"
code: |
  from unittest.mock import Mock

  class Poczta:
      def wyslij(self, adres, tresc): ...

  def powitaj(poczta, adres):
      poczta.wyslji(adres, "Witaj!")

  def test_powitaj():
      poczta = Mock()
      powitaj(poczta, "ala@x.pl")
      assert poczta.method_calls

  test_powitaj()
  print("test przeszedl")
bug_lines: [10]
fix: "Utwórz atrapę ze specyfikacją prawdziwej klasy: `poczta = Mock(spec=Poczta)` albo `create_autospec(Poczta)`, i sprawdzaj konkretnie: `poczta.wyslij.assert_called_once_with(\"ala@x.pl\", \"Witaj!\")`."
why: "Zwykły `Mock()` tworzy każdy atrybut na żądanie, więc `poczta.wyslji(...)` po prostu działa i zostaje zapisane jako wywołanie. Z `spec=Poczta` ta sama linia rzuca `AttributeError: Mock object has no attribute 'wyslji'` i test wykrywa literówkę."
:::

## Podmiana w locie: monkeypatch i patch

Czasem nie da się wstrzyknąć zależności, bo kod woła funkcję zaimportowaną na poziomie modułu albo czyta
zmienną środowiskową. Wtedy podmieniasz atrybut **na czas testu**.

W pytest służy do tego fixture `monkeypatch`. Po teście wszystko samo wraca do stanu wyjściowego:

```python
def test_wartosc(monkeypatch):
    monkeypatch.setattr(raport, "pobierz_kurs", lambda waluta: 4.0)
    monkeypatch.setenv("DATABASE_URL", "postgresql://test")
    monkeypatch.delenv("DEBUG", raising=False)
    ...
```

Z biblioteki standardowej to samo robi `unittest.mock.patch("raport.pobierz_kurs")`, używany jako context
manager albo dekorator. Podstawia w to miejsce `Mock` i cofa zmianę na wyjściu z bloku.

**Najważniejsza reguła: podmieniaj nazwę tam, gdzie kod jej SZUKA, a nie tam, gdzie została zdefiniowana.**

```python
# raport.py
from kursy import pobierz_kurs      # raport ma teraz WŁASNĄ nazwę pobierz_kurs

def wartosc_w_pln(kwota, waluta):
    return kwota * pobierz_kurs(waluta)
```

Instrukcja `from kursy import pobierz_kurs` tworzy w module `raport` nową nazwę wskazującą na tę samą funkcję
(to przypisanie, jak w lekcji o aliasach). Podmiana `kursy.pobierz_kurs` przepina tylko nazwę w module `kursy`.
Nazwa w `raport` dalej wskazuje na oryginał. Trzeba podmienić `raport.pobierz_kurs`.

:::quiz_single{id=gdzie-patchowac}
question: "Moduł `raport.py` zaczyna się od `from kursy import pobierz_kurs` i używa tej funkcji w `wartosc_w_pln`. Który zapis sprawi, że test `raport.wartosc_w_pln` nie zawoła prawdziwego API?"
options:
  - {text: "`monkeypatch.setattr(raport, \"pobierz_kurs\", atrapa)`", correct: true}
  - {text: "`monkeypatch.setattr(kursy, \"pobierz_kurs\", atrapa)`", correct: false, why: "To zmienia nazwę w module `kursy`, ale `raport` ma już własną nazwę, która nadal wskazuje na oryginalną funkcję. Test zawoła prawdziwe API."}
  - {text: "`pobierz_kurs = atrapa` na początku funkcji testowej", correct: false, why: "To tworzy zmienną lokalną w teście. Moduł `raport` jej nie widzi."}
  - {text: "Nie da się: trzeba przepisać `raport.py`", correct: false, why: "Da się, podmieniając atrybut modułu `raport`. Przepisanie na wstrzykiwanie zależności jest dobrym pomysłem, ale nie jest konieczne."}
explanation: "Podmieniasz tam, gdzie nazwa jest wyszukiwana. Gdyby `raport` robił `import kursy` i wołał `kursy.pobierz_kurs(...)`, właściwym miejscem byłby moduł `kursy`."
:::

## Co testować

Testuj **zachowanie widoczne z zewnątrz**, przez publiczne funkcje i metody, a nie szczegóły implementacji.
Test ma przetrwać refaktor, który nie zmienia zachowania.

Lista kontrolna przypadków (dokładnie o to chodzi w pytaniu „jakie przypadki testowe byś napisał?”):
1. **Ścieżka główna** (happy path): typowe dane, typowy wynik.
2. **Brzegi**: pusta kolekcja, jeden element, wartości graniczne (0, limit, limit plus 1), powtórzenia, dane
   już posortowane i odwrotnie posortowane, liczby ujemne, bardzo duże dane.
3. **Błędy**: niepoprawne dane, brakujący klucz, timeout zależności. Sprawdź, że kod zgłasza właściwy wyjątek
   i nie zostawia bałaganu.
4. **Regresje**: każdy naprawiony bug dostaje test, który by go wykrył.

Poziomy testów, czyli **piramida testów**:
- **jednostkowe** (unit): jedna funkcja lub klasa w izolacji; szybkie, ma być ich najwięcej,
- **integracyjne**: kilka elementów razem, np. kod z prawdziwą bazą testową; mniej i wolniejsze,
- **end-to-end**: cały system przez prawdziwy interfejs; najmniej, bo są najwolniejsze i najbardziej kruche.

Pokrycie kodu (coverage) mówi, które linie wykonały się podczas testów. Niskie pokrycie na pewno oznacza
luki. Wysokie nie dowodzi niczego: linia mogła się wykonać bez żadnej asercji sprawdzającej wynik.

## TDD w zarysie

**TDD** (test-driven development) to pisanie testu **przed** kodem, w krótkim cyklu:

1. **Red**: napisz mały test nowego zachowania i zobacz, że **oblewa**. To dowód, że test potrafi coś wykryć.
2. **Green**: napisz najprostszy kod, który sprawi, że test przejdzie.
3. **Refactor**: uporządkuj kod i testy. Testy pilnują, że niczego nie zepsułeś.

Co to daje: projektujesz interfejs od strony użytkownika funkcji, zanim utkniesz w implementacji. Każda
linia kodu ma test, który kiedyś oblał. Pracujesz małymi, bezpiecznymi krokami.

Nie musisz stosować TDD zawsze. Jest jednak jedna sytuacja, w której prawie zawsze się opłaca: **naprawa
błędu**. Najpierw test, który odtwarza błąd i oblewa, dopiero potem poprawka. Masz wtedy pewność, że naprawiłeś
właściwą rzecz, a błąd nie wróci niezauważony.

:::order{id=tdd-cykl}
question: "Zgłoszono błąd: `mediana([])` zwraca `None` zamiast rzucać `ValueError`. Ułóż kroki pracy zgodnie z TDD."
steps:
  - "Napisz test: `with pytest.raises(ValueError): mediana([])`"
  - "Uruchom test i zobacz, że oblewa"
  - "Popraw funkcję `mediana` najprostszą zmianą"
  - "Uruchom wszystkie testy i zobacz, że przechodzą"
  - "Uporządkuj kod, po czym uruchom testy jeszcze raz"
explanation: "Red, green, refactor. Zobaczenie porażki przed poprawką jest istotne: test, który przechodzi od razu, niczego nie odtwarza."
:::

## Ćwiczenia w terminalu (na komputerze)

Utwórz trzy pliki. `kursy.py`:

```python
def pobierz_kurs(waluta):
    raise RuntimeError("prawdziwe API: brak sieci w testach")
```

`raport.py`:

```python
import os

from kursy import pobierz_kurs

def wartosc_w_pln(kwota, waluta):
    return round(kwota * pobierz_kurs(waluta), 2)

def adres_bazy():
    return os.environ.get("DATABASE_URL", "sqlite:///lokalna.db")
```

`test_raport.py`:

```python
import raport

def test_wartosc_w_pln(monkeypatch):
    monkeypatch.setattr(raport, "pobierz_kurs", lambda waluta: 4.0)
    assert raport.wartosc_w_pln(10, "EUR") == 40.0

def test_adres_bazy_z_env(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://test")
    assert raport.adres_bazy() == "postgresql://test"

def test_adres_bazy_domyslny(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    assert raport.adres_bazy() == "sqlite:///lokalna.db"
```

```bash
python -m pytest -q test_raport.py
```
Powinno się pokazać `3 passed`: prawdziwa funkcja `pobierz_kurs` ani razu nie została wywołana.

Teraz sprawdź regułę „podmieniaj tam, gdzie kod szuka”. W pierwszym teście dopisz na górze `import kursy`
i zamień `raport` na `kursy` w wywołaniu `monkeypatch.setattr`. Uruchom ponownie:

```bash
python -m pytest -q test_raport.py
```
Pierwszy test obleje z `RuntimeError: prawdziwe API: brak sieci w testach`, bo `raport` nadal trzyma
oryginalną funkcję. Cofnij zmianę.

## Sprawdź się

:::match{id=dublery-dopasuj}
question: "Dopasuj rodzaj dublera do przykładu."
pairs:
  - {left: "stub", right: "Funkcja, która zawsze zwraca kurs 4.0"}
  - {left: "fake", right: "Słownik w pamięci udający bazę danych, z działającym zapisem i odczytem"}
  - {left: "mock", right: "Atrapa poczty, na której test sprawdza `assert_called_once_with(...)`"}
  - {left: "spy", right: "Prawdziwy klient, opakowany tak, żeby dodatkowo liczył wywołania"}
explanation: "Stub odpowiada, fake działa naprawdę (w uproszczeniu), mock służy do sprawdzania interakcji, spy podgląda prawdziwy obiekt."
:::

:::quiz_multi{id=co-mockowac}
question: "Testujesz funkcję `zloz_zamowienie`, która liczy cenę, zapisuje zamówienie i wysyła e-mail. Co rozsądnie zastąpić dublerem w teście jednostkowym?"
options:
  - {text: "Klienta bramki e-mail", correct: true, why: "Efekt uboczny poza systemem. Mock pozwala sprawdzić, że wiadomość zostałaby wysłana, bez wysyłania."}
  - {text: "Zegar, od którego zależy termin dostawy", correct: true, why: "Bez kontroli nad czasem wynik testu zależałby od dnia uruchomienia."}
  - {text: "Własną czystą funkcję `policz_rabat`, którą woła `zloz_zamowienie`", correct: false, why: "To szybka, deterministyczna część logiki. Zamockowanie jej sprawi, że test nie wykryje błędu w rabacie i będzie pękał przy refaktorach."}
  - {text: "Klienta zewnętrznego API płatności", correct: true, why: "Sieć i cudzy system: wolne, zawodne i z prawdziwymi skutkami."}
  - {text: "Wbudowaną funkcję `sum` użytą do zliczenia pozycji", correct: false, why: "Nie mockuje się języka ani biblioteki standardowej bez powodu. Test sprawdza zachowanie, a nie to, jak kod liczy."}
:::

:::quiz_single{id=przypadki-brzegowe}
question: "Funkcja `podziel_na_strony(elementy, rozmiar)` zwraca listę stron po `rozmiar` elementów. Masz już test dla 10 elementów i rozmiaru 5. Który dodatkowy test ma największą szansę wykryć błąd?"
options:
  - {text: "11 elementów i rozmiar 5 (ostatnia strona niepełna)", correct: true}
  - {text: "20 elementów i rozmiar 5", correct: false, why: "To ta sama klasa przypadków co istniejący test: liczba elementów podzielna przez rozmiar. Jeśli 10 działa, 20 prawie na pewno też."}
  - {text: "10 elementów innego typu, np. napisów zamiast liczb", correct: false, why: "Funkcja nie zagląda do elementów, więc typ niczego nie zmienia."}
  - {text: "Ten sam test uruchomiony 100 razy w pętli", correct: false, why: "Kod jest deterministyczny, powtarzanie tych samych danych nic nie wnosi."}
explanation: "Błędy siedzą na granicach: reszta z dzielenia, pusta lista, rozmiar większy niż liczba elementów. Dobre testy wybierają po jednym przedstawicielu z każdej klasy przypadków."
:::

:::true_false{id=pokrycie-100}
statement: "Pokrycie kodu testami równe 100% oznacza, że kod nie ma błędów."
answer: false
why: "Pokrycie mówi tylko, że każda linia została wykonana podczas testów. Nie mówi, czy wynik został sprawdzony ani czy przetestowano wszystkie kombinacje danych. Test bez asercji też podnosi pokrycie."
:::

:::cloze{id=tdd-luka}
text: "Cykl TDD to: red, {{c1::green}}, {{c2::refactor}}. Test, który bez zmiany kodu raz przechodzi, a raz oblewa, to test {{c3::flaky}}."
accept: {c1: ["zielony"], c2: ["refaktor", "refaktoryzacja", "refactoring"], c3: ["flaky test", "niestabilny"]}
explanation: "Red: test oblewa. Green: najprostszy kod, który go zalicza. Refactor: porządki pod ochroną testów."
:::

:::flashcard{id=fiszka-where-to-patch}
front: "Gdzie podmieniać funkcję w teście (`patch`, `monkeypatch.setattr`) i dlaczego?"
back: "Tam, gdzie testowany kod jej szuka, a nie tam, gdzie jest zdefiniowana. `from kursy import pobierz_kurs` tworzy w module importującym własną nazwę, więc podmiana `kursy.pobierz_kurs` jej nie rusza. Trzeba podmienić `raport.pobierz_kurs`."
:::

## Praktyka

Zadania robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.
W pierwszym projektujesz klasę tak, żeby dało się ją testować bez czekania. W drugim sam budujesz mały
odpowiednik `Mock`, żeby zobaczyć, że nie ma w nim magii.

:::task{ref=tasks/t1-ogranicznik-zapytan}
:::

:::task{ref=tasks/t2-szpieg}
:::

### Do zeszytu

- Jakie zależności psują szybkość i powtarzalność testów?
- Czym różnią się stub, fake i mock?
- Dlaczego `Mock()` bez `spec` jest ryzykowny?
- Jak brzmi reguła „where to patch”?
- Jakie klasy przypadków sprawdzasz dla każdej funkcji?

### Po angielsku (2 min, na głos)

Opowiedz, jak przetestować kod wołający zewnętrzne API. Zwroty: *"I'd inject the client so I can pass a fake
in tests"*, *"Patch where the name is looked up, not where it's defined"*, *"I'd test behavior, not
implementation details"*, *"First I'd write a failing test that reproduces the bug"*.
