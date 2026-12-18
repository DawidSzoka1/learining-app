---
id: a01-zlozonosc-tablice.l01
title: "Złożoność O(n) i tablice"
estimated_minutes: 75
objectives:
  - "Liczę złożoność czasową i pamięciową prostego kodu (O(1), O(log n), O(n), O(n log n), O(n²))"
  - "Wiem, które operacje na liście Pythona są tanie, a które kosztują O(n)"
  - "Rozwiązuję zadania na listach w jednym przejściu i z sumami prefiksowymi"
---

**Cel lekcji:** umieć powiedzieć, ile kroków wykonuje Twój kod, i rozwiązać pierwsze 2 zadania na listach.

## Teoria

**Złożoność (Big O)** mówi, jak rośnie liczba kroków, gdy rosną dane. Nie liczymy sekund, tylko kształt
wzrostu.

| Zapis | Znaczenie | Przykład w Pythonie |
|---|---|---|
| O(1) | stała liczba kroków | `lista[5]`, `lista.append(x)`, `x in zbior` |
| O(log n) | dane dzielone na pół w każdym kroku | binary search |
| O(n) | jedno przejście po danych | pętla `for`, `x in lista`, `sum(lista)`, `max(lista)` |
| O(n log n) | sortowanie | `sorted(lista)` |
| O(n²) | pętla w pętli | porównanie każdego elementu z każdym |

Zasady liczenia:
- Stałe pomijasz: dwa przejścia po liście to nadal O(n).
- Liczy się najgorszy składnik: O(n² + n) to O(n²).
- Pętla w pętli mnoży: n × n = O(n²).
- **Złożoność pamięciowa** to dodatkowa pamięć, której używasz. Nowa lista wielkości wejścia to O(n), kilka
  zmiennych to O(1).

**Lista w Pythonie** to tablica dynamiczna: elementy leżą obok siebie w pamięci.
- Dostęp po indeksie i `append` na końcu: O(1).
- `insert(0, x)` i `pop(0)`: O(n), bo wszystko trzeba przesunąć.
- `x in lista`: O(n), bo trzeba przejrzeć elementy po kolei.
- Wycinek `lista[a:b]` tworzy kopię: O(b − a).

## Sprawdź się

:::quiz_single{id=petla-w-petli}
question: "Jaka jest złożoność czasowa tego kodu?"
code: |
  for i in range(n):
      for j in range(i):
          licznik += 1
options:
  - {text: "O(n²)", correct: true, why: "Wewnętrzna pętla wykonuje się 0 + 1 + … + (n−1) = n(n−1)/2 razy. Stałe pomijamy, zostaje n²."}
  - {text: "O(n)", correct: false, why: "Wewnętrzna pętla nie ma stałej długości: rośnie razem z i."}
  - {text: "O(n log n)", correct: false, why: "Nic tu nie dzieli danych na pół."}
  - {text: "O(n²/2), to coś innego niż O(n²)", correct: false, why: "W notacji O stałe (także 1/2) się pomija."}
:::

:::quiz_single{id=dwie-petle}
question: "Dwie osobne pętle po tej samej liście, jedna po drugiej (nie zagnieżdżone). Złożoność?"
options:
  - {text: "O(n)", correct: true, why: "n + n = 2n, a stałą 2 pomijamy."}
  - {text: "O(n²)", correct: false, why: "Mnożymy tylko pętle zagnieżdżone; kolejne pętle się dodaje."}
  - {text: "O(2n), czyli więcej niż O(n)", correct: false, why: "O(2n) i O(n) to ta sama klasa."}
:::

:::quiz_single{id=dzielenie-na-pol}
question: "Ile razy (rzędu) wykona się ta pętla dla dużego n?"
code: |
  while n > 1:
      n //= 2
options:
  - {text: "O(log n)", correct: true, why: "Każdy krok dzieli n na pół, więc po k krokach zostaje n/2^k. Koniec, gdy 2^k ≈ n, czyli k ≈ log₂ n."}
  - {text: "O(n)", correct: false, why: "n maleje dwukrotnie w każdym kroku, a nie o 1."}
  - {text: "O(n/2)", correct: false, why: "To byłoby, gdyby n malało o 2 w każdym kroku."}
:::

:::match{id=koszty-operacji}
question: "Dopasuj operację do złożoności czasowej (lista ma n elementów)."
pairs:
  - {left: "`lista[i]`", right: "O(1)"}
  - {left: "`x in lista`", right: "O(n)"}
  - {left: "`sorted(lista)`", right: "O(n log n)"}
  - {left: "`lista.insert(0, x)`", right: "O(n), bo przesuwa wszystkie elementy"}
explanation: "Lista w Pythonie to tablica dynamiczna: indeks wskazuje miejsce w pamięci od razu, ale wstawienie na początek wymaga przesunięcia reszty."
:::

:::true_false{id=pop-koniec}
statement: "`lista.pop()` (bez argumentu) ma złożoność O(1), a `lista.pop(0)` ma O(n)."
answer: true
why: "Zdjęcie ostatniego elementu niczego nie przesuwa. Zdjęcie pierwszego wymaga przesunięcia n−1 elementów o jedno miejsce. Do kolejki FIFO używa się `collections.deque`."
:::

:::quiz_single{id=pamiec-comprehension}
question: "Jaka jest dodatkowa złożoność pamięciowa `podwojone = [x * 2 for x in lista]`?"
options:
  - {text: "O(n)", correct: true, why: "Powstaje nowa lista z n elementami."}
  - {text: "O(1)", correct: false, why: "O(1) byłoby przy zmianie listy w miejscu, np. pętlą po indeksach."}
  - {text: "O(log n)", correct: false, why: "Wynik ma tyle elementów co wejście."}
:::

:::cloze{id=prefiksy}
text: "Gdy `prefiks[0] = 0` i `prefiks[i + 1] = prefiks[i] + a[i]`, suma `a[l..r]` (włącznie) to prefiks[ {{c1::r + 1}} ] − prefiks[ {{c2::l}} ]."
accept: {c1: ["r+1"]}
explanation: "`prefiks[k]` to suma pierwszych k elementów. Suma od l do r to „pierwsze r+1” minus „pierwsze l”. Po jednorazowym O(n) każde pytanie kosztuje O(1)."
:::

:::code_output{id=alias-listy}
code: |
  a = [1, 2, 3]
  b = a
  b.append(4)
  print(len(a))
answer: "4"
distractors: ["3", "błąd", "None"]
why: "`b = a` nie kopiuje listy, tylko daje drugą nazwę temu samemu obiektowi. Dlatego funkcja, która zmienia listę „w miejscu”, zmienia listę wywołującego."
:::

:::code_output{id=range-krok}
code: |
  print(list(range(0, 10, 3)))
answer: "[0, 3, 6, 9]"
distractors: ["[0, 3, 6]", "[3, 6, 9]", "[0, 3, 6, 9, 12]"]
why: "`range(start, stop, krok)` zatrzymuje się przed `stop`. 9 < 10, więc 9 jeszcze jest, a 12 już nie."
:::

:::find_bug{id=kadane-zero}
question: "Funkcja ma zwrócić największą sumę ciągłego, niepustego fragmentu. Dla `[-3, -1, -2]` powinna dać `-1`. Gdzie jest błąd?"
code: |
  def najlepsza_passa(z):
      najlepsza = 0
      biezaca = 0
      for x in z:
          biezaca = max(x, biezaca + x)
          najlepsza = max(najlepsza, biezaca)
      return najlepsza
bug_lines: [2]
fix: "najlepsza = z[0]  (albo float('-inf')); osobno obsłuż pustą listę"
why: "Startowe 0 wygrywa z każdą sumą ujemną, więc dla samych ujemnych wychodzi 0, czyli suma pustego fragmentu, a fragment ma być niepusty."
:::

:::flashcard{id=append-zamortyzowane}
front: "Dlaczego mówi się, że `append` jest O(1) „zamortyzowane”?"
back: "Zwykle dopisanie to O(1). Gdy w zarezerwowanym miejscu brakuje wolnego slotu, lista kopiuje się do większego bloku (O(n)), ale rezerwuje zapas proporcjonalny do rozmiaru. Kopiowanie zdarza się więc rzadko i średnio na jeden `append` wychodzi stały koszt."
:::

:::flashcard{id=czas-vs-pamiec}
front: "Czym różni się złożoność czasowa od pamięciowej?"
back: "Czasowa mówi, jak rośnie liczba kroków wraz z rozmiarem danych. Pamięciowa mówi, ile **dodatkowej** pamięci (poza wejściem) potrzebuje algorytm. Kilka zmiennych to O(1), nowa lista długości n to O(n)."
:::


## Praktyka

Zadania robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.
Limit: 25 min na zadanie. Najpierw rozpisz przykład na kartce, potem pisz kod.

:::task{ref=tasks/t1-dwa-najlepsze}
:::

:::task{ref=tasks/t2-sumy-w-zakresach}
:::

:::task{ref=tasks/t3-usun-duplikaty}
:::

:::task{ref=tasks/t4-podziel-na-kawalki}
:::

:::task{ref=tasks/t5-najlepsza-passa}
:::

:::task{ref=tasks/t6-przesun-w-prawo}
:::

## Do zeszytu

- Co mierzy Big O, a czego nie mierzy?
- Dlaczego `x in lista` jest O(n), a `lista[i]` jest O(1)?
- Czym różni się złożoność czasowa od pamięciowej?
- Dlaczego `insert(0, x)` kosztuje O(n), a `append(x)` O(1)?

### Po rozwiązaniu zadań
- Na czym polega prefix sums i kiedy się opłaca?
- Jak w zadaniu 5 zdecydować, czy opłaca się przedłużać dotychczasowy okres, czy zacząć nowy?

## Po angielsku (2 min, na głos)

Wyjaśnij rozwiązanie zadania 1. Przydatne zwroty: *"I iterate over the list once"*, *"I keep track of the two
largest values"*, *"The time complexity is O(n) and the space complexity is O(1)"*.
