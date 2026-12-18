---
id: a16-trie-zaawansowane.l01
title: "Trie i zaawansowane struktury"
estimated_minutes: 75
objectives:
  - "Implementuję drzewo prefiksowe (trie) z operacjami dodaj, zawiera i ile słów z prefiksem, każda w O(L)"
  - "Używam trie do autouzupełniania, wyszukiwania z symbolem wieloznacznym i szukania wielu słów na planszy"
  - "Porównuję trie ze zbiorem i posortowaną listą pod względem czasu i pamięci"
  - "Wiem, do czego służą drzewo Fenwicka i drzewo przedziałowe, i podaję złożoność ich operacji"
sources:
  - title: "Algorithms, 4th Edition (Sedgewick, Wayne): 5.2 Tries"
    url: "https://algs4.cs.princeton.edu/52trie/"
    kind: book
  - title: "cp-algorithms: Fenwick Tree"
    url: "https://cp-algorithms.com/data_structures/fenwick.html"
    kind: article
  - title: "cp-algorithms: Segment Tree"
    url: "https://cp-algorithms.com/data_structures/segment_tree.html"
    kind: article
---

**Cel lekcji:** umieć napisać drzewo prefiksowe z pamięci i rozpoznać zadania, w których prefiksy albo sumy
na zmieniających się przedziałach są sednem problemu.

## Po co drzewo prefiksowe

Zbiór (`set`) odpowiada na pytanie „czy to słowo istnieje” w średnio O(L), gdzie L to długość słowa
(trzeba policzyć hash). Nie pomaga jednak w pytaniach o **prefiks**: „ile słów zaczyna się od `kot`”, „podpowiedz
trzy komendy zaczynające się od `st`”. Zbiór musiałby przejrzeć wszystkie n słów.

**Drzewo prefiksowe (trie, prefix tree)** układa słowa w drzewo, w którym każda krawędź to jedna litera.
Węzeł odpowiada prefiksowi: ścieżka od korzenia do niego czyta ten prefiks. Słowa o wspólnym początku dzielą
ścieżkę. Węzeł ma znacznik „tu kończy się słowo”, bo `kot` może być słowem, a jednocześnie prefiksem `kotek`.

Gdzie to spotkasz: autouzupełnianie w wyszukiwarkach i terminalach, słowniki do sprawdzania pisowni,
dopasowanie najdłuższego prefiksu przy routingu IP (tam drzewo jest po bitach adresu), wyszukiwanie wielu
wzorców naraz.

:::quiz_single{id=prefiks-w-zbiorze}
question: "Słowa są w zbiorze `slowa` (n słów, każde długości do L). Jaka jest złożoność czasowa jednego wywołania?"
code: |
  def ile_z_prefiksem(slowa, prefiks):
      return sum(1 for s in slowa
                 if s.startswith(prefiks))
options:
  - {text: "O(n · P), gdzie P to długość prefiksu", correct: true, why: "Generator przechodzi po wszystkich n słowach, a `startswith` porównuje do P znaków. Trie z licznikiem w węzłach robi to w O(P), niezależnie od n."}
  - {text: "O(P)", correct: false, why: "Tyle kosztuje sprawdzenie, czy cały prefiks jest w zbiorze. Tu trzeba obejrzeć każde słowo, bo zbiór nie grupuje słów według początku."}
  - {text: "O(log n · P)", correct: false, why: "Tak szybko dałoby się przy posortowanej liście i wyszukiwaniu binarnym. Zbiór nie ma kolejności, więc nie da się wyszukiwać binarnie."}
  - {text: "O(1)", correct: false, why: "Stały czas ma średnio tylko sprawdzanie, czy element jest w zbiorze, i to nie licząc hashowania napisu."}
:::

## Implementacja

Najprostsza wersja na rozmowę: węzeł to słownik dzieci i znacznik końca.

```python
class Wezel:
    def __init__(self):
        self.dzieci = {}       # litera -> Wezel
        self.koniec = False    # czy tu kończy się dodane słowo

class Trie:
    def __init__(self):
        self.korzen = Wezel()

    def dodaj(self, slowo):
        w = self.korzen
        for z in slowo:
            if z not in w.dzieci:
                w.dzieci[z] = Wezel()
            w = w.dzieci[z]
        w.koniec = True

    def _zejdz(self, napis):
        w = self.korzen
        for z in napis:
            if z not in w.dzieci:
                return None
            w = w.dzieci[z]
        return w

    def zawiera(self, slowo):
        w = self._zejdz(slowo)
        return w is not None and w.koniec

    def ma_prefiks(self, prefiks):
        return self._zejdz(prefiks) is not None
```

Złożoność: `dodaj`, `zawiera` i `ma_prefiks` kosztują O(L), niezależnie od liczby słów. Pamięć to w najgorszym
razie O(suma długości słów) węzłów, bo każda litera, która nie leży na wspólnym prefiksie, tworzy nowy węzeł.

Typowe rozszerzenia:
- licznik `ile` w węźle (ile słów przechodzi przez ten węzeł) daje „ile słów z prefiksem” w O(L),
- zamiast znacznika `koniec` możesz trzymać całe słowo albo jego liczbę wystąpień,
- dla stałego alfabetu (np. 26 liter) zamiast słownika bywa lista 26 pól: szybciej, ale więcej pamięci w węzłach
  z małą liczbą dzieci.

:::code_output{id=liczba-wezlow}
code: |
  class Wezel:
      def __init__(self):
          self.dzieci = {}
          self.koniec = False

  def dodaj(korzen, slowo):
      w = korzen
      for z in slowo:
          if z not in w.dzieci:
              w.dzieci[z] = Wezel()
          w = w.dzieci[z]
      w.koniec = True

  def policz(w):
      return 1 + sum(policz(d) for d in w.dzieci.values())

  k = Wezel()
  for s in ["kot", "kotek", "koc", "pies"]:
      dodaj(k, s)
  print(policz(k))
answer: "11"
distractors: ["16", "15", "10"]
why: "Korzeń to 1 węzeł. „kot” dokłada k, o, t (3). „kotek” dzieli „kot” i dokłada e, k (2). „koc” dzieli „ko” i dokłada c (1). „pies” dokłada 4. Razem 1 + 3 + 2 + 1 + 4 = 11, a nie 16 liter: wspólne prefiksy są zapisane raz."
:::

:::find_bug{id=zawiera-bez-konca}
question: "Po dodaniu tylko słowa „kotek” wywołanie `zawiera(korzen, \"kot\")` zwraca True. W której linii jest błąd?"
code: |
  def zawiera(korzen, slowo):
      w = korzen
      for z in slowo:
          if z not in w.dzieci:
              return False
          w = w.dzieci[z]
      return True
bug_lines: [7]
fix: "return w.koniec"
why: "Dojście do końca ścieżki oznacza tylko, że „kot” jest prefiksem jakiegoś słowa. Słowem jest dopiero wtedy, gdy w tym węźle ktoś zakończył dodawanie, czyli `w.koniec` jest prawdą. To różnica między `zawiera` a `ma_prefiks`."
:::

:::quiz_single{id=pamiec-trie}
question: "Do pustego trie dodajesz n słów, każde długości L, i żadne dwa nie mają wspólnej pierwszej litery. Ile węzłów powstanie i ile kosztuje całe dodawanie?"
code: |
  t = Trie()
  for slowo in slowa:   # n słów po L liter
      t.dodaj(slowo)
options:
  - {text: "n · L + 1 węzłów, czas O(n · L)", correct: true, why: "Bez wspólnych prefiksów każda litera tworzy nowy węzeł, a do tego jest korzeń. Każde `dodaj` to L kroków, więc razem O(n · L)."}
  - {text: "L + 1 węzłów, czas O(n · L)", correct: false, why: "Tak byłoby, gdyby wszystkie słowa były identyczne. Tu słowa rozchodzą się już na pierwszej literze."}
  - {text: "n · L + 1 węzłów, czas O(n · L · log n)", correct: false, why: "Trie nie sortuje słów ani nie wyszukuje binarnie. Wejście do dziecka przez słownik to średnio O(1)."}
  - {text: "26 · L węzłów, czas O(L)", correct: false, why: "Liczba węzłów nie zależy od rozmiaru alfabetu, tylko od tego, ile różnych prefiksów mają dodane słowa. Czas musi obejmować wszystkie n słów."}
:::

## Autouzupełnianie

Podpowiedzi dla prefiksu: zejdź do węzła prefiksu w O(L), a potem przejdź jego poddrzewo w głąb (DFS),
odwiedzając dzieci **w kolejności alfabetycznej**. Słowo w węźle jest mniejsze leksykograficznie od wszystkich
słów pod nim (jest ich prefiksem), więc DFS wypisuje słowa rosnąco. Jeśli potrzebujesz trzech podpowiedzi,
przerwij po trzech.

```python
def wypisz(w, prefiks, wynik):
    if w.koniec:
        wynik.append(prefiks)
    for z in sorted(w.dzieci):
        wypisz(w.dzieci[z], prefiks + z, wynik)
    return wynik
```

W prawdziwych systemach podpowiedzi są zwykle ranking po popularności, a nie alfabet. Wtedy w węźle
trzyma się gotową listę kilku najlepszych słów z poddrzewa i odpowiedź to O(L) bez DFS. Kosztem jest
pamięć i aktualizacja tych list przy dodawaniu.

Alternatywa bez trie: posortowana lista słów i `bisect_left(slowa, prefiks)`. Słowa z danym prefiksem leżą
w posortowanej liście obok siebie, zaczynając od tej pozycji. To O(L · log n) na zapytanie i mniej pamięci,
ale dodanie słowa do listy kosztuje O(n). Na rozmowie warto wspomnieć o obu podejściach.

:::code_output{id=dfs-alfabetycznie}
code: |
  class Wezel:
      def __init__(self):
          self.dzieci, self.koniec = {}, False

  def dodaj(k, s):
      for z in s:
          k = k.dzieci.setdefault(z, Wezel())
      k.koniec = True

  def wypisz(w, prefiks, wynik):
      if w.koniec:
          wynik.append(prefiks)
      for z in sorted(w.dzieci):
          wypisz(w.dzieci[z], prefiks + z, wynik)
      return wynik

  k = Wezel()
  for s in ["git", "go", "gitk", "gist"]:
      dodaj(k, s)
  print(wypisz(k.dzieci["g"], "g", []))
answer: "['gist', 'git', 'gitk', 'go']"
distractors: ["['git', 'gitk', 'gist', 'go']", "['go', 'git', 'gist', 'gitk']", "['git', 'go', 'gitk', 'gist']"]
why: "Pod „gi” dzieci to „s” i „t”, a sorted odwiedza „s” pierwsze, więc „gist” wychodzi przed „git”. „git” jest przed „gitk”, bo słowo w węźle trafia do wyniku przed jego poddrzewem. „go” jest ostatnie, bo „o” > „i”."
:::

## Wzorce z kropką i słowa na planszy

**Symbol wieloznaczny (wildcard).** Wzorzec `k.t`, gdzie kropka oznacza dowolną literę. W trie litera
to jedno zejście, a kropka to próba **każdego dziecka** bieżącego węzła. To backtracking po drzewie: bez
kropek kosztuje O(L), a w najgorszym razie (same kropki) tyle, ile węzłów na danej głębokości. Wciąż jest to
zwykle dużo mniej niż porównanie wzorca z każdym słowem.

**Wiele słów na planszy (word search II).** W module a12 szukałeś jednego słowa backtrackingiem. Gdy słów
jest tysiąc, szukanie każdego osobno powtarza tę samą pracę dla wspólnych prefiksów. Lepiej:
1. zbuduj trie ze wszystkich słów,
2. rób backtracking z każdego pola, schodząc jednocześnie po planszy i po trie,
3. wchodź na pole tylko wtedy, gdy jego litera jest dzieckiem bieżącego węzła; inaczej żadne słowo nie zaczyna
   się od tej ścieżki,
4. znalezione słowo zdejmij z węzła (nie dodasz go drugi raz), a puste gałęzie usuwaj z drzewa.

Trie zamienia „dla każdego słowa przeszukaj planszę” na „przeszukaj planszę raz, sprawdzając wszystkie słowa
naraz”.

:::quiz_single{id=plansza-dlaczego-trie}
question: "Plansza ma P pól, słów jest W. Dlaczego trie przyspiesza szukanie wszystkich słów na planszy w porównaniu z osobnym backtrackingiem dla każdego słowa?"
options:
  - {text: "Ścieżki po planszy są przeglądane raz dla wszystkich słów, a ścieżka, której prefiks nie zaczyna żadnego słowa, jest przerywana od razu", correct: true, why: "Słowa o wspólnym prefiksie dzielą jedną gałąź drzewa, więc praca nad tym prefiksem jest wykonywana raz, a nie W razy."}
  - {text: "Trie sprawia, że backtracking nie musi zaznaczać odwiedzonych pól", correct: false, why: "Zaznaczanie pól dalej jest potrzebne, bo każde pole może być użyte w słowie najwyżej raz. Trie przycina ścieżki, ale nie zastępuje tej reguły."}
  - {text: "Trie sortuje słowa, więc można szukać binarnie", correct: false, why: "Wyszukiwanie binarne nie ma tu zastosowania. Zysk bierze się ze wspólnych prefiksów i wczesnego przerywania ścieżek."}
  - {text: "Trie zmniejsza złożoność w najgorszym przypadku do O(P)", correct: false, why: "W najgorszym razie nadal przeglądasz wykładniczo wiele ścieżek względem długości słów. Trie poprawia praktyczny czas, a nie każdy najgorszy przypadek."}
:::

## Sumy na przedziałach: Fenwick i drzewo przedziałowe

Inna rodzina „zaawansowanych struktur” dotyczy tablic liczb, które się **zmieniają**, a pytasz o sumy
(albo minima) na przedziałach. Przykład: ruch na serwerach, które co chwilę raportują nową wartość, i panel,
który pyta o sumę dla zakresu serwerów.

| Struktura | zmiana elementu | suma przedziału | uwagi |
|---|---|---|---|
| zwykła lista | O(1) | O(n) | sumujesz pętlą |
| sumy prefiksowe (moduł a02) | O(n) | O(1) | po zmianie trzeba poprawić wszystkie dalsze sumy |
| drzewo Fenwicka | O(log n) | O(log n) | krótki kod, sumy i inne odwracalne operacje |
| drzewo przedziałowe | O(log n) | O(log n) | więcej kodu, za to także minimum, maksimum i więcej |

**Drzewo Fenwicka (binary indexed tree)** to jedna tablica indeksowana od 1. Pole `i` trzyma sumę `i & -i`
elementów kończących się na `i`. Wyrażenie `i & -i` to najmłodszy zapalony bit liczby `i` (dla 6, czyli 110
binarnie, to 2). Prefiks zbierasz, idąc w dół przez `i -= i & -i`, a zmianę wpisujesz, idąc w górę przez
`i += i & -i`. Każda pętla ma najwyżej około log₂ n kroków.

```python
def dodaj(drzewo, i, delta):      # i liczone od 1
    while i < len(drzewo):
        drzewo[i] += delta
        i += i & -i

def prefiks(drzewo, i):           # suma elementów 1..i
    s = 0
    while i > 0:
        s += drzewo[i]
        i -= i & -i
    return s
```

**Drzewo przedziałowe (segment tree)** to drzewo binarne nad tablicą: liść to element, a węzeł trzyma wynik
dla swojego przedziału (sumę, minimum). Zapytanie składa przedział z O(log n) węzłów. Na rozmowie zwykle
wystarczy umieć opisać ideę i złożoność, a napisać krótszy Fenwick.

:::code_output{id=fenwick-wynik}
code: |
  n = 8
  drzewo = [0] * (n + 1)

  def dodaj(i, delta):
      while i <= n:
          drzewo[i] += delta
          i += i & -i

  def prefiks(i):
      s = 0
      while i > 0:
          s += drzewo[i]
          i -= i & -i
      return s

  for i, x in enumerate([3, 1, 4, 1, 5, 9, 2, 6], start=1):
      dodaj(i, x)
  print(prefiks(5), prefiks(8) - prefiks(4), drzewo[8])
answer: "14 22 31"
distractors: ["14 22 6", "9 22 31", "14 31 31"]
why: "prefiks(5) to 3 + 1 + 4 + 1 + 5 = 14. prefiks(8) - prefiks(4) to suma elementów 5..8, czyli 5 + 9 + 2 + 6 = 22. Pole 8 ma 8 & -8 = 8, więc trzyma sumę ośmiu elementów, czyli całą tablicę: 31."
:::

:::quiz_single{id=czas-fenwick}
question: "Jaka jest złożoność czasowa jednego wywołania `prefiks(i)` w drzewie Fenwicka o n elementach?"
code: |
  def prefiks(drzewo, i):
      s = 0
      while i > 0:
          s += drzewo[i]
          i -= i & -i
      return s
options:
  - {text: "O(log n)", correct: true, why: "`i -= i & -i` gasi najmłodszy zapalony bit. Liczba i ma najwyżej około log₂ n + 1 zapalonych bitów, więc pętla wykona tyle obrotów."}
  - {text: "O(n)", correct: false, why: "Tyle kosztowałoby zwykłe sumowanie elementów 1..i. Tutaj każdy krok przeskakuje cały blok elementów zapisany w jednym polu."}
  - {text: "O(1)", correct: false, why: "Stały czas zapytania mają sumy prefiksowe, ale za cenę O(n) przy każdej zmianie. Fenwick godzi obie operacje w O(log n)."}
  - {text: "O(√n)", correct: false, why: "Tak działa podział na bloki długości √n (sqrt decomposition). Fenwick opiera się na bitach indeksu, więc kroków jest logarytmicznie wiele."}
:::

:::quiz_single{id=czas-prefiksy-zmiana}
question: "Sumy prefiksowe trzymasz w liście `pref`, gdzie `pref[k]` to suma pierwszych k elementów. Jaka jest złożoność tej funkcji zmiany elementu dla tablicy n elementów?"
code: |
  def zmien(t, pref, i, wartosc):
      delta = wartosc - t[i]
      t[i] = wartosc
      for k in range(i + 1, len(pref)):
          pref[k] += delta
options:
  - {text: "O(n)", correct: true, why: "Zmiana elementu i przesuwa wszystkie sumy od pref[i + 1] do końca, a tych jest do n. Dlatego przy wielu zmianach sumy prefiksowe przegrywają z Fenwickiem."}
  - {text: "O(1)", correct: false, why: "Stała jest tylko pierwsza część: obliczenie różnicy i zapis do t. Pętla przechodzi przez resztę tablicy."}
  - {text: "O(log n)", correct: false, why: "Tyle kosztuje zmiana w drzewie Fenwicka, które poprawia tylko pola obejmujące indeks i. Tutaj poprawiasz każde dalsze pole."}
  - {text: "O(n log n)", correct: false, why: "W pętli nie ma nic logarytmicznego: każda iteracja to jedno dodawanie."}
:::

## Sprawdź się

:::match{id=struktura-zastosowanie}
question: "Dopasuj zadanie do struktury."
pairs:
  - {left: "Ile słów w słowniku zaczyna się od danego prefiksu", right: "trie z licznikiem w węzłach"}
  - {left: "Czy dokładnie to słowo jest w słowniku (bez pytań o prefiksy)", right: "zbiór (set)"}
  - {left: "Suma ruchu na zakresie serwerów, wartości często się zmieniają", right: "drzewo Fenwicka"}
  - {left: "Minimum na przedziale przy zmieniających się wartościach", right: "drzewo przedziałowe"}
  - {left: "Suma na przedziale, tablica nigdy się nie zmienia", right: "sumy prefiksowe"}
explanation: "Trie jest potrzebne dopiero przy pytaniach o prefiksy. Dla stałej tablicy wystarczą sumy prefiksowe z zapytaniem O(1). Fenwick obsługuje sumy ze zmianami, a minimum nie jest odwracalne (nie da się go „odjąć”), więc do minimum ze zmianami używa się drzewa przedziałowego."
:::

:::true_false{id=trie-mniej-pamieci}
statement: "Trie zawsze zajmuje mniej pamięci niż zbiór tych samych słów, bo wspólne prefiksy są zapisane tylko raz."
answer: false
why: "W Pythonie każdy węzeł to osobny obiekt ze słownikiem dzieci, co kosztuje dziesiątki albo setki bajtów na literę. Gdy słowa mają mało wspólnych prefiksów, trie zajmuje zwykle dużo więcej pamięci niż zbiór napisów. Trie wybiera się dla szybkich pytań o prefiksy, a nie dla oszczędności pamięci."
:::

:::quiz_multi{id=fakty-trie-fenwick}
question: "Które zdania są prawdziwe?"
options:
  - {text: "Sprawdzenie, czy słowo jest w trie, kosztuje O(L) niezależnie od liczby słów", correct: true, why: "Schodzisz po L literach, a każde zejście to średnio O(1) w słowniku dzieci."}
  - {text: "Słowo `kot` jest w trie, jeśli da się zejść ścieżką k, o, t", correct: false, why: "Ścieżka istnieje także wtedy, gdy „kot” jest tylko prefiksem innego słowa. Potrzebny jest jeszcze znacznik końca słowa."}
  - {text: "Przejście DFS po trie z dziećmi w kolejności alfabetycznej wypisuje słowa posortowane", correct: true, why: "Słowo w węźle jest prefiksem słów pod nim, więc jest od nich mniejsze, a rodzeństwo jest odwiedzane w porządku liter."}
  - {text: "W drzewie Fenwicka zmiana elementu i suma prefiksu kosztują O(log n)", correct: true, why: "Obie pętle zmieniają indeks o najmłodszy zapalony bit, więc wykonują najwyżej około log₂ n kroków."}
  - {text: "Drzewo Fenwicka w podstawowej wersji łatwo odpowiada na minimum na dowolnym przedziale", correct: false, why: "Suma przedziału to różnica dwóch prefiksów. Dla minimum nie da się „odjąć” prefiksu, dlatego używa się drzewa przedziałowego."}
:::

:::cloze{id=lowbit}
text: "Dla i = 12 (binarnie 1100) wartość i & -i wynosi {{c1::4}}, więc pole 12 drzewa Fenwicka trzyma sumę elementów od 9 do {{c2::12}}."
accept: {c1: ["cztery"], c2: ["dwunastego", "dwanaście"]}
explanation: "Najmłodszy zapalony bit liczby 1100 to 100, czyli 4. Pole i obejmuje i & -i elementów kończących się na i, więc pole 12 to elementy 9, 10, 11 i 12."
:::

## Praktyka

Zadania robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i `learn task submit <id>`.
Limit: 30 min na zadanie. Trie z zadania 1 pisz z pamięci, bez podglądania lekcji: na rozmowie zwykle jest
to pierwsze 10 minut dłuższego zadania.

:::task{ref=tasks/t1-licznik-prefiksow}
:::

:::task{ref=tasks/t2-autouzupelnianie}
:::

:::task{ref=tasks/t3-wzorce-z-kropka}
:::

:::task{ref=tasks/t4-slowa-na-planszy}
:::

:::task{ref=tasks/t5-sumy-z-aktualizacjami}
:::

:::task{ref=tasks/t6-mniejsze-pozniej}
:::

## Do zeszytu i po angielsku

- Co trzyma węzeł trie i po co mu znacznik końca słowa?
- Jaka jest złożoność dodawania i wyszukiwania w trie? Od czego zależy zużycie pamięci?
- Jak zrobić autouzupełnianie trie, a jak posortowaną listą z `bisect`? Kiedy które?
- Dlaczego trie przyspiesza szukanie wielu słów na planszy?
- Porównaj sumy prefiksowe i drzewo Fenwicka: koszt zmiany i koszt zapytania.

### Po rozwiązaniu zadań
- Zadanie 1: co by się zepsuło w licznikach, gdybyś nie sprawdzał, czy słowo już jest?
- Zadanie 6: dlaczego przechodzisz listę od końca i po co zamieniasz wartości na rangi?

### Po angielsku (2 min, na głos)

Wyjaśnij rozwiązanie zadania 1. Zwroty: *"Each node stores a map from a character to a child node and a flag
that marks the end of a word"*, *"I also keep a counter of how many words pass through each node"*, *"Insert and
prefix count both take O of L time, where L is the length of the word"*, *"The trade-off is memory: every node
is a separate object"*.
