---
id: py04-wspolbieznosc.l01
title: "GIL, wątki i procesy"
estimated_minutes: 45
objectives:
  - "Odróżniam zadania ograniczone przez CPU od ograniczonych przez I/O i wiem, co z tego wynika przy GIL"
  - "Opisuję aktualny stan buildu free-threaded i sprawdzam, czy GIL jest włączony"
  - "Rozpoznaję wyścig (race condition) i naprawiam go blokadą albo kolejką"
  - "Używam ThreadPoolExecutor i ProcessPoolExecutor i znam ograniczenia procesów (pickle, narzut)"
sources:
  - title: "Dokumentacja Pythona: threading"
    url: "https://docs.python.org/3/library/threading.html"
    kind: docs
  - title: "Dokumentacja Pythona: concurrent.futures"
    url: "https://docs.python.org/3/library/concurrent.futures.html"
    kind: docs
  - title: "Dokumentacja Pythona: multiprocessing"
    url: "https://docs.python.org/3/library/multiprocessing.html"
    kind: docs
  - title: "Dokumentacja Pythona: Python support for free threading"
    url: "https://docs.python.org/3/howto/free-threading-python.html"
    kind: docs
  - title: "PEP 779: Criteria for supported status for free-threaded Python"
    url: "https://peps.python.org/pep-0779/"
    kind: docs
---

**Cel lekcji:** wiedzieć, kiedy wątki w Pythonie przyspieszają program, a kiedy nie, i umieć pisać kod
wielowątkowy bez wyścigów. To klasyczny blok pytań na rozmowie backendowej: „czym jest GIL?”, „wątki czy
procesy?”, „jak zabezpieczyć licznik?”.

## Współbieżność, równoległość i dwa rodzaje pracy

**Współbieżność** (concurrency) to prowadzenie wielu zadań naraz w tym sensie, że każde jest „w toku”, a system
przełącza się między nimi. **Równoległość** (parallelism) to wykonywanie wielu obliczeń w tej samej chwili na
różnych rdzeniach. Kelner obsługujący pięć stolików jest współbieżny; pięciu kelnerów pracuje równolegle.

Zanim wybierzesz narzędzie, ustal, na co program czeka:
- **I/O-bound** (ograniczony przez wejście/wyjście): większość czasu czeka na sieć, dysk, bazę. Procesor
  się nudzi. Przykład: pobranie 100 stron WWW, zapytania do API.
- **CPU-bound** (ograniczony przez procesor): cały czas liczy. Przykład: kompresja, parsowanie dużych plików,
  liczenie hashy haseł, symulacje.

Przy I/O wystarczy współbieżność: gdy jedno zadanie czeka na odpowiedź, drugie może wysłać swoje zapytanie.
Przy CPU potrzebna jest prawdziwa równoległość, czyli kilka rdzeni liczących jednocześnie.

:::match{id=rodzaj-pracy}
question: "Dopasuj zadanie do rodzaju pracy"
pairs:
  - {left: "Pobranie 200 plików z S3", right: "I/O-bound: czeka na sieć"}
  - {left: "Policzenie bcrypt dla 10 000 haseł", right: "CPU-bound: liczy cały czas"}
  - {left: "Wysłanie 500 zapytań do bazy jedno po drugim", right: "I/O-bound: czeka na odpowiedzi bazy"}
  - {left: "Zmiana rozmiaru 1000 zdjęć w czystym Pythonie", right: "CPU-bound: pętle po pikselach"}
explanation: "Pytanie kontrolne: czy procesor jest zajęty, czy czeka? Odpowiedź decyduje, czy pomogą wątki lub asyncio (czekanie), czy potrzeba wielu rdzeni (liczenie)."
:::

## GIL i build free-threaded

**GIL** (Global Interpreter Lock) to blokada w CPythonie (standardowej implementacji Pythona), która pozwala
**tylko jednemu wątkowi naraz wykonywać kod bajtowy Pythona** w danym procesie. Powód historyczny: zarządzanie
pamięcią przez liczniki referencji i proste pisanie rozszerzeń w C bez osobnych blokad na każdym obiekcie.

Co z tego wynika w domyślnym buildzie:
- Wątki **nie przyspieszają** czystych obliczeń w Pythonie. Cztery wątki liczące pętlę zajmują łącznie mniej
  więcej tyle czasu co jeden.
- Wątki **przyspieszają I/O**, bo GIL jest zwalniany na czas blokujących wywołań systemowych (odczyt z gniazda,
  `time.sleep`, zapis pliku). Część bibliotek w C też go zwalnia podczas długich obliczeń (na przykład `hashlib`
  przy dużych danych).
- Interpreter co jakiś czas wymusza przekazanie GIL innemu wątkowi. Domyślny odstęp to 5 ms
  (`sys.getswitchinterval()` zwraca `0.005`).

**Stan na grudzień 2026.** Od Pythona 3.13 istnieje osobny **build free-threaded** (PEP 703), w którym GIL jest
wyłączony i wątki mogą liczyć równolegle. W 3.13 był eksperymentalny. Od 3.14 jest **oficjalnie wspierany, ale
nadal opcjonalny** (PEP 779, „faza II”). Domyślny Python z python.org i z dystrybucji Linuksa to dalej build
z GIL. Uczynienie wersji bez GIL domyślną („faza III”) wymaga osobnej decyzji w przyszłości.

Fakty z dokumentacji, które warto znać:
- build bez GIL ma narzut na kod jednowątkowy, średnio od ok. 1% (macOS aarch64) do ok. 8% (Linux x86-64)
  w zestawie pyperformance,
- import rozszerzenia w C, które nie deklaruje wsparcia free-threading, może z powrotem **włączyć GIL**
  (z ostrzeżeniem),
- `python -VV` pokazuje „free-threading build”, a `sys._is_gil_enabled()` mówi, czy GIL działa w tej chwili.

:::quiz_single{id=stan-free-threading}
question: "Który opis buildu free-threaded jest prawdziwy w grudniu 2026?"
options:
  - {text: "Jest oficjalnie wspierany od 3.14, ale opcjonalny; domyślny build nadal ma GIL", correct: true}
  - {text: "Od 3.13 jest domyślny i GIL został usunięty z CPythona", correct: false, why: "W 3.13 build bez GIL pojawił się jako eksperymentalny i osobny. Domyślny build ma GIL także w 3.14 i 3.15."}
  - {text: "To wciąż tylko eksperyment, którego nie można zainstalować z oficjalnych instalatorów", correct: false, why: "Oficjalne instalatory dla macOS i Windows od 3.13 opcjonalnie instalują build free-threaded, a od 3.14 ma status wspieranego (PEP 779)."}
  - {text: "Usuwa GIL, ale kod jednowątkowy działa w nim zwykle 2-3 razy wolniej", correct: false, why: "Dokumentacja podaje średni narzut od ok. 1% do ok. 8% w zależności od platformy."}
explanation: "PEP 703 wprowadził opcjonalny build bez GIL (3.13, eksperymentalnie), PEP 779 nadał mu status wspieranego w 3.14. Domyślność to przyszła, osobna decyzja."
:::

:::true_false{id=gil-nie-chroni}
statement: "Skoro GIL pozwala wykonywać kod Pythona tylko jednemu wątkowi naraz, to kod wielowątkowy w domyślnym buildzie nie potrzebuje blokad (Lock)."
answer: false
why: "GIL chroni wewnętrzne struktury interpretera, a nie Twoje niezmienniki. Wątek może zostać wywłaszczony między odczytem a zapisem wartości (np. między sprawdzeniem salda a wypłatą). Do tego w buildzie free-threaded wątki naprawdę działają równolegle."
:::

## Wyścig (race condition) i blokada

**Wyścig** to błąd, w którym wynik zależy od tego, w jakiej kolejności wątki wykonają swoje kroki. Klasyk:
`licznik += 1` to nie jedna operacja, tylko kilka instrukcji kodu bajtowego:

```text
LOAD_GLOBAL   licznik     # odczyt
LOAD_CONST    1
BINARY_OP     +=          # dodanie
STORE_GLOBAL  licznik     # zapis
```

Jeśli dwa wątki odczytają tę samą wartość, zanim któryś zapisze wynik, jedno zwiększenie przepada. W domyślnym
buildzie z GIL taki prosty przykład potrafi przez przypadek dawać poprawne wyniki (przełączenia wątków wypadają
w konkretnych miejscach), ale żadna gwarancja tego nie obiecuje. Wystarczy dowolne wywołanie między odczytem
a zapisem i wynik się psuje. Drugi klasyk to **sprawdź, potem zrób** (check-then-act): „jeśli saldo ≥ 100, to
wypłać 100”. Dwa wątki mogą oba przejść sprawdzenie.

Naprawa: **sekcja krytyczna** chroniona blokadą. Tylko jeden wątek naraz może trzymać `Lock`.

```python
lock = threading.Lock()

def wyplac(konto, kwota):
    with lock:                    # acquire() ... release(), także przy wyjątku
        if konto.saldo >= kwota:
            konto.saldo -= kwota
            return True
        return False
```

Zasady: trzymaj blokadę krótko, nie rób pod nią I/O, jeśli nie musisz, i chroń **całą** operację, która musi
być niepodzielna (sprawdzenie i zapis razem).

:::find_bug{id=wyscig-sleep}
question: "Cztery wątki wołają `dodaj(1000)`. Na końcu licznik powinien wynosić 4000, a wychodzi np. 1001. Która linia jest przyczyną?"
code: |
  import threading, time

  licznik = 0

  def dodaj(n):
      global licznik
      for _ in range(n):
          x = licznik
          time.sleep(0)
          licznik = x + 1
bug_lines: [8, 9, 10]
fix: "Odczyt i zapis muszą być jedną sekcją krytyczną: `with lock:` obejmujące `x = licznik` i `licznik = x + 1` (z `lock = threading.Lock()` na poziomie modułu)."
why: "`time.sleep(0)` oddaje GIL innym wątkom między odczytem a zapisem. Wszystkie wątki czytają tę samą starą wartość i nadpisują sobie nawzajem wynik. Uruchomione dwa razy dało 1001 i 1003 zamiast 4000."
:::

## Pula wątków: ThreadPoolExecutor

Ręczne tworzenie `threading.Thread` dla każdego zadania jest rzadko potrzebne. Moduł `concurrent.futures` daje
**pulę** (pool) stałej liczby wątków i prosty interfejs:

```python
from concurrent.futures import ThreadPoolExecutor, as_completed

with ThreadPoolExecutor(max_workers=8) as ex:          # na wyjściu czeka na wszystkie
    wyniki = list(ex.map(pobierz, adresy))             # kolejność jak w `adresy`

    przyszle = {ex.submit(pobierz, a): a for a in adresy}
    for p in as_completed(przyszle):                   # w kolejności ukończenia
        print(przyszle[p], p.result())
```

- `submit` zwraca **Future**: obiekt z wynikiem, który pojawi się później. `result()` czeka na wynik, a jeśli
  funkcja rzuciła wyjątek, **rzuca go ponownie** w wątku, który pyta.
- `map` zwraca wyniki w kolejności wejścia, nawet jeśli zadania kończą się w innej kolejności. Wyjątek z zadania
  wyleci podczas iterowania po wynikach.
- `max_workers` to limit równoległych wywołań: chroni zdalny serwis i Twoje gniazda przed zalaniem.

Kiedy wątki: wiele operacji I/O, biblioteki blokujące (np. `requests`, sterowniki baz), a kod ma zostać prosty.

:::code_output{id=future-wyjatek}
code: |
  from concurrent.futures import ThreadPoolExecutor

  def f(x):
      if x == 2:
          raise ValueError(x)
      return x * 10

  with ThreadPoolExecutor(max_workers=3) as ex:
      przyszle = [ex.submit(f, x) for x in [1, 2, 3]]
      for p in przyszle:
          try:
              print(p.result())
          except ValueError as e:
              print("blad", e)
answer: |
  10
  blad 2
  30
distractors: ["10\n30", "10\nblad 2", "10\n20\n30"]
why: "Wyjątek z wątku roboczego nie ginie: jest zapisany w Future i `result()` rzuca go ponownie w wątku głównym. Pozostałe zadania działają dalej, więc trzecie zwraca 30."
:::

:::code_output{id=map-kolejnosc}
code: |
  from concurrent.futures import ThreadPoolExecutor
  import time

  def f(x):
      time.sleep(0.3 - x * 0.1)
      return x

  with ThreadPoolExecutor(max_workers=3) as ex:
      print(list(ex.map(f, [0, 1, 2])))
answer: "[0, 1, 2]"
distractors: ["[2, 1, 0]", "[0, 2, 1]"]
why: "Zadanie dla 2 kończy się pierwsze, a dla 0 ostatnie, ale `map` zwraca wyniki w kolejności danych wejściowych. Kolejność ukończenia daje `as_completed`."
:::

## Inne narzędzia i zakleszczenie

- `queue.Queue`: kolejka bezpieczna dla wątków. `put` i `get` blokują (gdy pełna lub pusta). Wzorzec
  **producent-konsument** zwykle nie potrzebuje żadnego ręcznego `Lock`.
- `threading.Event`: flaga, na którą wątki mogą czekać (`wait`), np. sygnał „zatrzymaj się”.
- `threading.Condition`: blokada z możliwością czekania na warunek (`wait`, `notify`). Z niej zbudowane są
  kolejki.
- `threading.Semaphore(n)`: najwyżej `n` wątków naraz w sekcji, np. limit połączeń do bazy.
- `RLock`: blokada, którą ten sam wątek może wziąć kilka razy (zwykły `Lock` w takiej sytuacji zawiesi wątek).

**Zakleszczenie** (deadlock): wątek A trzyma blokadę 1 i czeka na 2, a wątek B trzyma 2 i czeka na 1. Oba czekają
w nieskończoność. Obrona: **zawsze ta sama kolejność** brania blokad, jak najmniej blokad naraz, `acquire(timeout=...)`
tam, gdzie wolisz błąd niż zawieszenie.

:::quiz_multi{id=deadlock}
question: "Które praktyki zapobiegają zakleszczeniu przy dwóch blokadach?"
options:
  - {text: "Każdy wątek bierze blokady w tej samej, ustalonej kolejności", correct: true, why: "Bez cyklu oczekiwania nie ma zakleszczenia: nikt nie trzyma blokady 2, czekając na 1."}
  - {text: "Zamiana obu blokad na jedną, jeśli to wystarcza", correct: true, why: "Z jedną blokadą cykl oczekiwania jest niemożliwy. Kosztem jest mniejsza współbieżność."}
  - {text: "Częstsze wywoływanie `time.sleep(0)` w sekcji krytycznej", correct: false, why: "To zmienia tylko kolejność przełączeń, a nie usuwa cyklu. Błąd stanie się rzadszy albo częstszy, ale nie zniknie."}
  - {text: "Użycie `acquire(timeout=...)` i obsłużenie nieudanej próby", correct: true, why: "Wątek, który nie dostał blokady w czasie, zwalnia to, co ma, i próbuje ponownie albo zgłasza błąd zamiast wisieć."}
:::

## Procesy: multiprocessing i ProcessPoolExecutor

Do pracy CPU-bound w domyślnym buildzie używa się **procesów**. Każdy proces ma własny interpreter i własny
GIL, więc procesy liczą naprawdę równolegle. Interfejs jest ten sam co dla wątków:

```python
from concurrent.futures import ProcessPoolExecutor

def licz(n): ...

if __name__ == "__main__":
    with ProcessPoolExecutor() as ex:          # domyślnie tyle procesów, ile rdzeni
        wyniki = list(ex.map(licz, dane))
```

Koszty i pułapki:
- procesy **nie dzielą pamięci**. Zmiana zmiennej globalnej w procesie potomnym nie jest widoczna w rodzicu.
  Argumenty i wyniki są przesyłane po serializacji **pickle**, więc muszą dać się zapiklować: funkcja musi
  być zdefiniowana na poziomie modułu (lambda i funkcja lokalna odpadają),
- start procesu i przesyłanie danych kosztują. Opłaca się dla dużych porcji pracy, nie dla milionów drobnych
  zadań (wtedy grupuj je w paczki, parametr `chunksize` w `map`),
- `if __name__ == "__main__":` jest konieczne przy metodach startu `spawn` i `forkserver`: proces potomny
  importuje moduł główny i bez tej osłony uruchomiłby pulę ponownie.

Metoda startu: na Windows i macOS domyślny jest `spawn` (nowy interpreter). Na Linuksie do 3.13 domyślny był
`fork` (kopia procesu), a **od 3.14 jest `forkserver`**, bo `fork` w procesie z wątkami bywa niebezpieczny.

:::find_bug{id=pickle-lambda}
question: "Ten skrypt kończy się wyjątkiem zamiast wypisać [1, 4, 9]. Która linia?"
code: |
  from concurrent.futures import ProcessPoolExecutor

  if __name__ == "__main__":
      with ProcessPoolExecutor() as ex:
          print(list(ex.map(lambda x: x * x, [1, 2, 3])))
bug_lines: [5]
fix: "Zdefiniuj funkcję na poziomie modułu, np. `def kwadrat(x): return x * x`, i przekaż `ex.map(kwadrat, [1, 2, 3])`."
why: "Zadanie dla procesu potomnego jest serializowane przez pickle, a funkcja jest piklowana przez nazwę. Lambda nie ma nazwy, którą da się odnaleźć w module, więc leci `PicklingError: Can't pickle <function <lambda> ...>`. Z ThreadPoolExecutor ten sam kod działa, bo wątki dzielą pamięć."
:::

## Ćwiczenia w terminalu (na komputerze)

Zapisz poniższy plik jako `cpu.py` i uruchom `python3 cpu.py`.

```python
import time
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

def licz(n):
    s = 0
    for i in range(n):
        s += i * i
    return s

def zmierz(nazwa, executor_cls):
    start = time.perf_counter()
    with executor_cls(max_workers=4) as ex:
        list(ex.map(licz, [3_000_000] * 4))
    print(f"{nazwa}: {time.perf_counter() - start:.2f} s")

if __name__ == "__main__":
    start = time.perf_counter()
    [licz(3_000_000) for _ in range(4)]
    print(f"sekwencyjnie: {time.perf_counter() - start:.2f} s")
    zmierz("watki", ThreadPoolExecutor)
    zmierz("procesy", ProcessPoolExecutor)
```

W domyślnym buildzie wątki zajmą mniej więcej tyle samo co wersja sekwencyjna, a procesy wyraźnie mniej
(na 4 rdzeniach tutaj: 0.70 s, 0.72 s i 0.34 s). Potem sprawdź swój interpreter:

```bash
python3 -VV
python3 -c "import sys, sysconfig; print(sys._is_gil_enabled(), sysconfig.get_config_var('Py_GIL_DISABLED'))"
python3 -c "import multiprocessing as mp; print(mp.get_start_method())"
```

W zwykłym buildzie zobaczysz `True 0` (GIL włączony, build go wspiera), a metoda startu na Linuksie to `fork`
dla 3.13 albo `forkserver` od 3.14.

## Sprawdź się

:::find_bug{id=brak-join}
question: "Program ma wypisać 800000, a wypisuje za każdym razem inną, mniejszą liczbę (np. 72587). Gdzie jest błąd?"
code: |
  import threading

  licznik = 0
  lock = threading.Lock()

  def dodaj():
      global licznik
      for _ in range(200_000):
          with lock:
              licznik += 1

  watki = [threading.Thread(target=dodaj) for _ in range(4)]
  for w in watki:
      w.start()
  print(licznik)
bug_lines: [15]
fix: "Przed `print` poczekaj na zakończenie wątków: `for w in watki: w.join()`."
why: "Blokada jest poprawna, więc żadne zwiększenie nie ginie. Problem w tym, że wątek główny wypisuje licznik od razu po starcie wątków, gdy te jeszcze liczą. Trzy uruchomienia dały 413464, 72587 i 725035."
:::

:::quiz_single{id=wybor-narzedzia}
question: "Serwis musi policzyć skrót SHA-256 i przeskalować 2000 obrazów w czystym Pythonie (bez NumPy) na maszynie z 8 rdzeniami, w domyślnym buildzie CPythona. Co da największe przyspieszenie?"
options:
  - {text: "ProcessPoolExecutor z porcjami obrazów", correct: true}
  - {text: "ThreadPoolExecutor z 8 wątkami", correct: false, why: "Pętle po pikselach w czystym Pythonie trzymają GIL, więc 8 wątków liczy po kolei. Wyjątkiem byłaby biblioteka w C zwalniająca GIL."}
  - {text: "asyncio z gather dla 2000 korutyn", correct: false, why: "asyncio działa w jednym wątku. Pomaga przy czekaniu na I/O, a nie przy liczeniu."}
  - {text: "Zwiększenie sys.setswitchinterval", correct: false, why: "To zmienia tylko, jak często wątki wymieniają się GIL. Nie daje równoległości."}
explanation: "Praca CPU-bound w domyślnym buildzie potrzebuje wielu procesów (każdy ma własny GIL). Porcje zmniejszają narzut na pickle i komunikację."
:::

:::true_false{id=globalna-w-procesie}
statement: "Jeśli funkcja uruchomiona w ProcessPoolExecutor dopisze element do globalnej listy, to po zakończeniu puli ten element będzie widoczny w procesie głównym."
answer: false
why: "Każdy proces ma własną pamięć. Proces potomny zmienia swoją kopię listy. Do rodzica wraca tylko zwrócona wartość (przez pickle). Wątki, w przeciwieństwie do procesów, współdzielą pamięć."
:::

:::cloze{id=luka-gil}
text: "Wątki w domyślnym buildzie przyspieszają pracę typu {{c1::I/O-bound}}, bo GIL jest zwalniany podczas blokujących wywołań systemowych. Pracę CPU-bound przyspieszają {{c2::procesy}}, bo każdy ma własny GIL."
accept: {c1: ["I/O", "io-bound", "I/O bound", "io"], c2: ["procesy potomne", "multiprocessing", "ProcessPoolExecutor"]}
explanation: "To jest sedno odpowiedzi na pytanie „wątki czy procesy w Pythonie?”. Uzupełnij je zdaniem o buildzie free-threaded (3.14+, opcjonalny)."
:::

:::flashcard{id=fiszka-gil}
front: "Czym jest GIL i jak odpowiesz na rozmowie „czy Python ma prawdziwe wątki?”"
back: "Tak, wątki są prawdziwymi wątkami systemu. GIL w CPythonie pozwala jednak tylko jednemu naraz wykonywać kod bajtowy, więc w domyślnym buildzie wątki przyspieszają I/O, a nie obliczenia. Na CPU: procesy albo biblioteki w C zwalniające GIL. Od 3.14 jest wspierany, opcjonalny build free-threaded bez GIL (narzut ok. 1-8% na jeden wątek)."
:::

## Praktyka

Zadania robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.
Pierwsze to pobieranie z limitem równoległości przez pulę wątków. Drugie to klasyczne zadanie z rozmów
(LeetCode 1188): kolejka o ograniczonej pojemności zbudowana na `threading.Condition`.

:::task{ref=tasks/t1-pobierz-wszystkie}
:::

:::task{ref=tasks/t2-kolejka-ograniczona}
:::

### Po angielsku (2 min, na głos)

Odpowiedz na „Threads or processes in Python?”. Zwroty: *"It depends on whether the work is I/O-bound or
CPU-bound"*, *"The GIL is released during blocking I/O"*, *"For CPU-bound work I'd use a process pool"*,
*"Since 3.14 there's an officially supported free-threaded build, but it's still optional"*.
