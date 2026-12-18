---
id: a12-backtracking.l01
title: "Backtracking"
estimated_minutes: 75
objectives:
  - "\"Rozpisuję zadanie „wypisz wszystkie” jako drzewo decyzji: co jest jednym krokiem, kiedy rozwiązanie jest gotowe i co trzeba cofnąć\""
  - "\"Piszę backtracking według szablonu wybierz, zejdź, cofnij, z kopią ścieżki w wyniku i przycinaniem\""
  - "\"Szacuję liczbę wyników i czas: 2ⁿ podzbiorów, n! kolejności, wynik razy długość jednego wyniku\""
---

**Cel lekcji:** umieć wygenerować wszystkie możliwe rozwiązania krok po kroku: wybrać, zejść głębiej, cofnąć
wybór.

## Teoria

**Backtracking (przeszukiwanie z nawrotami)** to sposób na zadania typu „wypisz wszystkie” albo „czy da się
ułożyć”. Rozwiązanie budujesz po jednym kroku. W każdym kroku masz kilka możliwych wyborów. Bierzesz jeden,
idziesz dalej, a gdy wrócisz, cofasz go i próbujesz następnego.

Gdzie to spotkasz: generowanie wszystkich konfiguracji do testów, grid search hiperparametrów, łamigłówki
(sudoku, hetmany), szukanie słów na planszy, parsowanie tekstu na wiele sposobów.

Najłatwiej myśleć o tym jak o **drzewie decyzji**. Korzeń to pusty wybór. Każdy poziom to jedna decyzja.
Liść to gotowe rozwiązanie albo ślepa uliczka. Backtracking to DFS po tym drzewie. Drzewa nie budujesz
w pamięci: istnieje tylko bieżąca ścieżka.

Szablon:

```python
def wszystkie(dane):
    wynik = []
    sciezka = []

    def idz(stan):
        if gotowe(stan):
            wynik.append(list(sciezka))   # kopia, bo sciezka będzie się dalej zmieniać
            return
        for wybor in mozliwe_wybory(stan):
            if not dozwolony(wybor):
                continue                   # przycinanie (pruning)
            sciezka.append(wybor)          # wybierz
            idz(nowy_stan(stan, wybor))    # zejdź głębiej
            sciezka.pop()                  # cofnij

    idz(stan_poczatkowy)
    return wynik
```

| Co generujesz | Liczba wyników | Czas |
|---|---|---|
| wszystkie podzbiory n elementów | 2ⁿ | O(2ⁿ · n) |
| wszystkie kolejności n elementów | n! | O(n! · n) |
| wybór k z n elementów | n po k | O(C(n, k) · k) |
| ścieżki na planszy o długości L | do 4 · 3ᴸ⁻¹ z każdego pola | wykładniczy względem L |

Pamięć to zwykle O(głębokość) na stos rekurencji i ścieżkę, plus miejsce na wynik.

Rzeczy do zapamiętania:
- Każde `append` na ścieżce musi mieć swoje `pop` po powrocie. Tak samo każde „zajmij pole” musi mieć swoje
  „zwolnij pole”.
- Do wyniku dopisuj **kopię** ścieżki (`list(sciezka)`). Inaczej wszystkie wpisy wskazują na tę samą listę,
  która na końcu jest pusta.
- **Przycinanie (pruning):** jeśli już wiesz, że z bieżącego stanu nie da się dojść do rozwiązania, wracaj
  od razu. Zwykle złożoność w najgorszym razie dalej jest wykładnicza, ale w praktyce przycinanie oszczędza
  ogromną część drzewa.
- Złożoność jest wykładnicza, bo wyników jest wykładniczo dużo. Nie da się wypisać 2ⁿ podzbiorów szybciej
  niż w 2ⁿ krokach.
- Zanim zaczniesz, ustal: co jest jednym krokiem decyzji, kiedy rozwiązanie jest gotowe i co trzeba cofnąć.

## Sprawdź się

:::code_output{id=bez-kopii}
code: |
  wynik, s = [], []

  def idz(i):
      if i == 2:
          wynik.append(s)
          return
      idz(i + 1)
      s.append(i)
      idz(i + 1)
      s.pop()

  idz(0)
  print(wynik)
answer: "[[], [], [], []]"
distractors: ["[[], [1], [0], [0, 1]]", "[[0, 1], [0, 1], [0, 1], [0, 1]]", "[[]]"]
why: "Do wyniku trafiają cztery odwołania do jednej listy `s`. Po powrocie z rekurencji każde `append` ma swoje `pop`, więc na końcu `s` jest pusta i wszystkie cztery wpisy pokazują `[]`. Poprawka: `wynik.append(list(s))`."
:::

:::code_output{id=kolejnosc-wez-pomin}
code: |
  def podzbiory(e):
      wynik, s = [], []
      def idz(i):
          if i == len(e):
              wynik.append(list(s))
              return
          s.append(e[i])
          idz(i + 1)
          s.pop()
          idz(i + 1)
      idz(0)
      return wynik

  print(podzbiory([1, 2]))
answer: "[[1, 2], [1], [2], []]"
distractors: ["[[], [1], [2], [1, 2]]", "[[], [2], [1], [1, 2]]", "[[1, 2], [2], [1], []]"]
why: "Ta wersja najpierw bierze element, a dopiero potem go pomija. Pierwszy liść to „weź 1, weź 2”, ostatni to „pomiń 1, pomiń 2”. Kolejność wyników zależy od kolejności decyzji w kodzie, dlatego testy zwykle porównują posortowane wyniki."
:::

:::quiz_single{id=czas-podzbiory}
question: "Jaki jest czas tej funkcji dla n elementów?"
code: |
  def podzbiory(e):
      wynik, s = [], []
      def idz(i):
          if i == len(e):
              wynik.append(list(s))
              return
          idz(i + 1)
          s.append(e[i])
          idz(i + 1)
          s.pop()
      idz(0)
      return wynik
options:
  - {text: "O(2ⁿ · n)", correct: true, why: "Drzewo decyzji ma 2ⁿ liści, po jednym na podzbiór. W każdym liściu `list(s)` kopiuje do n elementów."}
  - {text: "O(2ⁿ)", correct: false, why: "Tyle jest wyników, ale każdy trzeba skopiować, a kopia kosztuje O(długość), czyli do n."}
  - {text: "O(n²)", correct: false, why: "Samych wyników jest 2ⁿ, a nie da się wypisać 2ⁿ list w mniej niż 2ⁿ krokach."}
  - {text: "O(n!)", correct: false, why: "n! to liczba kolejności. Tu każdy element ma tylko dwie możliwości: jest albo go nie ma."}
:::

:::quiz_single{id=pamiec-podzbiory}
question: "Ile dodatkowej pamięci zużywa ta sama funkcja `podzbiory`, nie licząc listy `wynik`?"
code: |
  def idz(i):
      if i == len(e):
          wynik.append(list(s))
          return
      idz(i + 1)
      s.append(e[i])
      idz(i + 1)
      s.pop()
options:
  - {text: "O(n)", correct: true, why: "Rekurencja ma najwyżej n + 1 poziomów, a lista `s` najwyżej n elementów. Drzewo decyzji nie istnieje w pamięci, jest tylko bieżąca ścieżka."}
  - {text: "O(2ⁿ)", correct: false, why: "Tyle węzłów ma całe drzewo decyzji, ale DFS trzyma naraz tylko jedną ścieżkę od korzenia."}
  - {text: "O(1)", correct: false, why: "Każdy poziom rekurencji to ramka na stosie wywołań, a poziomów jest n + 1."}
:::

:::quiz_single{id=czas-kolejnosci}
question: "Jaki jest czas tej funkcji dla n różnych elementów?"
code: |
  def kolejnosci(e):
      wynik, s = [], []
      uzyty = [False] * len(e)
      def idz():
          if len(s) == len(e):
              wynik.append(list(s))
              return
          for i in range(len(e)):
              if not uzyty[i]:
                  uzyty[i] = True
                  s.append(e[i])
                  idz()
                  s.pop()
                  uzyty[i] = False
      idz()
      return wynik
options:
  - {text: "O(n! · n)", correct: true, why: "Jest n! liści, a w każdym kopia listy długości n. Węzły wewnętrzne też robią pętlę po n elementach, ale jest ich nie więcej niż około e · n!, więc całość to O(n! · n)."}
  - {text: "O(2ⁿ · n)", correct: false, why: "2ⁿ to liczba podzbiorów. Kolejności jest n!, a to rośnie dużo szybciej (dla n = 10: 1024 wobec 3 628 800)."}
  - {text: "O(nⁿ)", correct: false, why: "Tyle byłoby bez tablicy `uzyty`, gdy na każdej pozycji próbujesz każdy element i odrzucasz powtórzenia dopiero na końcu."}
:::

:::quiz_single{id=pamiec-wynik-kolejnosci}
question: "Ile pamięci zajmuje sama lista zwrócona przez `kolejnosci(e)` dla n różnych elementów?"
code: |
  wynik = kolejnosci(list(range(n)))
options:
  - {text: "O(n! · n)", correct: true, why: "Wynik ma n! list i każda ma n elementów. Dla n = 10 to ponad 36 mln odwołań, więc już samo przechowanie wyniku ogranicza, jak duże n ma sens."}
  - {text: "O(n)", correct: false, why: "O(n) to pamięć robocza (rekurencja i bieżąca ścieżka). Wynik jest dużo większy."}
  - {text: "O(n!)", correct: false, why: "Wyników jest n!, ale każdy to osobna lista długości n."}
:::

:::find_bug{id=nie-odznacza}
question: "Funkcja ma zwrócić wszystkie kolejności. Dla `[1, 2, 3]` zwraca tylko `[[1, 2, 3]]` zamiast sześciu list. W której linii jest błąd?"
code: |
  def kolejnosci(e):
      wynik, s = [], []
      uzyty = [False] * len(e)
      def idz():
          if len(s) == len(e):
              wynik.append(list(s))
              return
          for i in range(len(e)):
              if uzyty[i]:
                  continue
              uzyty[i] = True
              s.append(e[i])
              idz()
              s.pop()
              uzyty[i] = True
      idz()
      return wynik
bug_lines: [15]
fix: "uzyty[i] = False"
why: "Cofnięcie wyboru musi cofnąć oba zapisy: zdjąć element ze ścieżki i odznaczyć go jako wolny. Tu element zostaje oznaczony na zawsze, więc po pierwszej pełnej kolejności żaden element nie jest już dostępny."
:::

:::find_bug{id=start-od-zera}
question: "Funkcja ma zwrócić różne zestawy maszyn (posortowane rosnąco) o sumie `cel`. Dla `moce = [2, 3]` i `cel = 7` zwraca `[[2, 2, 3], [2, 3, 2], [3, 2, 2]]` zamiast `[[2, 2, 3]]`. W której linii jest błąd?"
code: |
  def dobor(moce, cel):
      moce = sorted(moce)
      wynik, zestaw = [], []
      def idz(start, reszta):
          if reszta == 0:
              wynik.append(list(zestaw))
              return
          for i in range(start, len(moce)):
              if moce[i] > reszta:
                  break
              zestaw.append(moce[i])
              idz(0, reszta - moce[i])
              zestaw.pop()
      idz(0, cel)
      return wynik
bug_lines: [12]
fix: "idz(i, reszta - moce[i])"
why: "Po wybraniu `moce[i]` kolejne maszyny muszą mieć indeks ≥ i. Start od 0 pozwala wrócić do mniejszych mocy, więc ten sam zestaw powstaje w każdej kolejności, a zestawy nie są rosnące. `i + 1` też byłoby błędem: zabrania wzięcia tego samego typu drugi raz."
:::

:::true_false{id=drzewo-w-pamieci}
statement: "Backtracking najpierw buduje w pamięci całe drzewo decyzji, a potem je przegląda."
answer: false
why: "Drzewo decyzji jest tylko sposobem myślenia. W pamięci jest bieżąca ścieżka i stos rekurencji, czyli O(głębokość), plus to, co zapisujesz do wyniku."
:::

:::cloze{id=ile-wynikow}
text: "Dla 4 flag jest {{c1::16}} możliwych zestawów, a 4 testy można ustawić w {{c2::24}} kolejnościach."
accept: {c1: ["2^4", "2⁴"], c2: ["4!"]}
explanation: "Podzbiorów jest 2ⁿ, bo każdy element jest albo go nie ma: 2⁴ = 16. Kolejności jest n!: 4 · 3 · 2 · 1 = 24."
:::

:::order{id=szablon}
question: "Ułóż kroki jednego wywołania funkcji backtrackingu w kolejności."
steps:
  - "Jeśli rozwiązanie jest gotowe, dopisz kopię ścieżki do wyniku i wróć"
  - "Weź kolejny możliwy wybór"
  - "Pomiń go, jeśli jest niedozwolony (przycinanie)"
  - "Dopisz wybór do ścieżki"
  - "Wywołaj funkcję rekurencyjnie dla nowego stanu"
  - "Cofnij wybór: zdejmij go ze ścieżki"
explanation: "Wybierz, zejdź, cofnij. Sprawdzenie „gotowe” jest pierwsze, bo inaczej funkcja próbowałaby dalszych wyborów po skończonym rozwiązaniu. Cofnięcie jest ostatnie, żeby następny wybór w pętli zaczynał od tego samego stanu."
:::


## Praktyka

Zadania robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.
Limit: 25 min na zadanie. Najpierw rozpisz przykład na kartce, potem pisz kod.

:::task{ref=tasks/t1-zestawy-flag}
:::

:::task{ref=tasks/t2-wszystkie-kolejnosci}
:::

:::task{ref=tasks/t3-dobor-maszyn}
:::

:::task{ref=tasks/t4-poprawne-nawiasy}
:::

:::task{ref=tasks/t5-slowo-na-planszy}
:::

:::task{ref=tasks/t6-adresy-ip}
:::

## Do zeszytu

- Co to jest drzewo decyzji i jak backtracking po nim chodzi?
- Jakie trzy kroki powtarzają się w każdej funkcji z nawrotami?
- Dlaczego do wyniku trzeba dopisać kopię ścieżki, a nie samą ścieżkę?
- Ile jest podzbiorów zbioru n elementów, a ile kolejności? Dlaczego szybciej się nie da?

### Po rozwiązaniu zadań
- Zadanie 3: jak sprawiłeś, że `[2, 3, 2]` i `[2, 2, 3]` nie pojawiają się jako dwa różne zestawy?
- Zadanie 4: jakie dwa warunki decydują, czy wolno dopisać `(`, a czy `)`?

## Po angielsku (2 min, na głos)

Wyjaśnij rozwiązanie zadania 1. Zwroty: *"For each element I decide whether to include it or not"*,
*"After the recursive call I undo the choice and try the next option"*, *"There are 2 to the power of n
subsets, so the time complexity is exponential"*.
