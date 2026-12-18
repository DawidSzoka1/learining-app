---
id: py04-wspolbieznosc.l02
title: "asyncio i wybór narzędzia"
estimated_minutes: 45
objectives:
  - "Wyjaśniam, jak pętla zdarzeń wykonuje korutyny w jednym wątku i co robi `await`"
  - "Uruchamiam zadania współbieżnie przez `gather` i `TaskGroup`, z limitem (`Semaphore`) i timeoutem"
  - "Rozpoznaję blokujący kod i zapomniane `await` w programie asynchronicznym"
  - "Dobieram narzędzie: wątki, procesy, asyncio albo build free-threaded"
sources:
  - title: "Dokumentacja Pythona: Coroutines and Tasks"
    url: "https://docs.python.org/3/library/asyncio-task.html"
    kind: docs
  - title: "Dokumentacja Pythona: Developing with asyncio"
    url: "https://docs.python.org/3/library/asyncio-dev.html"
    kind: docs
  - title: "Dokumentacja Pythona: asyncio Synchronization Primitives"
    url: "https://docs.python.org/3/library/asyncio-sync.html"
    kind: docs
---

**Cel lekcji:** rozumieć asyncio na tyle, żeby czytać kod w FastAPI czy aiohttp, pisać własne współbieżne
pobieranie z limitem i timeoutem oraz odpowiedzieć na rozmowie, czym asyncio różni się od wątków.

## Pętla zdarzeń i korutyny

asyncio to **współbieżność w jednym wątku**. Funkcja `async def` po wywołaniu niczego jeszcze nie robi: zwraca
**obiekt korutyny** (coroutine). Wykonuje go **pętla zdarzeń** (event loop), uruchamiana przez `asyncio.run(main())`.

`await x` znaczy: „zaczekaj na wynik `x`, a w tym czasie pętla może wykonywać inne zadania”. Przełączenie
zadań następuje **tylko w miejscach `await`**. To wielozadaniowość kooperacyjna (cooperative multitasking):
zadanie samo oddaje sterowanie. Wątki są wywłaszczane przez system w dowolnym momencie, korutyny nie.

Konsekwencje:
- między dwoma `await` kod korutyny wykonuje się bez przerwy, więc prosty `licznik += 1` bez `await` w środku
  nie wymaga blokady,
- jedno zadanie, które długo liczy albo woła blokującą funkcję, zatrzymuje **wszystkie** pozostałe.

:::code_output{id=obiekt-korutyny}
code: |
  import asyncio

  async def policz():
      return 42

  async def main():
      x = policz()
      print(type(x).__name__)
      print(await x)

  asyncio.run(main())
answer: |
  coroutine
  42
distractors: ["int\n42", "42\n42", "coroutine\ncoroutine"]
why: "Wywołanie funkcji `async def` tworzy obiekt korutyny i nie wykonuje jej ciała. Dopiero `await` uruchamia korutynę i daje jej wynik."
:::

:::code_output{id=przeplatanie}
code: |
  import asyncio

  kolejnosc = []

  async def krok(nazwa):
      kolejnosc.append(nazwa + "1")
      await asyncio.sleep(0)
      kolejnosc.append(nazwa + "2")

  async def main():
      await asyncio.gather(krok("a"), krok("b"))
      print(" ".join(kolejnosc))

  asyncio.run(main())
answer: "a1 b1 a2 b2"
distractors: ["a1 a2 b1 b2", "b1 b2 a1 a2", "a1 b1 b2 a2"]
why: "`await asyncio.sleep(0)` oddaje sterowanie pętli. Zadanie a zatrzymuje się po a1, pętla uruchamia b do b1, potem wraca do a i następnie do b. Przełączenie zachodzi tylko na `await`."
:::

## Kilka zadań naraz: gather i create_task

Samo `await` jedno po drugim wykonuje korutyny **po kolei**: `await pobierz(a)` i `await pobierz(b)` trwają tyle,
co suma obu. Żeby czekały równocześnie, trzeba je uruchomić jako **zadania** (Task):

```python
wyniki = await asyncio.gather(pobierz(a), pobierz(b))   # lista wyników w kolejności argumentów

t = asyncio.create_task(pobierz(a))   # startuje „w tle” przy najbliższym await
...
wynik = await t
```

Dokumentacja każe **trzymać referencję** do zadania z `create_task` (np. w zmiennej albo zbiorze), bo pętla
trzyma tylko słabe referencje i zadanie bez innych odwołań może zniknąć w trakcie działania.

:::code_output{id=gather-kolejnosc}
code: |
  import asyncio

  async def zadanie(nazwa, s):
      print("start", nazwa)
      await asyncio.sleep(s)
      print("koniec", nazwa)
      return nazwa

  async def main():
      print(await asyncio.gather(zadanie("A", 0.2), zadanie("B", 0.1)))

  asyncio.run(main())
answer: |
  start A
  start B
  koniec B
  koniec A
  ['A', 'B']
distractors: ["start A\nkoniec A\nstart B\nkoniec B\n['A', 'B']", "start A\nstart B\nkoniec B\nkoniec A\n['B', 'A']"]
why: "Oba zadania startują i czekają równocześnie, więc krótsze B kończy się pierwsze. `gather` zwraca jednak wyniki w kolejności argumentów, a nie ukończenia."
:::

## TaskGroup i błędy

Co, gdy jedno z zadań rzuci wyjątek?
- `gather(...)` domyślnie przekazuje **pierwszy** wyjątek do czekającego, ale **nie anuluje** pozostałych zadań.
  Z `return_exceptions=True` wyjątki trafiają na listę wyników zamiast być rzucone.
- `asyncio.TaskGroup` (od 3.11) to zalecany, bezpieczniejszy sposób: gdy jedno zadanie padnie, grupa **anuluje
  pozostałe**, czeka na nie i rzuca `ExceptionGroup` ze wszystkimi błędami. Łapie się je przez `except*`.

```python
async with asyncio.TaskGroup() as tg:
    t1 = tg.create_task(pobierz(a))
    t2 = tg.create_task(pobierz(b))
# tutaj oba zadania są zakończone
print(t1.result(), t2.result())
```

To jest **współbieżność strukturalna** (structured concurrency): żadne zadanie nie „ucieka” poza blok, który
je uruchomił.

:::code_output{id=gather-return-exceptions}
code: |
  import asyncio

  async def ok(n):
      await asyncio.sleep(0.1)
      return n

  async def zle():
      await asyncio.sleep(0.05)
      raise ValueError("zle")

  async def main():
      wyniki = await asyncio.gather(ok(1), zle(), ok(3), return_exceptions=True)
      print([type(w).__name__ for w in wyniki])

  asyncio.run(main())
answer: "['int', 'ValueError', 'int']"
distractors: ["ValueError: zle", "['int', 'int']", "['int', 'NoneType', 'int']"]
why: "Z `return_exceptions=True` wyjątek jest zwracany jako element listy na swojej pozycji, a pozostałe zadania kończą się normalnie."
:::

:::quiz_single{id=taskgroup-blad}
question: "W `async with asyncio.TaskGroup() as tg` uruchomiono trzy zadania. Drugie rzuca `ValueError` po 0.1 s, pozostałe trwałyby po 5 s. Co się stanie?"
options:
  - {text: "Grupa anuluje dwa pozostałe zadania i po wyjściu z bloku rzuca ExceptionGroup z ValueError", correct: true}
  - {text: "Pozostałe zadania kończą się po 5 s, potem leci sam ValueError", correct: false, why: "Tak mniej więcej zachowuje się `gather` bez anulowania. TaskGroup anuluje resztę od razu."}
  - {text: "Błąd jest ignorowany, a wynik zadania to None", correct: false, why: "TaskGroup nigdy nie połyka wyjątków. Nawet jeden błąd trafia do ExceptionGroup."}
  - {text: "Program zawiesza się, bo anulowane zadania nie mogą się zakończyć", correct: false, why: "Anulowanie wrzuca CancelledError do zadania w miejscu `await`, więc kończy się ono przy najbliższym punkcie oczekiwania."}
explanation: "TaskGroup realizuje zasadę „wszystko albo nic”: błąd jednego zadania anuluje rodzeństwo, a wyjątki są zbierane w ExceptionGroup (obsługa przez `except*`)."
:::

## Timeouty i anulowanie

Każde wywołanie sieciowe potrzebuje **timeoutu**. W asyncio (od 3.11):

```python
try:
    async with asyncio.timeout(2.0):
        dane = await pobierz(url)
except TimeoutError:
    dane = None
```

Starszy odpowiednik to `await asyncio.wait_for(pobierz(url), 2.0)`. Od 3.11 `asyncio.TimeoutError` jest po prostu
wbudowanym `TimeoutError`.

Timeout działa przez **anulowanie** (cancellation): do zadania w miejscu `await` wrzucany jest wyjątek
`asyncio.CancelledError`. Od 3.8 dziedziczy on po `BaseException`, a nie po `Exception`, właśnie po to, żeby
zwykłe `except Exception` go nie połykało. Jeśli łapiesz `CancelledError`, np. żeby posprzątać, rzuć go dalej.

:::code_output{id=timeout}
code: |
  import asyncio

  async def wolne():
      await asyncio.sleep(1)
      return "ok"

  async def main():
      try:
          async with asyncio.timeout(0.1):
              print(await wolne())
      except TimeoutError:
          print("timeout")

  asyncio.run(main())
answer: "timeout"
distractors: ["ok", "timeout\nok"]
why: "Po 0.1 s `asyncio.timeout` anuluje oczekiwanie wewnątrz bloku i zamienia anulowanie na `TimeoutError` przy wyjściu z bloku. `print` w środku nie zdąży się wykonać."
:::

## Dwie najczęstsze pułapki

**Blokujące wywołanie w korutynie.** `time.sleep`, `requests.get`, synchroniczny sterownik bazy, ciężkie
obliczenia: wszystko to zatrzymuje pętlę zdarzeń, a z nią każde inne zadanie. Rozwiązania: biblioteka
asynchroniczna (np. `httpx` albo `aiohttp` zamiast `requests`), a dla kodu, którego nie da się zmienić,
`await asyncio.to_thread(funkcja, arg)`, które wykonuje funkcję w osobnym wątku. Obliczenia CPU przenosi się
do puli procesów.

**Zapomniane `await`.** Wywołanie korutyny bez `await` tylko tworzy obiekt i nic nie wykonuje. Python wypisze
ostrzeżenie `RuntimeWarning: coroutine '...' was never awaited`, ale program działa dalej. Tryb debug
(`PYTHONASYNCIODEBUG=1` albo `asyncio.run(main(), debug=True)`) dodatkowo zgłasza wolne wywołania blokujące
pętlę.

Do limitu równoległości służy `asyncio.Semaphore(n)` używany jako `async with sem:` wokół wywołania.

:::code_output{id=blokujace-sleep}
code: |
  import asyncio, time

  async def zly(n):
      time.sleep(0.2)
      return n

  async def main():
      start = time.perf_counter()
      await asyncio.gather(*(zly(i) for i in range(5)))
      print(round(time.perf_counter() - start, 1))

  asyncio.run(main())
answer: "1.0"
distractors: ["0.2", "0.0", "0.4"]
why: "`time.sleep` blokuje cały wątek pętli zdarzeń, więc pięć zadań wykonuje się po kolei: 5 x 0.2 s. Z `await asyncio.sleep(0.2)` całość trwałaby ok. 0.2 s."
:::

:::find_bug{id=zapomniane-await}
question: "Program wypisuje `[]` zamiast `['zapisane']`. Która linia?"
code: |
  import asyncio

  async def zapisz(dane):
      await asyncio.sleep(0.01)
      dane.append("zapisane")

  async def main():
      dane = []
      zapisz(dane)
      print(dane)

  asyncio.run(main())
bug_lines: [9]
fix: "`await zapisz(dane)`."
why: "Bez `await` powstaje tylko obiekt korutyny, którego nikt nie wykonuje. Python wypisuje na stderr `RuntimeWarning: coroutine 'zapisz' was never awaited`, a `print` pokazuje pustą listę."
:::

## Kiedy co

| Sytuacja | Narzędzie |
|---|---|
| dużo I/O, kod i biblioteki synchroniczne (`requests`, Django ORM) | wątki (`ThreadPoolExecutor`) |
| tysiące równoczesnych połączeń, biblioteki async, serwer typu FastAPI | asyncio |
| obliczenia w czystym Pythonie na wielu rdzeniach | procesy (`ProcessPoolExecutor`) |
| obliczenia w wątkach i wszystkie zależności wspierają free-threading | build free-threaded (3.14+), po pomiarach |
| ciężkie obliczenia numeryczne | NumPy i podobne (zwalniają GIL w C) |

Dlaczego asyncio skaluje się lepiej niż wątki przy tysiącach połączeń: zadanie to mały obiekt w pamięci, a wątek
systemowy ma własny stos i koszt przełączania w jądrze. Ceną jest „zarażanie”: jedna funkcja `async` wymusza
`async` w całym łańcuchu wywołań, a wszystkie biblioteki po drodze muszą być nieblokujące.

:::match{id=kiedy-co}
question: "Dopasuj problem do najlepszego narzędzia (domyślny build CPythona)"
pairs:
  - {left: "Websocket-gateway z 20 000 otwartych połączeń", right: "asyncio"}
  - {left: "Skrypt pobierający 300 plików przez requests", right: "ThreadPoolExecutor"}
  - {left: "Kompresja 500 plików w czystym Pythonie", right: "ProcessPoolExecutor"}
  - {left: "Wywołanie starej, blokującej biblioteki z kodu async", right: "asyncio.to_thread"}
explanation: "Kluczowe pytania: czy praca czeka, czy liczy, ile jest równoczesnych zadań i czy biblioteki są asynchroniczne."
:::

## Sprawdź się

:::true_false{id=cancelled-exception}
statement: "Blok `except Exception:` w korutynie złapie `asyncio.CancelledError`, więc anulowanie zadania może zostać przypadkiem połknięte."
answer: false
why: "Od Pythona 3.8 `CancelledError` dziedziczy po `BaseException`, a nie po `Exception`, właśnie żeby `except Exception` go nie łapało. Połknąć anulowanie można dopiero przez gołe `except:`, `except BaseException` albo jawne `except CancelledError` bez ponownego `raise`."
:::

:::quiz_multi{id=blokuje-petle}
question: "Które wywołania wewnątrz `async def` zablokują pętlę zdarzeń (i wszystkie inne zadania) na czas ich trwania?"
options:
  - {text: "`requests.get(url)`", correct: true, why: "requests jest synchroniczne: wątek pętli czeka na sieć."}
  - {text: "`await asyncio.sleep(1)`", correct: false, why: "To oddaje sterowanie pętli. Inne zadania działają w tym czasie."}
  - {text: "`sum(i * i for i in range(10**8))`", correct: true, why: "Długie obliczenie bez żadnego `await` trzyma pętlę przez cały czas liczenia."}
  - {text: "`await asyncio.to_thread(requests.get, url)`", correct: false, why: "Blokujące wywołanie wykonuje się w osobnym wątku, a korutyna czeka na nie przez `await`."}
  - {text: "`time.sleep(1)`", correct: true, why: "Usypia cały wątek, a w nim pętlę zdarzeń."}
:::

:::cloze{id=luka-async}
text: "Funkcja `async def` po wywołaniu zwraca obiekt {{c1::korutyny}}. Zadania przełączają się tylko w miejscach {{c2::await}}, dlatego taka wielozadaniowość nazywa się {{c3::kooperacyjna}}."
accept: {c1: ["coroutine", "korutyna"], c2: ["await", "awaitów"], c3: ["kooperacyjną", "cooperative"]}
explanation: "W wątkach przełączenie może nastąpić w dowolnym miejscu (wywłaszczanie), w asyncio tylko na `await`."
:::

:::flashcard{id=fiszka-async-vs-watki}
front: "Czym asyncio różni się od wątków? (odpowiedź na rozmowę)"
back: "asyncio: jeden wątek, pętla zdarzeń, przełączanie tylko na `await` (kooperacyjnie), tanie zadania, więc tysiące połączeń; wymaga bibliotek nieblokujących. Wątki: przełącza system w dowolnym momencie (potrzebne blokady), działa z kodem synchronicznym, każdy wątek ma własny stos. Żadne z nich nie przyspiesza obliczeń CPU w domyślnym buildzie z GIL."
:::

## Praktyka

Zadania robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.
W pierwszym piszesz asynchroniczne pobieranie z limitem i timeoutem na każde zapytanie. W drugim zapytanie
„zabezpieczone” (hedged request): wysyłasz je do kilku replik i bierzesz pierwszą dobrą odpowiedź, a resztę
anulujesz. Tak duże serwisy ograniczają opóźnienia w ogonie (tail latency).

:::task{ref=tasks/t1-pobierz-async}
:::

:::task{ref=tasks/t2-najszybsza-replika}
:::

### Po angielsku (2 min, na głos)

Wyjaśnij, kiedy wybierasz asyncio. Zwroty: *"asyncio is single-threaded concurrency with an event loop"*,
*"tasks only switch at await points"*, *"a blocking call stalls the whole loop, so I'd use to_thread"*,
*"I'd bound concurrency with a semaphore and put a timeout on every network call"*.
