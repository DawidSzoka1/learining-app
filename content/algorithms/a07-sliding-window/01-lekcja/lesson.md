---
id: a07-sliding-window.l01
title: "Przesuwane okno (sliding window)"
estimated_minutes: 75
objectives:
  - "Rozróżniam okno o stałej długości i okno o zmiennej długości i wiem, kiedy które zastosować"
  - "Piszę zmienne okno z jasno określonym stanem, warunkiem poprawności i miejscem aktualizacji wyniku"
  - "Wyjaśniam, dlaczego okno daje O(n), i zauważam ukryte koszty: wycinki, sum w pętli, list.pop(0)"
---

**Cel lekcji:** umieć liczyć coś dla ciągłych fragmentów listy albo tekstu bez liczenia każdego fragmentu od
zera.

## Teoria

**Sliding window** to odmiana two pointers. Patrzysz na ciągły fragment danych od indeksu `lewo` do `prawo`
(okno). Przesuwasz prawy brzeg, żeby dołożyć element, i lewy brzeg, żeby jakiś usunąć. Stan okna (suma,
licznik znaków, zbiór) aktualizujesz o jeden element naraz, zamiast liczyć go od nowa. Każdy element raz
wchodzi do okna i raz z niego wychodzi, więc całość to O(n), a nie O(n · k) albo O(n²).

Gdzie to spotkasz: średnia krocząca w monitoringu (np. ostatnie 5 minut), rate limiting, wykrywanie
anomalii w strumieniu zdarzeń, okno kontekstu przy dzieleniu dokumentu na kawałki (chunking).

Dwa rodzaje okna:
- **stałe okno:** długość `k` jest dana. Przy każdym kroku jeden element wchodzi z prawej, jeden wychodzi
  z lewej.
- **zmienne okno:** rozszerzasz okno w prawo, a gdy przestaje spełniać warunek, zwężasz je z lewej, aż
  znowu będzie poprawne. Wynik aktualizujesz, gdy okno jest poprawne.

Ogólny szablon zmiennego okna:

```python
lewo = 0
for prawo in range(len(dane)):
    # 1. dołóż dane[prawo] do stanu okna
    while okno_niepoprawne():
        # 2. usuń dane[lewo] ze stanu okna
        lewo += 1
    # 3. okno dane[lewo:prawo + 1] jest poprawne, zaktualizuj wynik
    #    (długość okna to prawo - lewo + 1)
```

| Podejście | Czas | Uwaga |
|---|---|---|
| sprawdzenie każdego fragmentu od zera | O(n²) albo O(n³) | punkt wyjścia na rozmowie |
| stałe okno, aktualizacja sumy | O(n) | |
| zmienne okno | O(n) | `lewo` i `prawo` przechodzą dane najwyżej raz |
| `sum(lista[i:i + k])` w pętli | O(n · k) | ukryta pętla w wycinku i w `sum` |

Rzeczy do zapamiętania:
- Okno działa dla **ciągłych** fragmentów (subarray, substring). Jeśli zadanie pozwala wybierać elementy
  z przerwami (subsequence), to inny problem.
- Zmienne okno z sumą wymaga zwykle liczb nieujemnych. Gdy są ujemne, dołożenie elementu może zmniejszyć sumę
  i reguła „zwężaj, gdy za dużo” przestaje działać.
- Stan okna trzymaj w czymś, co aktualizuje się w O(1): liczba, `dict` z licznikami, `set`, `deque`.
- Przed kodem ustal: co jest stanem okna, kiedy okno jest niepoprawne i w którym miejscu aktualizujesz wynik.
- Uważaj na długość: okno od `lewo` do `prawo` włącznie ma `prawo - lewo + 1` elementów.

## Sprawdź się

:::quiz_single{id=kiedy-okno}
question: "Które zadanie NIE nadaje się na przesuwane okno?"
options:
  - {text: "Najdłuższy rosnący podciąg, w którym wolno pomijać elementy", correct: true, why: "Elementy mogą być rozrzucone z przerwami (subsequence), więc nie tworzą ciągłego okna. To zadanie na programowanie dynamiczne."}
  - {text: "Największa suma 5 kolejnych pomiarów", correct: false, why: "Ciągły fragment o stałej długości: klasyczne stałe okno."}
  - {text: "Najkrótszy ciągły fragment dodatnich liczb o sumie co najmniej 100", correct: false, why: "Ciągły fragment, liczby dodatnie: zmienne okno działa."}
  - {text: "Najdłuższy fragment napisu bez powtórzonych liter", correct: false, why: "Ciągły fragment i warunek, który da się naprawić, zwężając okno z lewej."}
:::

:::quiz_single{id=czas-sum-wycinek}
question: "Jaka jest złożoność czasowa tej funkcji dla listy o n elementach i okna k?"
code: |
  def najlepsze(a, k):
      return max(sum(a[i:i + k])
                 for i in range(len(a) - k + 1))
language: python
options:
  - {text: "O(n · k)", correct: true, why: "Okien jest n - k + 1, a każdy wycinek i `sum` przechodzą k elementów. Dla k ≈ n/2 to O(n²)."}
  - {text: "O(n)", correct: false, why: "Jedna pętla w kodzie nie znaczy O(n). Wycinek i `sum` to ukryte pętle po k elementach."}
  - {text: "O(n log k)", correct: false, why: "Nic tu nie dzieli danych na pół. Każde okno jest sumowane od zera."}
explanation: "Stałe okno: `suma += a[i] - a[i - k]` daje O(n) niezależnie od k."
:::

:::quiz_single{id=czas-zmienne-okno}
question: "Liczby w `a` są nieujemne. Jaka jest łączna złożoność czasowa tego kodu?"
code: |
  lewo = suma = wynik = 0
  for prawo in range(len(a)):
      suma += a[prawo]
      while suma > limit:
          suma -= a[lewo]
          lewo += 1
      wynik = max(wynik, prawo - lewo + 1)
language: python
options:
  - {text: "O(n)", correct: true, why: "`lewo` tylko rośnie i nie przekroczy n, więc wszystkie obroty `while` razem to najwyżej n. Do tego n obrotów `for`."}
  - {text: "O(n²)", correct: false, why: "Pojedyncze `while` może zrobić wiele kroków, ale `lewo` nigdy się nie cofa. Łączna liczba kroków `while` to najwyżej n."}
  - {text: "O(n · limit)", correct: false, why: "Wartość `limit` wpływa tylko na to, kiedy zwężamy okno, a nie na liczbę kroków."}
:::

:::quiz_single{id=czas-pop-zero}
question: "Kod trzyma k ostatnich pomiarów ze strumienia n pomiarów. Jaka jest złożoność czasowa?"
code: |
  okno = []
  for t in pomiary:
      okno.append(t)
      if len(okno) > k:
          okno.pop(0)
language: python
options:
  - {text: "O(n · k)", correct: true, why: "`pop(0)` przesuwa wszystkie k elementów listy o jedno miejsce. Robisz to prawie n razy."}
  - {text: "O(n)", correct: false, why: "Tak byłoby z `collections.deque` i `popleft()`, które usuwa z początku w O(1)."}
  - {text: "O(n + k)", correct: false, why: "Koszt usunięcia z początku listy zależy od jej długości i płacisz go przy każdym kroku, a nie raz."}
explanation: "Do okna, które zmniejszasz z lewej, używaj `deque(maxlen=k)` albo `deque` z `popleft()`."
:::

:::quiz_single{id=pamiec-zbior-znakow}
question: "Napis `s` ma długość n i składa się z liter z alfabetu o rozmiarze A. Ile dodatkowej pamięci zajmuje ten kod?"
code: |
  def najdluzsza(s):
      w = set()
      lewo = wynik = 0
      for prawo, z in enumerate(s):
          while z in w:
              w.remove(s[lewo])
              lewo += 1
          w.add(z)
          wynik = max(wynik, prawo - lewo + 1)
      return wynik
language: python
options:
  - {text: "O(min(n, A))", correct: true, why: "Zbiór trzyma znaki okna, a okno nie ma powtórzeń. Ma więc najwyżej A elementów i najwyżej n."}
  - {text: "O(1)", correct: false, why: "Zbiór rośnie razem z oknem. O(1) byłoby tylko przy z góry ustalonym, małym alfabecie, i to też warto powiedzieć na głos."}
  - {text: "O(n²)", correct: false, why: "Nie zapisujemy wszystkich fragmentów, tylko znaki bieżącego okna."}
:::

:::code_output{id=stale-okno-sumy}
code: |
  a = [2, 1, 5, 1, 3, 2]
  k = 3
  s = sum(a[:k])
  wyniki = [s]
  for i in range(k, len(a)):
      s += a[i] - a[i - k]
      wyniki.append(s)
  print(wyniki)
answer: "[8, 7, 9, 6]"
distractors: ["[8, 7, 9, 6, 5]", "[8, 9, 9, 6]", "[2, 3, 8, 7]"]
why: "Okien o długości 3 w liście 6 elementów jest 6 - 3 + 1 = 4. Kolejne sumy: 2+1+5 = 8, 8+1-2 = 7, 7+3-1 = 9, 9+2-5 = 6."
:::

:::find_bug{id=lewo-cofa-sie}
question: "Najdłuższy fragment bez powtórzeń. Dla `[1, 2, 3, 1, 2, 4]` funkcja zwraca dobry wynik 4, ale dla `[1, 2, 2, 1, 3]` zwraca 4 zamiast 3. Gdzie jest błąd?"
code: |
  def najdluzsza(tokeny):
      ostatni = {}
      lewo = wynik = 0
      for prawo, t in enumerate(tokeny):
          if t in ostatni:
              lewo = ostatni[t] + 1
          ostatni[t] = prawo
          wynik = max(wynik, prawo - lewo + 1)
      return wynik
bug_lines: [5]
fix: "if t in ostatni and ostatni[t] >= lewo:"
why: "Słownik pamięta też wystąpienia sprzed okna. Przy drugim `1` (indeks 3) `lewo` cofa się z 2 na 1, więc okno `[2, 2, 1, 3]` zawiera powtórkę. Lewy brzeg okna może się tylko przesuwać w prawo."
:::

:::find_bug{id=anagram-zera}
question: "Pozycje anagramów wzoru w tekście. Dla `\"abab\"` i `\"ab\"` wynik jest dobry (`[0, 1, 2]`), ale dla `\"cbaebabacd\"` i `\"abc\"` funkcja zwraca `[0]` zamiast `[0, 6]`. Gdzie jest błąd?"
code: |
  def anagramy(tekst, wzor):
      m = len(wzor)
      potrzebne = {}
      for z in wzor:
          potrzebne[z] = potrzebne.get(z, 0) + 1
      okno, wynik = {}, []
      for prawo, z in enumerate(tekst):
          okno[z] = okno.get(z, 0) + 1
          if prawo >= m:
              okno[tekst[prawo - m]] -= 1
          if prawo >= m - 1 and okno == potrzebne:
              wynik.append(prawo - m + 1)
      return wynik
bug_lines: [10]
fix: "po zmniejszeniu licznika usuń klucz, gdy spadnie do 0 (if okno[stary] == 0: del okno[stary])"
why: "Litera `e`, która wypadła z okna, zostaje w słowniku z licznikiem 0. Słownik `{'c': 1, 'b': 1, 'a': 1, 'e': 0}` nie jest równy `{'a': 1, 'b': 1, 'c': 1}`, więc okno `bac` na pozycji 6 nie przechodzi porównania. W `\"abab\"` nie ma obcych liter, dlatego tam błąd nie wychodzi."
:::

:::true_false{id=ujemne-liczby}
statement: "Zmienne okno „rozszerzaj w prawo, zwężaj z lewej, gdy suma przekroczy limit” działa poprawnie także wtedy, gdy w liście są liczby ujemne."
answer: false
why: "Przy liczbach ujemnych dołożenie elementu może zmniejszyć sumę, a usunięcie z lewej może ją zwiększyć. Zwężanie przestaje być bezpieczne: można odrzucić początek, który razem z dalszymi ujemnymi liczbami dałby dobry fragment. Wtedy używa się sum prefiksowych."
:::

:::cloze{id=dlugosc-okna}
text: "Okno od indeksu lewo do indeksu prawo, oba włącznie, ma {{c1::prawo - lewo + 1}} elementów."
accept: {c1: ["prawo-lewo+1", "prawo − lewo + 1", "1 + prawo - lewo"]}
explanation: "Sprawdź na przykładzie: okno od 2 do 2 ma jeden element, a 2 - 2 + 1 = 1."
:::

:::match{id=rodzaj-okna}
question: "Dopasuj zadanie do podejścia."
pairs:
  - {left: "Średnia z ostatnich 5 minut monitoringu", right: "stałe okno"}
  - {left: "Najkrótszy fragment dodatnich liczb o sumie co najmniej progu", right: "zmienne okno"}
  - {left: "Najdłuższy podciąg rosnący z przerwami", right: "to nie jest zadanie na okno"}
explanation: "Gdy długość fragmentu jest dana, okno jest stałe. Gdy szukasz najkrótszego albo najdłuższego fragmentu spełniającego warunek, okno jest zmienne. Gdy wolno pomijać elementy, fragment nie jest ciągły i okno nie pasuje."
:::

:::flashcard{id=trzy-pytania}
front: "Jakie trzy rzeczy ustalasz, zanim napiszesz zmienne okno?"
back: "1) Co jest stanem okna (suma, licznik, słownik, zbiór). 2) Kiedy okno jest niepoprawne, czyli kiedy zwężasz z lewej. 3) W którym miejscu aktualizujesz wynik: po zwężeniu (najdłuższe poprawne okno) albo w trakcie zwężania (najkrótsze okno spełniające warunek)."
:::


## Praktyka

Zadania robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.
Limit: 25 min na zadanie. Najpierw rozpisz przykład na kartce, potem pisz kod.

:::task{ref=tasks/t1-najlepsze-okno}
:::

:::task{ref=tasks/t2-najdluzsza-seria-roznych}
:::

:::task{ref=tasks/t3-najkrotszy-fragment}
:::

:::task{ref=tasks/t4-filtruj-zadania}
:::

:::task{ref=tasks/t5-pozycje-anagramow}
:::

:::task{ref=tasks/t6-najdluzsza-seria-z-tolerancja}
:::

## Do zeszytu

- Czym różni się okno o stałej długości od okna o zmiennej długości?
- Dlaczego zmienne okno jest O(n), mimo że w środku pętli `for` jest pętla `while`?
- Dlaczego `sum(lista[i:i + k])` w pętli nie jest O(n)?
- Kiedy zmienne okno z sumą przestaje działać i dlaczego?

### Po rozwiązaniu zadań
- Zadanie 4: co dokładnie trzymasz w oknie i dlaczego odrzucone żądania tam nie trafiają?
- Zadanie 5: jak sprawdzasz, czy okno jest anagramem wzoru, bez liczenia liter okna od nowa przy każdym
  przesunięciu?

## Po angielsku (2 min, na głos)

Wyjaśnij rozwiązanie zadania 2. Zwroty: *"I keep a window that contains no duplicates"*, *"When the new element
is already in the window, I move the left pointer forward"*, *"Each element enters and leaves the window at
most once, so it's linear time"*.
