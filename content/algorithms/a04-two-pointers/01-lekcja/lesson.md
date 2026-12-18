---
id: a04-two-pointers.l01
title: "Dwa wskaźniki (two pointers)"
estimated_minutes: 75
objectives:
  - "Rozpoznaję trzy odmiany dwóch wskaźników: z dwóch końców, wolny i szybki, po dwóch sekwencjach"
  - "Uzasadniam na głos regułę przesuwania wskaźników (dlaczego niczego nie pomijam)"
  - "Zamieniam O(n²) na O(n) czasu przy O(1) pamięci"
---

**Cel lekcji:** umieć przejść po danych dwoma indeksami naraz i zastąpić tym pętlę w pętli.

## Teoria

**Two pointers** to technika, w której trzymasz dwa indeksy i przesuwasz je według prostej reguły. Każdy
indeks przechodzi dane najwyżej raz, więc całość to O(n) zamiast O(n²). „Wskaźnik” w Pythonie to zwykła
zmienna z indeksem.

Trzy główne odmiany:

| Odmiana | Jak chodzą indeksy | Typowe użycie |
|---|---|---|
| z dwóch końców | `lewy` od początku, `prawy` od końca, idą do siebie | dane posortowane, symetria, odwracanie |
| wolny i szybki | oba od początku, `szybki` czyta, `wolny` wskazuje miejsce zapisu | filtrowanie i przestawianie w miejscu |
| po dwóch sekwencjach | `i` po pierwszej, `j` po drugiej | łączenie i porównywanie dwóch list |

| Podejście | Czas | Pamięć |
|---|---|---|
| każda para, pętla w pętli | O(n²) | O(1) |
| słownik albo zbiór | O(n) | O(n) |
| two pointers | O(n), ewentualnie plus O(n log n) na sortowanie | O(1) |

Rzeczy do zapamiętania:
- Technika wymaga **porządku w danych**. Najczęściej dane są posortowane albo sam je sortujesz. Wtedy wiesz,
  że ruch w prawo zwiększa wartość, a ruch w lewo zmniejsza.
- Przed kodem ustal regułę: **co pozwala przesunąć który wskaźnik** i dlaczego niczego przez to nie pomijasz.
  Na rozmowie powiedz to na głos.
- Ustal warunek pętli: `lewy < prawy` (elementy muszą być różne) czy `lewy <= prawy` (mogą się spotkać).
- Po pętli sprawdź, czy w którejś sekwencji nie zostały nieobsłużone elementy.
- Zysk względem słownika to pamięć: O(1) zamiast O(n).

## Sprawdź się

:::quiz_single{id=warunek-uzycia}
question: "Kiedy technika „dwa wskaźniki z dwóch końców” do szukania pary o sumie działa poprawnie?"
options:
  - {text: "Gdy dane są posortowane, bo wtedy wiadomo, w którą stronę przesunąć wskaźnik", correct: true}
  - {text: "Zawsze, kolejność danych nie ma znaczenia", correct: false, why: "Bez porządku ruch wskaźnika nie mówi nic o tym, czy suma rośnie, czy maleje."}
  - {text: "Tylko gdy wszystkie liczby są dodatnie", correct: false, why: "Znak liczb nie ma znaczenia, liczy się posortowanie."}
:::

:::quiz_single{id=suma-za-mala}
question: "Lista jest posortowana rosnąco. `a[lewy] + a[prawy]` jest mniejsze od celu. Co robisz?"
options:
  - {text: "`lewy += 1`", correct: true, why: "Tylko zwiększenie lewego elementu może zwiększyć sumę. `a[lewy]` z żadnym elementem ≤ `a[prawy]` nie da celu, więc możesz go odrzucić."}
  - {text: "`prawy -= 1`", correct: false, why: "To zmniejszyłoby sumę, a ona już jest za mała."}
  - {text: "Przesuwasz oba wskaźniki", correct: false, why: "Mógłbyś pominąć parę z obecnym `a[prawy]`."}
:::

:::match{id=odmiany}
question: "Dopasuj zadanie do odmiany dwóch wskaźników."
pairs:
  - {left: "Usuń duplikaty z posortowanej listy w miejscu", right: "wolny i szybki"}
  - {left: "Sprawdź, czy napis jest palindromem", right: "z dwóch końców"}
  - {left: "Połącz dwie posortowane listy", right: "po dwóch sekwencjach"}
explanation: "Wolny wskaźnik pokazuje miejsce zapisu, szybki czyta. Dwa końce idą do siebie. Po dwóch sekwencjach każdy indeks ma swoją listę."
:::

:::true_false{id=zbiornik-wyzsza}
statement: "W zadaniu o największym zbiorniku warto czasem przesunąć WYŻSZĄ ścianę, bo dalej może stać jeszcze wyższa."
answer: false
why: "Wysokość wody ogranicza niższa ściana, a każdy ruch zmniejsza szerokość. Po przesunięciu wyższej ściany zbiornik ma mniejszą szerokość i co najwyżej tę samą wysokość, więc nie może być większy."
:::

:::quiz_single{id=pamiec-vs-slownik}
question: "Para o sumie w **posortowanej** liście: słownik (hash mapa) czy dwa wskaźniki?"
options:
  - {text: "Dwa wskaźniki: ten sam czas O(n), ale O(1) pamięci zamiast O(n)", correct: true}
  - {text: "Słownik: jest szybszy asymptotycznie", correct: false, why: "Oba są O(n) czasu."}
  - {text: "Bez różnicy", correct: false, why: "Różnią się pamięcią."}
:::

:::code_output{id=merge-reszta}
code: |
  a, b = [1, 5, 9], [2, 3]
  i = j = 0
  wynik = []
  while i < len(a) and j < len(b):
      if a[i] <= b[j]:
          wynik.append(a[i]); i += 1
      else:
          wynik.append(b[j]); j += 1
  print(wynik)
answer: "[1, 2, 3]"
distractors: ["[1, 2, 3, 5, 9]", "[1, 2, 3, 5]", "[1, 5, 9, 2, 3]"]
why: "Pętla kończy się, gdy jedna lista się wyczerpie. Bez `wynik += a[i:] + b[j:]` po pętli gubisz resztę (5 i 9). To częsty błąd."
:::

:::find_bug{id=trojki-duplikaty}
question: "Szukanie trójek o sumie 0 (lista `a` jest posortowana), każda trójka ma wystąpić raz. Dla `[-1, -1, 0, 1, 2]` kod zwraca `[(-1, -1, 2), (-1, 0, 1), (-1, 0, 1)]`. Gdzie jest błąd?"
code: |
  wynik = []
  for i in range(len(a) - 2):
      if i > 0 and a[i] == a[i + 1]:
          continue
      l, r = i + 1, len(a) - 1
      while l < r:
          s = a[i] + a[l] + a[r]
          if s == 0:
              wynik.append((a[i], a[l], a[r]))
              l += 1
              while l < r and a[l] == a[l - 1]:
                  l += 1
          elif s < 0:
              l += 1
          else:
              r -= 1
bug_lines: [3]
fix: "if i > 0 and a[i] == a[i - 1]:"
why: "Pomijać trzeba wartość, która już była pierwszym elementem, czyli porównywać z poprzednim. Przy porównaniu z następnym dla i = 1 warunek nie zachodzi (a[1] = -1, a[2] = 0), więc druga -1 znów jest pierwszym elementem i (-1, 0, 1) wychodzi dwa razy."
:::

:::flashcard{id=regula-na-glos}
front: "Co powiedzieć na rozmowie przed napisaniem rozwiązania dwoma wskaźnikami?"
back: "Regułę ruchu i jej uzasadnienie: „Jeśli suma jest za mała, przesuwam lewy, bo obecny lewy element z żadnym pozostałym nie da celu”. To pokazuje, że rozwiązanie jest poprawne, a nie zgadnięte."
:::


## Praktyka

Zadania robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.
Limit: 25 min na zadanie. Najpierw rozpisz przykład na kartce, potem pisz kod.

:::task{ref=tasks/t1-scal-logi}
:::

:::task{ref=tasks/t2-para-cen}
:::

:::task{ref=tasks/t3-czy-kroki-w-kolejnosci}
:::

:::task{ref=tasks/t4-kwadraty-rosnaco}
:::

:::task{ref=tasks/t5-trojki-zerowe}
:::

:::task{ref=tasks/t6-najwiekszy-zbiornik}
:::

## Do zeszytu

- Na czym polega technika two pointers i jakie ma trzy odmiany?
- Dlaczego przy dwóch wskaźnikach z dwóch końców dane zwykle muszą być posortowane?
- Co zyskujesz względem słownika, a co względem pętli w pętli?
- Skąd wiadomo, że dwa wskaźniki dają razem O(n), a nie O(n²)?

### Po rozwiązaniu zadań
- W zadaniu 2: dlaczego po przesunięciu wskaźnika nie pomijasz żadnej dobrej pary?
- W zadaniu 6: dlaczego przesuwa się wskaźnik przy niższej ścianie, a nie przy wyższej?

## Po angielsku (2 min, na głos)

Wyjaśnij rozwiązanie zadania 2. Przydatne zwroty: *"I use two pointers, one at each end"*, *"Since the array
is sorted, moving the left pointer increases the sum"*, *"Each pointer moves at most n times, so it's linear
time and constant extra space"*.
