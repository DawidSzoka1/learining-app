---
id: i01-zadania-algorytmiczne.l02
title: "Kod, testowanie na sucho i co robić, gdy utkniesz"
estimated_minutes: 35
objectives:
  - "Piszę kod na rozmowie czytelnie i komentuję na głos, co robię"
  - "Testuję kod na sucho: przechodzę przykład linia po linii i sprawdzam przypadki brzegowe"
  - "Wiem, jak zachować się, gdy utknę, i jak korzystać z podpowiedzi rekrutera"
  - "Ćwiczę zadania w sposób, który przygotowuje do prawdziwej rozmowy"
sources:
  - title: "Tech Interview Handbook: Coding interview prep"
    url: "https://www.techinterviewhandbook.org/coding-interview-prep/"
    kind: article
  - title: "Python: collections (Counter, defaultdict, deque)"
    url: "https://docs.python.org/3/library/collections.html"
    kind: docs
  - title: "Python: heapq"
    url: "https://docs.python.org/3/library/heapq.html"
    kind: docs
---
## Krok 4: pisanie kodu
Gdy podejście jest uzgodnione, piszesz kod. Kilka zasad, które robią różnicę:

- **Mów, co piszesz**, ale nie czytaj kodu znak po znaku. Wystarczy: „teraz pętla po elementach, w zbiorze
  trzymam to, co już widziałem”.
- **Nazwy zmiennych** mają mówić, co przechowują: `widziane`, `najlepszy`, `lewy`, a nie `x1`, `tmp2`.
- **Funkcje pomocnicze**: jeśli fragment jest oczywisty, ale długi (np. sprawdzenie, czy pole jest
  w granicach planszy), wydziel go i powiedz „tę funkcję dopiszę na końcu”. Rekruter zwykle się zgodzi.
- **Nie wymyślaj od nowa biblioteki standardowej**, chyba że rekruter o to prosi. W Pythonie warto znać na
  pamięć: `collections.Counter`, `defaultdict`, `deque`, `heapq`, `bisect`, sortowanie z `key=`.
- **Język**: wybierz ten, w którym piszesz najpewniej. Python jest zwięzły, co na rozmowie pomaga. Jeśli
  stanowisko lub firma wymagają konkretnego języka, dowiesz się tego od rekrutera.

:::code_output{id=counter}
question: "Co wypisze ten kod?"
code: |
  from collections import Counter
  c = Counter("abracadabra")
  print(c.most_common(2))
answer: "[('a', 5), ('b', 2)]"
distractors: ["[('a', 5), ('r', 2)]", "[('a', 5)]", "{'a': 5, 'b': 2}"]
why: "`a` występuje 5 razy, a `b` i `r` po 2. Dokumentacja Pythona mówi, że elementy o równych licznikach są zwracane w kolejności pierwszego wystąpienia, a `b` pojawia się wcześniej niż `r`."
:::

## Krok 5: testowanie na sucho
Po napisaniu kodu **nie mów „gotowe”**. Sam go sprawdź, zanim zrobi to rekruter. Na wielu rozmowach kodu nie
da się uruchomić, więc testujesz w głowie i na ekranie:

1. Weź mały przykład z kroku 2 i przejdź kod **linia po linii**, zapisując wartości zmiennych w komentarzu.
2. Sprawdź przypadki brzegowe: pusta lista, jeden element, odpowiedź na końcu.
3. Powiedz złożoność czasową i pamięciową gotowego kodu.

Najczęstsze błędy, których szukasz:
- **o jeden za daleko** (off-by-one): `range(len(a))` przy dostępie do `a[i + 1]`, `<` zamiast `<=`
  w wyszukiwaniu binarnym,
- **ostatni element nieobsłużony**: pętla kończy się, zanim wynik dla ostatniego fragmentu zostanie
  uwzględniony,
- **złe wartości początkowe**: `najlepszy = 0`, gdy wszystkie liczby mogą być ujemne,
- **modyfikacja listy w trakcie iteracji po niej**.

Znaleziony błąd to nie porażka. Kandydat, który sam go wyłapie i poprawi, wypada lepiej niż ten, któremu
błąd wskaże rekruter.

:::find_bug{id=off-by-one}
question: "Funkcja ma sprawdzić, czy lista jest posortowana niemalejąco. W której linii jest błąd?"
code: |
  def czy_posortowana(a):
      for i in range(len(a)):
          if a[i] > a[i + 1]:
              return False
      return True
bug_lines: [2]
fix: "for i in range(len(a) - 1):"
why: "Dla ostatniego `i` wyrażenie `a[i + 1]` wychodzi poza listę. Dla `[1, 2, 3]` funkcja zgłasza `IndexError: list index out of range`. Po poprawce zwraca `True` dla `[1, 2, 3]` i dla `[]`, a `False` dla `[2, 1]`."
:::

:::code_output{id=ostatni-fragment}
question: "Funkcja ma zwrócić długość najdłuższego fragmentu jednakowych liczb. Co wypisze dla `[1, 2, 2, 2]`?"
code: |
  def najdluzszy(a):
      if not a:
          return 0
      best, cur = 1, 1
      for i in range(1, len(a)):
          if a[i] == a[i - 1]:
              cur += 1
          else:
              best = max(best, cur)
              cur = 1
      return best

  print(najdluzszy([1, 2, 2, 2]))
answer: "1"
distractors: ["3", "4", "0"]
why: "`best` jest aktualizowane tylko przy zmianie liczby. Fragment `2, 2, 2` kończy się razem z listą, więc nigdy nie trafia do `best`. Poprawka: `return max(best, cur)`. Ten błąd wychodzi dopiero na przypadku brzegowym „najdłuższy fragment na końcu”."
:::

## Gdy utkniesz
Utknięcie zdarza się każdemu. Liczy się, co wtedy robisz.

- **Nie milcz.** Powiedz, co wiesz: „Mam O(n²). Wąskim gardłem jest wewnętrzna pętla, szukam sposobu,
  żeby sprawdzać to szybciej”. Rekruter może wtedy pomóc.
- **Wróć do przykładów.** Rozwiąż mały przykład ręcznie i zastanów się, jak Ty to zrobiłeś. Często to,
  co robisz w głowie, jest właśnie algorytmem.
- **Przejdź po technikach**: sortowanie, hash mapa, dwa wskaźniki, przesuwane okno, kopiec, BFS/DFS,
  programowanie dynamiczne. Przy każdej zapytaj, czy pasuje.
- **Uprość problem**: rozwiąż go dla posortowanych danych albo bez jednego warunku, a potem wróć
  do pełnej wersji.
- **Korzystaj z podpowiedzi.** Podpowiedź to nie porażka, a zignorowanie jej to błąd. Powtórz ją własnymi
  słowami i pokaż, jak zmienia Twój plan.

Jeśli zostało mało czasu, a lepszego pomysłu nie ma, zapytaj, czy możesz napisać rozwiązanie siłowe.
Działający, przetestowany kod O(n²) jest wart więcej niż niedokończony kod O(n).

:::quiz_single{id=podpowiedz}
question: "Rekruter mówi: „A gdybyś najpierw posortował dane?”. Co jest najlepszą reakcją?"
options:
  - {text: "Zastanowić się na głos, co daje posortowanie, np. sąsiedztwo równych elementów albo dwa wskaźniki, i jak zmienia złożoność", correct: true}
  - {text: "Zignorować uwagę i dalej rozwijać własny pomysł, żeby pokazać samodzielność", correct: false, why: "Podpowiedź zwykle oznacza, że obecny kierunek jest trudny albo błędny. Zignorowanie jej to jeden z najczęstszych błędów."}
  - {text: "Przeprosić i poprosić o pełne rozwiązanie", correct: false, why: "Podpowiedź ma Cię naprowadzić, a nie zakończyć zadanie. Pokaż, że umiesz ją wykorzystać."}
explanation: "Rekruter ocenia też współpracę. Dobre wykorzystanie podpowiedzi to pozytywny sygnał."
:::

:::true_false{id=silowe-na-koniec}
statement: "Gdy do końca rozmowy zostało 10 minut, a lepszego pomysłu nie ma, lepiej zostawić niedokończony kod optymalnego rozwiązania niż napisać działające rozwiązanie siłowe."
answer: false
why: "Działające i przetestowane rozwiązanie siłowe pokazuje umiejętność pisania poprawnego kodu. Niedokończony kod nie pokazuje, że cokolwiek działa. Najlepiej zapytać rekrutera, czy może pisać wersję siłową."
:::

## Czas i inne formaty
Orientacyjny podział rozmowy trwającej 45 minut (to nie reguła, tylko punkt odniesienia do ćwiczeń):
kilka minut na zrozumienie i przykłady, około 10 minut na podejście, około 20 minut na kod i kilka minut
na testy i złożoność. Jeśli po kwadransie nie masz pomysłu, powiedz to i poproś o wskazówkę.

Spotkasz też inne formaty niż rozmowa na żywo:
- **Test online** (online assessment): zadania rozwiązywane samodzielnie w przeglądarce w ograniczonym czasie,
  sprawdzane automatycznie testami. Tu nikt nie słucha Twojego rozumowania, więc liczą się poprawność,
  przypadki brzegowe i wydajność.
- **Zadanie domowe** (take-home): większe zadanie na kilka godzin lub dni. Oceniana jest też jakość kodu,
  testy i opis.

Który format Cię czeka, dowiesz się z opisu procesu albo od rekrutera. Jeśli nie wiesz, zapytaj.

:::quiz_single{id=test-online}
question: "Czym w przygotowaniu różni się test online od rozmowy na żywo?"
options:
  - {text: "W teście online nikt nie słyszy rozumowania, więc o wyniku decydują poprawność kodu, przypadki brzegowe i wydajność sprawdzane testami", correct: true}
  - {text: "Test online jest zawsze łatwiejszy, więc nie trzeba się do niego przygotowywać", correct: false, why: "Trudność zależy od firmy i zadania. Automatyczne testy bywają bezlitosne dla pominiętych przypadków brzegowych."}
  - {text: "W teście online liczy się głównie komunikacja z rekruterem", correct: false, why: "W teście online zwykle nie ma rekrutera. Komunikacja jest kluczowa na rozmowie na żywo."}
explanation: "Na teście online sam jesteś dla siebie rekruterem: sam dopytujesz treść (czytając ją uważnie), sam wypisujesz przypadki brzegowe i sam testujesz."
:::

## Jak ćwiczyć
Rozwiązanie 300 zadań w milczeniu przygotowuje gorzej niż mniejsza liczba zadań przećwiczonych tak,
jak wygląda rozmowa. Plan na każde zadanie:

1. Ustaw stoper na 30–45 minut.
2. **Mów na głos**, nawet do pustego pokoju: pytania, przykłady, rozwiązanie siłowe, lepsze, kod.
3. Pisz kod bez uruchamiania, potem przetestuj go na sucho. Dopiero na końcu uruchom testy.
4. Po zadaniu zapisz w jednym zdaniu **wzorzec**, np. „hash mapa: szukam dopełnienia do celu”.
5. Wróć do zadania za kilka dni i rozwiąż je od zera. Powtórki działają lepiej niż jednorazowe przeczytanie
   rozwiązania (patrz ścieżka „Jak się uczyć”).

Co kilka tygodni zrób **próbną rozmowę** z kolegą: jedna osoba prowadzi i podpowiada, druga rozwiązuje.
Zamieńcie się rolami. Rola rekrutera uczy, czego on potrzebuje od kandydata.

## Sprawdź się

:::match{id=bledy}
question: "Dopasuj błąd do przypadku testowego, który najszybciej go wykryje."
explanation: "Przypadki brzegowe z kroku 2 to gotowy zestaw testów. Każdy celuje w inną typową pomyłkę."
pairs:
  - {left: "Pętla nie uwzględnia ostatniego fragmentu", right: "odpowiedź na samym końcu danych"}
  - {left: "Wartość początkowa `najlepszy = 0`", right: "wszystkie liczby ujemne"}
  - {left: "Dostęp do `a[i + 1]` w pętli do `len(a)`", right: "dowolna niepusta lista"}
  - {left: "Brak obsługi braku danych", right: "pusta lista"}
:::

:::quiz_multi{id=utkniecie}
question: "Utknąłeś na rozmowie. Które działania pomagają?"
options:
  - {text: "Powiedzieć na głos, co już masz i gdzie jest problem", correct: true}
  - {text: "Rozwiązać mały przykład ręcznie i obserwować, co robisz", correct: true}
  - {text: "Przejrzeć po kolei znane techniki i sprawdzić, czy któraś pasuje", correct: true}
  - {text: "Poczekać w milczeniu, aż rekruter sam podpowie", correct: false, why: "Rekruter nie wie, gdzie utknąłeś, i nie widzi Twojego rozumowania. Milczenie marnuje czas obu stron."}
:::

:::order{id=testowanie}
question: "Ułóż kroki sprawdzania kodu po jego napisaniu."
explanation: "Najpierw zwykły przykład, bo łapie błędy logiki, potem przypadki brzegowe, a na końcu złożoność gotowego kodu."
steps:
  - "Przejdź mały przykład linia po linii, zapisując wartości zmiennych"
  - "Sprawdź przypadki brzegowe: pusta lista, jeden element, odpowiedź na końcu"
  - "Popraw znalezione błędy i powiedz, co zmieniłeś"
  - "Podaj złożoność czasową i pamięciową"
:::

:::flashcard{id=testowanie-flash}
front: "Cztery najczęstsze błędy, których szukasz przy testowaniu na sucho"
back: "1) O jeden za daleko (indeks poza listą, `<` zamiast `<=`). 2) Nieobsłużony ostatni fragment po pętli. 3) Złe wartości początkowe (np. 0, gdy liczby mogą być ujemne). 4) Modyfikacja listy podczas iteracji po niej."
:::
