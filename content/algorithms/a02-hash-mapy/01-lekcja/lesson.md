---
id: a02-hash-mapy.l01
title: "Hash mapy i zbiory"
estimated_minutes: 75
objectives:
  - "Wyjaśniam, dlaczego `dict` i `set` szukają średnio w O(1) i kiedy to się psuje"
  - "Zamieniam pętlę w pętli na jedno przejście ze słownikiem albo zbiorem"
  - "Dobieram klucz słownika do problemu (dopełnienie, klucz kanoniczny, prefiks)"
---

**Cel lekcji:** rozumieć, dlaczego `dict` i `set` szukają w O(1), i umieć zamienić pętlę w pętli na słownik.

## Teoria

**Hash mapa** (`dict`) przechowuje pary klucz → wartość. **Zbiór** (`set`) przechowuje same klucze.

Jak to działa:
1. Z klucza liczona jest liczba: `hash(klucz)`.
2. Ta liczba wskazuje miejsce (kubełek) w tablicy, gdzie leży wartość.
3. Dlatego szukanie nie przegląda wszystkiego, tylko idzie prosto w jedno miejsce: średnio **O(1)**.

| Operacja | `list` | `dict` / `set` |
|---|---|---|
| czy zawiera `x` | O(n) | O(1) średnio |
| dodanie | O(1) na końcu | O(1) średnio |
| usunięcie po wartości/kluczu | O(n) | O(1) średnio |
| kolejność | po indeksie | `dict`: kolejność wstawiania, `set`: brak |

Rzeczy do zapamiętania:
- **Kolizja:** dwa klucze trafiają w to samo miejsce. Python sobie z tym radzi, ale w najgorszym przypadku
  operacja kosztuje O(n). Dlatego mówi się „O(1) średnio”.
- **Klucz musi być niezmienny (hashable):** `str`, `int`, `tuple` tak, `list` i `dict` nie.
- Płacisz pamięcią: słownik z n elementami to O(n) dodatkowej pamięci.
- Typowy wzorzec: **„czy już to widziałem?”** → `set`. **„Ile razy to widziałem?”** → `dict`.
- Przydatne: `d.get(klucz, 0)`, `collections.Counter`, `collections.defaultdict`. W zadaniach najpierw napisz
  wersję na zwykłym `dict`, żeby rozumieć, co robi `Counter`.

## Sprawdź się

:::quiz_single{id=dlaczego-o1}
question: "Dlaczego `x in zbior` działa średnio w O(1), a `x in lista` w O(n)?"
options:
  - {text: "Z `hash(x)` od razu wiadomo, w którym miejscu tablicy szukać, więc nie przegląda się wszystkich elementów", correct: true}
  - {text: "Zbiór jest posortowany i używa wyszukiwania binarnego", correct: false, why: "Wtedy byłoby O(log n). `set` nie trzyma elementów w kolejności."}
  - {text: "Zbiór trzyma mniej elementów niż lista", correct: false, why: "Trzyma tyle różnych elementów, ile do niego włożysz."}
explanation: "Hash wskazuje kubełek. Przy kolizjach trzeba sprawdzić kilka miejsc, dlatego „średnio O(1)”, a w najgorszym przypadku O(n)."
:::

:::quiz_multi{id=hashowalne}
question: "Które z tych wartości mogą być kluczem w `dict`?"
options:
  - {text: "`(1, 2)`", correct: true, why: "Krotka z niezmiennych elementów jest hashowalna."}
  - {text: "`\"kot\"`", correct: true}
  - {text: "`[1, 2]`", correct: false, why: "Lista jest zmienna, więc nie ma `__hash__`: `TypeError: unhashable type: 'list'`."}
  - {text: "`frozenset({1, 2})`", correct: true, why: "Zamrożony zbiór jest niezmienny, więc hashowalny."}
  - {text: "`{1: 2}`", correct: false, why: "Słownik jest zmienny."}
:::

:::code_output{id=lista-klucz}
code: |
  d = {}
  try:
      d[[1, 2]] = "x"
  except TypeError as e:
      print("TypeError")
  else:
      print(len(d))
answer: "TypeError"
distractors: ["1", "0", "KeyError"]
why: "Lista jest zmienna, więc nie da się policzyć jej hasha. Jeśli kluczem ma być sekwencja, użyj krotki: `d[(1, 2)]`."
:::

:::code_output{id=get-domyslne}
code: |
  licznik = {}
  for s in "a b a c a".split():
      licznik[s] = licznik.get(s, 0) + 1
  print(licznik)
answer: "{'a': 3, 'b': 1, 'c': 1}"
distractors: ["{'a': 3, 'c': 1, 'b': 1}", "{'a': 1, 'b': 1, 'c': 1}", "KeyError: 'a'"]
why: "`get(s, 0)` zwraca 0 dla brakującego klucza, więc nie ma `KeyError`. Od Pythona 3.7 `dict` zachowuje kolejność wstawiania: a, b, c."
:::

:::match{id=set-czy-dict}
question: "Dopasuj pytanie w zadaniu do struktury."
pairs:
  - {left: "„Czy już widziałem ten element?”", right: "set"}
  - {left: "„Ile razy widziałem ten element?”", right: "dict element → liczba (albo Counter)"}
  - {left: "„Gdzie (pod jakim indeksem) widziałem ten element?”", right: "dict element → indeks"}
  - {left: "„Które elementy należą do tej samej grupy?”", right: "dict klucz grupy → lista elementów"}
:::

:::true_false{id=najgorszy-przypadek}
statement: "Wyszukiwanie w `dict` ma gwarantowane O(1) także w najgorszym przypadku."
answer: false
why: "Średnio O(1). Gdy wiele kluczy trafia w te same miejsca (kolizje), wyszukiwanie może kosztować O(n). Na rozmowie mów „O(1) on average”."
:::

:::quiz_single{id=klucz-anagramow}
question: "Którym kluczem pogrupujesz anagramy („kot”, „tok”, „kto”) w słowniku?"
options:
  - {text: "`''.join(sorted(slowo))`", correct: true, why: "Wszystkie anagramy po posortowaniu liter dają ten sam napis: „kot” → „kot”, „tok” → „kot”."}
  - {text: "`len(slowo)`", correct: false, why: "Tę samą długość mają też słowa, które nie są anagramami."}
  - {text: "`set(slowo)`", correct: false, why: "Zbiór jest zmienny (nie może być kluczem), a do tego gubi powtórzenia: „aab” i „ab” dałyby to samo."}
  - {text: "`hash(slowo)`", correct: false, why: "Różne słowa mają (prawie zawsze) różne hashe, więc każde trafi do osobnej grupy."}
:::

:::cloze{id=dwie-sumy}
text: "W zadaniu „para o sumie” dla liczby x szukasz w słowniku wartości {{c1::cel - x}}. Złożoność czasowa spada wtedy z O(n²) do {{c2::O(n)}}."
accept: {c1: ["cel-x", "cel − x"], c2: ["o(n)", "n"]}
:::

:::flashcard{id=kolizja}
front: "Co to jest kolizja w hash mapie?"
back: "Sytuacja, w której dwa różne klucze trafiają w to samo miejsce tablicy (ten sam kubełek albo ta sama ścieżka próbkowania). Struktura musi wtedy sprawdzić kilka miejsc, dlatego operacje są O(1) średnio, a nie zawsze."
:::

:::flashcard{id=cena-hash}
front: "Jaką cenę płacisz za O(1) w słowniku?"
back: "Pamięć: słownik z n elementami zajmuje O(n) dodatkowej pamięci (i w praktyce sporo więcej niż lista). To klasyczna wymiana pamięci na czas (*trading memory for speed*)."
:::


## Praktyka

Zadania robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.
Limit: 25 min na zadanie. Najpierw rozpisz przykład na kartce, potem pisz kod.

:::task{ref=tasks/t1-para-o-sumie}
:::

:::task{ref=tasks/t2-najczestsze-tokeny}
:::

:::task{ref=tasks/t3-zbuduj-slownik}
:::

:::task{ref=tasks/t4-grupuj-anagramy}
:::

:::task{ref=tasks/t5-najdluzszy-ciag-numerow}
:::

:::task{ref=tasks/t6-fragmenty-o-sumie}
:::

## Do zeszytu

- Jak hash mapa znajduje wartość bez przeglądania wszystkiego?
- Co to jest kolizja i dlaczego mówimy „O(1) średnio”?
- Dlaczego lista nie może być kluczem słownika?
- Kiedy `set`, kiedy `dict`, a kiedy zwykła lista?

### Po rozwiązaniu zadań
- Co było kluczem słownika w zadaniu 4 i dlaczego akurat to?
- Jak w zadaniu 5 poznać, że dana liczba jest początkiem ciągu?

## Po angielsku (2 min, na głos)

Wyjaśnij zadanie 1. Zwroty: *"I use a dictionary to look things up in constant time"*, *"The lookup is O(1) on
average"*, *"This trades memory for speed"*.
