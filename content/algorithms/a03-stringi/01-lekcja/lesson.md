---
id: a03-stringi.l01
title: "Stringi"
estimated_minutes: 75
objectives:
  - "Wiem, że `str` jest niezmienny, i buduję wynik przez listę + `\"\".join`"
  - "Znam koszty operacji na napisach (wycinek, `+`, `in`, porównanie)"
  - "Rozwiązuję zadania na napisach dwoma indeksami i rozszerzaniem od środka"
---

**Cel lekcji:** wiedzieć, ile kosztują operacje na tekście w Pythonie, i rozwiązać pierwsze 2 zadania na stringach.

## Teoria

**String** (`str`) to ciąg znaków, który jest **niezmienny (immutable)**. Nie da się podmienić jednego znaku
w miejscu. Każda „zmiana” tworzy nowy string, czyli kopiuje znaki.

Co z tego wynika:
- `s[0] = "x"` kończy się błędem `TypeError`.
- `s + t` buduje nowy string: O(len(s) + len(t)).
- `wynik += znak` w pętli po n znakach może kosztować razem O(n²), bo każdy krok może kopiować to, co już jest.
  (CPython czasem to optymalizuje, ale to szczegół implementacji, na którym nie wolno polegać.)
- Poprawny wzorzec: zbieraj kawałki do listy i na końcu zrób `"".join(kawalki)`. Razem O(n).

| Operacja | Koszt | Uwaga |
|---|---|---|
| `s[i]`, `len(s)` | O(1) | |
| `s[a:b]` | O(b − a) | wycinek to kopia |
| `s + t` | O(len(s) + len(t)) | nowy string |
| `"".join(lista)` | O(łączna długość) | jedno kopiowanie |
| `s == t` | O(n) | porównuje znak po znaku |
| `podciag in s`, `s.find(x)` | zwykle O(n); na rozmowie przyjmij O(n · m) | n to długość `s`, m to długość szukanego; dokładny najgorszy przypadek zależy od wersji Pythona |
| `s.split()`, `s.lower()`, `s.strip()`, `s[::-1]` | O(n) | każda zwraca nowy obiekt |
| `ord(znak)`, `chr(liczba)` | O(1) | znak ↔ numer w Unicode |

Rzeczy do zapamiętania:
- Jeśli musisz zmieniać pojedyncze znaki, zamień tekst na listę: `list(s)`, a na końcu `"".join(...)`.
- Wycinek w pętli (`s[i:]` w każdym obrocie) to ukryte O(n²). Często wystarczy sam indeks.
- Porównanie `a < b` na stringach jest leksykograficzne: `"10" < "9"` daje `True`. Liczby porównuj jako `int`.
- Przydatne metody: `isalnum()`, `isdigit()`, `isalpha()`, `lower()`, `split()`, `strip()`, `startswith()`.
- Na rozmowie zapytaj o alfabet: same małe litery ASCII czy dowolny Unicode? Od tego zależą przypadki brzegowe.

## Sprawdź się

:::code_output{id=niezmienny}
code: |
  s = "kot"
  try:
      s[0] = "m"
  except TypeError:
      print("TypeError")
  print(s)
answer: |
  TypeError
  kot
distractors: ["mot", "TypeError\nmot", "kot"]
why: "Napisu nie da się zmienić w miejscu. Żeby dostać „mot”, trzeba zbudować nowy napis: `'m' + s[1:]`."
:::

:::quiz_single{id=join}
question: "Budujesz wynik z n kawałków. Który sposób gwarantuje O(n) łącznie (n = łączna długość)?"
options:
  - {text: "Dopisywać kawałki do listy, a na końcu `\"\".join(lista)`", correct: true, why: "`join` liczy łączną długość i kopiuje każdy znak raz."}
  - {text: "`wynik = wynik + kawalek` w pętli", correct: false, why: "Każde `+` może kopiować cały dotychczasowy wynik: razem O(n²)."}
  - {text: "`wynik = f\"{wynik}{kawalek}\"` w pętli", correct: false, why: "To też tworzy nowy napis z kopią poprzedniego w każdym kroku."}
:::

:::code_output{id=porownanie-napisow}
code: |
  print("10" < "9", 10 < 9)
answer: "True False"
distractors: ["False False", "True True", "False True"]
why: "Napisy porównuje się znak po znaku: '1' < '9', więc „10” < „9”. Liczby z tekstu najpierw zamień na `int`."
:::

:::quiz_single{id=wycinek-w-petli}
question: "Jaka jest złożoność czasowa tej funkcji dla napisu długości n?"
code: |
  def ile_a(s):
      if not s:
          return 0
      return (s[0] == "a") + ile_a(s[1:])
options:
  - {text: "O(n²)", correct: true, why: "Każde wywołanie kopiuje wycinek `s[1:]` (n−1, n−2, … znaków), razem ok. n²/2. Do tego głębokość rekurencji n (dla dużych n: RecursionError)."}
  - {text: "O(n)", correct: false, why: "Wywołań jest n, ale każde robi kopię wycinka długości O(n)."}
  - {text: "O(n log n)", correct: false}
explanation: "Ukryte koszty wycinków to częsty błąd na rozmowach. Wystarczy przekazywać indeks zamiast wycinka."
:::

:::true_false{id=isdigit-pulapka}
statement: "`'²'.isdigit()` zwraca `True`, więc `isdigit()` nie wystarcza, gdy chcesz przepuszczać tylko cyfry 0–9."
answer: true
why: "`isdigit()` uznaje też inne znaki cyfr z Unicode (np. indeks górny ²). Dla ASCII sprawdzaj `'0' <= c <= '9'`."
:::

:::cloze{id=srodki-palindromow}
text: "W metodzie rozszerzania od środka napis długości n ma {{c1::2n - 1}} możliwych środków palindromu: n znaków i n − 1 miejsc między znakami."
accept: {c1: ["2n-1", "2*n-1", "2n − 1"]}
explanation: "Środek w znaku daje palindromy nieparzystej długości, środek między znakami: parzystej. Każde rozszerzanie to O(n), razem O(n²)."
:::

:::code_output{id=split-bez-arg}
code: |
  print("  a  b ".split(), "  a  b ".split(" "))
answer: "['a', 'b'] ['', '', 'a', '', 'b', '']"
distractors: ["['a', 'b'] ['a', 'b']", "['', 'a', 'b', ''] ['a', 'b']", "['a', 'b'] ['', 'a', 'b', '']"]
why: "`split()` bez argumentu dzieli po dowolnych ciągach białych znaków i pomija puste. `split(' ')` dzieli po każdej pojedynczej spacji, więc zostawia puste napisy."
:::

:::match{id=koszty-str}
question: "Dopasuj operację na napisie długości n do kosztu."
pairs:
  - {left: "`s[i]`", right: "O(1)"}
  - {left: "`s[a:b]`", right: "O(b − a), bo to kopia"}
  - {left: "`s[::-1]`", right: "O(n)"}
  - {left: "`len(s)`", right: "O(1), długość jest zapamiętana"}
explanation: "Każda operacja, która zwraca nowy napis, kopiuje jego znaki."
:::

:::flashcard{id=pytaj-o-alfabet}
front: "Jakie pytanie zadać na rozmowie przed zadaniem na napisach?"
back: "O alfabet i zakres danych: tylko małe litery ASCII czy dowolny Unicode? Czy liczy się wielkość liter, spacje, interpunkcja? Jaka maksymalna długość? Od tego zależy np. tablica 26 liczników zamiast słownika."
:::


## Praktyka

Zadania robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.
Limit: 25 min na zadanie. Najpierw rozpisz przykład na kartce, potem pisz kod.

:::task{ref=tasks/t1-czy-palindrom}
:::

:::task{ref=tasks/t2-skompresuj}
:::

:::task{ref=tasks/t3-wspolny-poczatek}
:::

:::task{ref=tasks/t4-porownaj-wersje}
:::

:::task{ref=tasks/t5-najdluzszy-palindrom}
:::

:::task{ref=tasks/t6-liczba-z-tekstu}
:::

## Do zeszytu

- Co znaczy, że string jest niezmienny, i jaki ma to wpływ na koszt operacji?
- Dlaczego `wynik += znak` w pętli może dać O(n²), a `"".join(lista)` daje O(n)?
- Ile kosztuje wycinek `s[a:b]` i dlaczego?
- Dlaczego `"10" < "9"` daje `True`?

### Po rozwiązaniu zadań
- W zadaniu 5: ile jest możliwych „środków” palindromu w tekście o długości n i dlaczego nie n?
- W zadaniu 6: jak z kolejnych cyfr zbudować liczbę bez `int()`?

## Po angielsku (2 min, na głos)

Wyjaśnij rozwiązanie zadania 2. Przydatne zwroty: *"Strings are immutable in Python, so each concatenation
creates a new string"*, *"I collect the parts in a list and join them at the end"*, *"I'm assuming the input
contains only letters, is that correct?"*.
