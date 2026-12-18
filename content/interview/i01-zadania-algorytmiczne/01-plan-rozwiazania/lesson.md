---
id: i01-zadania-algorytmiczne.l01
title: "Plan rozwiązania: od pytań do pomysłu"
estimated_minutes: 35
objectives:
  - "Wiem, co poza poprawnym kodem ocenia rekruter na rozmowie z kodowania"
  - "Zadaję pytania doprecyzowujące i wypisuję przypadki brzegowe, zanim zacznę pisać kod"
  - "Zaczynam od rozwiązania siłowego, podaję jego złożoność i szukam lepszego"
  - "Z ograniczeń zadania odczytuję, jaka złożoność jest potrzebna"
sources:
  - title: "Tech Interview Handbook: Coding interview prep"
    url: "https://www.techinterviewhandbook.org/coding-interview-prep/"
    kind: article
  - title: "Tech Interview Handbook: Algorithms study cheatsheets"
    url: "https://www.techinterviewhandbook.org/algorithms/study-cheatsheet/"
    kind: article
---
## Co tu jest oceniane
Na rozmowie z kodowania dostajesz zadanie i zwykle 30–45 minut, a rozwiązanie piszesz w edytorze
współdzielonym z rekruterem (czasem w dokumencie bez podpowiedzi składni i bez uruchamiania kodu). Dokładny
format zależy od firmy, więc zawsze przeczytaj opis procesu, który dostaniesz od rekrutera.

Poprawny kod to tylko część oceny. Rekruter patrzy też na to, **jak do niego dochodzisz**:
- czy rozumiesz problem i dopytujesz o niejasności,
- czy umiesz porównać kilka podejść i podać ich złożoność,
- czy kod jest czytelny,
- czy sam sprawdzasz rozwiązanie i znajdujesz błędy,
- czy da się z Tobą rozmawiać: tłumaczysz, co robisz, i korzystasz z podpowiedzi.

Wniosek: **myśl na głos**. Rekruter nie oceni rozumowania, którego nie słyszy. Kandydat, który w milczeniu
pisze poprawny kod przez 20 minut, daje mniej sygnału niż ten, który mówi, co sprawdza i dlaczego.

Plan, który przećwiczysz w tym module: (1) zrozum i dopytaj, (2) przykłady i przypadki brzegowe,
(3) rozwiązanie siłowe i lepsze, (4) kod, (5) testowanie na sucho i złożoność.

:::quiz_single{id=co-oceniane}
question: "Dwóch kandydatów oddaje poprawny kod. Pierwszy pisał w milczeniu, drugi opowiadał, jakie rozważa podejścia i dlaczego wybrał jedno. Kto zwykle dostaje lepszą ocenę?"
options:
  - {text: "Drugi, bo rekruter widzi jego rozumowanie, porównanie podejść i komunikację", correct: true}
  - {text: "Pierwszy, bo liczy się wyłącznie poprawny kod", correct: false, why: "Poprawność jest konieczna, ale rekruter ocenia też sposób dochodzenia do rozwiązania i komunikację. Milczenie nie daje mu na to materiału."}
  - {text: "Obaj tak samo, bo kod jest identyczny", correct: false, why: "Ten sam kod może być wynikiem zgadywania albo przemyślanej analizy. Rekruter rozróżni to tylko wtedy, gdy słyszy tok myślenia."}
explanation: "Ocena dotyczy kilku obszarów naraz: rozwiązywania problemu, kodu, testowania i komunikacji. Mówienie na głos to najtańszy sposób, żeby pokazać wszystkie."
:::

## Krok 1: zrozum zadanie i dopytaj
Treści zadań bywają celowo niepełne. Zanim cokolwiek napiszesz, powtórz zadanie własnymi słowami i dopytaj
o to, co zmienia rozwiązanie:

- **Rozmiar danych**: ile elementów? To podpowiada wymaganą złożoność (krok 3).
- **Zakres wartości**: czy liczby mogą być ujemne, zero, bardzo duże? Czy napisy to tylko małe litery a–z?
- **Duplikaty**: czy elementy mogą się powtarzać?
- **Kolejność**: czy dane są posortowane? Czy wynik ma mieć określoną kolejność?
- **Przypadki skrajne**: co zwrócić dla pustej listy? Co, gdy odpowiedzi nie ma?
- **Format wyniku**: indeksy czy wartości? Jedna odpowiedź czy wszystkie?
- **Modyfikacja wejścia**: czy wolno zmieniać listę wejściową, np. ją posortować?

Przykład. Zadanie: „Zwróć pierwszy element, który powtarza się w liście”. Dobre pytania: „Pierwszy według
czego: według pozycji drugiego wystąpienia czy pierwszego?”, „Co zwrócić, gdy nic się nie powtarza?”,
„Ile może być elementów?”. Odpowiedzi rekrutera zapisz na górze edytora jako komentarz.

:::quiz_multi{id=pytania}
question: "Zadanie: „Mając listę liczb i liczbę `cel`, zwróć dwie liczby o sumie `cel`”. Które pytania naprawdę zmieniają rozwiązanie?"
options:
  - {text: "Czy lista jest posortowana?", correct: true}
  - {text: "Czy zwrócić indeksy, czy same wartości?", correct: true}
  - {text: "Co zwrócić, gdy takiej pary nie ma?", correct: true}
  - {text: "W jakim edytorze zwykle pracuje zespół?", correct: false, why: "To może być ciekawe pod koniec rozmowy, ale nie wpływa na rozwiązanie zadania."}
  - {text: "Czy mogę nazwać funkcję po angielsku?", correct: false, why: "Nazwa funkcji nie zmienia algorytmu. Takie pytania zabierają czas bez zysku."}
explanation: "Posortowane dane pozwalają użyć dwóch wskaźników bez dodatkowej pamięci, nieposortowane zwykle prowadzą do hash mapy. Format wyniku i przypadek braku pary zmieniają kod i testy."
:::

## Krok 2: przykłady i przypadki brzegowe
Zanim wymyślisz algorytm, rozpisz 2–3 małe przykłady i policz wynik ręcznie. To sprawdza, czy dobrze
rozumiesz zadanie, a później te same przykłady posłużą do testowania kodu.

Do zwykłego przykładu dopisz **przypadki brzegowe** (edge cases). Typowa lista do przejrzenia:
- pusta lista albo pusty napis,
- jeden element,
- wszystkie elementy takie same,
- brak odpowiedzi,
- wartości ujemne i zero,
- odpowiedź na samym początku albo na samym końcu danych,
- bardzo duże dane (czy algorytm zdąży?).

Nie musisz obsłużyć wszystkich od razu. Wystarczy, że je **nazwiesz** i ustalisz z rekruterem, które są
możliwe. Kandydat, który sam mówi „a co z pustą listą?”, pokazuje dokładnie to, czego szuka rekruter.

:::quiz_multi{id=brzegowe}
question: "Zadanie: „Zwróć długość najdłuższego fragmentu listy złożonego z jednakowych liczb”. Które przypadki warto sprawdzić jako brzegowe?"
options:
  - {text: "Pusta lista", correct: true}
  - {text: "Lista, w której wszystkie liczby są takie same", correct: true}
  - {text: "Najdłuższy fragment na samym końcu listy", correct: true}
  - {text: "Lista z liczbami w kolorze czerwonym", correct: false, why: "Liczby nie mają koloru. Przypadki brzegowe wynikają z danych i treści zadania."}
  - {text: "Lista posortowana alfabetycznie według nazw liczb", correct: false, why: "To nie zmienia logiki zadania. Ważne są przypadki, w których prosty kod najczęściej się myli."}
explanation: "Fragment na końcu listy to częsta pułapka: pętla kończy się, zanim kod porówna ostatni fragment z najlepszym wynikiem. Pusta lista i lista jednakowych liczb sprawdzają wartości początkowe zmiennych."
:::

## Krok 3: najpierw siłowo, potem lepiej
Najpierw powiedz **rozwiązanie siłowe** (brute force), czyli najprostsze, które na pewno działa, i podaj
jego złożoność. Nie musisz go pisać. Ma dwie zalety: masz punkt odniesienia, a rekruter wie, że rozumiesz
problem, nawet jeśli optymalizacja zajmie chwilę.

Dla „pierwszego powtórzonego elementu”: porównaj każdy element z każdym wcześniejszym. To O(n²) czasu
i O(1) dodatkowej pamięci.

Potem szukaj, **co liczysz wielokrotnie**. Tu dla każdego elementu przeglądasz od nowa wszystkie wcześniejsze.
Pytanie „czy już to widziałem?” zbiór (`set`) rozstrzyga średnio w O(1). Lepsze rozwiązanie: jedno przejście,
O(n) czasu, O(n) pamięci.

Pytania, które pomagają znaleźć lepszy pomysł:
- Czy sortowanie upraszcza problem? (koszt O(n log n))
- Czy hash mapa albo zbiór usunie wewnętrzną pętlę?
- Czy dane są posortowane, więc pasują dwa wskaźniki albo wyszukiwanie binarne?
- Czy chodzi o spójny fragment, więc pasuje przesuwane okno?
- Czy pytanie brzmi „najmniejszy/największy k”, więc pasuje kopiec?

Każdą zmianę opisz jako kompromis: „zyskuję czas, płacę pamięcią O(n)”. Zanim zaczniesz pisać, upewnij się,
że rekruter zgadza się z podejściem. Jedno zdanie „czy mogę to zaimplementować?” chroni przed pisaniem kodu,
którego nikt nie chciał.

:::quiz_single{id=silowo}
question: "Po minucie myślenia masz tylko rozwiązanie O(n²) i nie widzisz lepszego. Co robisz?"
options:
  - {text: "Mówię rozwiązanie O(n²) z jego złożonością i na głos szukam, co w nim liczę wielokrotnie", correct: true}
  - {text: "Milczę, dopóki nie wymyślę optymalnego rozwiązania", correct: false, why: "Rekruter nie widzi wtedy żadnego postępu i nie może dać podpowiedzi. Milczenie to jeden z najczęstszych błędów."}
  - {text: "Od razu piszę kod O(n²), bez mówienia o złożoności", correct: false, why: "Możesz go napisać, jeśli rekruter się zgodzi, ale najpierw powiedz, że to rozwiązanie siłowe i ile kosztuje. Inaczej wygląda to tak, jakbyś nie widział problemu."}
explanation: "Rozwiązanie siłowe to punkt wyjścia, a nie porażka. Z niego najłatwiej przejść do lepszego, np. zastępując wewnętrzną pętlę hash mapą."
:::

:::code_output{id=zbior}
question: "Co wypisze ten kod?"
code: |
  def pierwszy_powtorzony(liczby):
      widziane = set()
      for x in liczby:
          if x in widziane:
              return x
          widziane.add(x)
      return None

  print(pierwszy_powtorzony([3, 1, 4, 1, 5, 3]))
answer: "1"
distractors: ["3", "None", "4"]
why: "Funkcja zwraca element, którego drugie wystąpienie pojawia się najwcześniej. `1` powtarza się na pozycji 3, a `3` dopiero na pozycji 5. Dlatego w kroku 1 trzeba dopytać, co znaczy „pierwszy”."
:::

## Ograniczenia podpowiadają złożoność
Jeśli treść podaje rozmiar danych, np. „n do 100 000”, możesz z góry ocenić, jaka złożoność wystarczy.

Pomocny rząd wielkości: w CPython prosta pętla wykonuje rzędu **10 milionów prostych operacji na sekundę**
(pomiar przy pisaniu tej lekcji: 10 mln dodawań w pętli `for` w Pythonie 3.13 trwało około 1,2 s; na Twoim
komputerze wynik będzie inny, ale rząd wielkości podobny). Funkcje wbudowane napisane w C, np. `sum`
albo `sorted`, są wielokrotnie szybsze od pętli w Pythonie.

| n | O(n²) to około | Co zwykle wystarczy |
|---|---|---|
| 1 000 | milion operacji | nawet O(n²) |
| 100 000 | 10 miliardów operacji | O(n log n) albo O(n) |
| 10 000 000 | 10 do potęgi 14 operacji | O(n), najlepiej z funkcjami wbudowanymi |

Odwrotnie też działa: bardzo małe n (np. do 20) to sygnał, że rozwiązanie wykładnicze, np. przegląd
wszystkich podzbiorów (2 do potęgi 20, czyli około miliona), jest w porządku.

Sprawdzisz to sam na komputerze:

```python
import time
t = time.perf_counter()
s = 0
for i in range(10_000_000):
    s += i
print(round(time.perf_counter() - t, 2), "s")
```

:::quiz_single{id=ograniczenia}
question: "Treść mówi: „n do 200 000”. Masz pomysł O(n²) i pomysł O(n log n). Który wybrać i dlaczego?"
options:
  - {text: "O(n log n), bo O(n²) to około 40 miliardów operacji, czyli w Pythonie około godziny zamiast ułamka sekundy", correct: true}
  - {text: "O(n²), bo jest prostszy, a komputery są szybkie", correct: false, why: "Przy 10 mln prostych operacji na sekundę 40 mld operacji to ponad godzina."}
  - {text: "Wszystko jedno, bo złożoność to tylko teoria", correct: false, why: "Przy takim n różnica to kilka rzędów wielkości w czasie działania."}
explanation: "200 000 do kwadratu to 4 × 10 do potęgi 10. O(n log n) to około 200 000 × 18, czyli kilka milionów operacji."
:::

:::cloze{id=wykladnicze}
text: "Gdy n jest bardzo małe, np. do 20, przegląd wszystkich podzbiorów jest akceptowalny, bo 2 do potęgi 20 to około {{c1::miliona}}."
accept: {c1: ["milion", "1 000 000", "1000000", "10^6", "1 mln", "mln"]}
explanation: "2 do potęgi 20 = 1 048 576. Przy n = 40 to już około biliona, więc to samo podejście przestaje działać."
:::

## Sprawdź się

:::order{id=plan}
question: "Ułóż kroki rozwiązywania zadania na rozmowie w zalecanej kolejności."
explanation: "Najpierw zrozumienie i przykłady, potem pomysł z oceną złożoności, a dopiero na końcu kod i jego sprawdzenie. Pisanie kodu przed uzgodnieniem podejścia to najczęstsza przyczyna straconego czasu."
steps:
  - "Powtórz zadanie własnymi słowami i dopytaj o niejasności"
  - "Rozpisz małe przykłady i przypadki brzegowe"
  - "Podaj rozwiązanie siłowe i jego złożoność"
  - "Znajdź lepsze podejście i uzgodnij je z rekruterem"
  - "Napisz kod, mówiąc, co robisz"
  - "Przetestuj kod na sucho na przykładach i podaj złożoność"
:::

:::true_false{id=od-razu-kod}
statement: "Jeśli od razu rozpoznajesz zadanie, najlepiej natychmiast zacząć pisać kod, bez pytań i przykładów, żeby zaoszczędzić czas."
answer: false
why: "Nawet znane zadanie może mieć inny wariant (np. indeksy zamiast wartości, duplikaty). Minuta na pytania i przykład chroni przed rozwiązaniem innego zadania niż to, które padło, i pokazuje rekruterowi, że sprawdzasz założenia."
:::

:::match{id=sygnaly}
question: "Dopasuj sygnał z treści zadania do techniki, którą warto rozważyć."
explanation: "To podpowiedzi, a nie reguły. Pomagają szybko wygenerować kandydatów na lepsze rozwiązanie."
pairs:
  - {left: "Dane są posortowane", right: "dwa wskaźniki albo wyszukiwanie binarne"}
  - {left: "Pytanie „czy już widziałem ten element?”", right: "zbiór albo hash mapa"}
  - {left: "Najdłuższy spójny fragment spełniający warunek", right: "przesuwane okno"}
  - {left: "k największych elementów", right: "kopiec"}
:::

:::flashcard{id=pytania-flash}
front: "O co dopytać, zanim zaczniesz rozwiązywać zadanie?"
back: "Rozmiar danych, zakres wartości (ujemne, zero), duplikaty, czy dane są posortowane, co zwrócić dla pustego wejścia i gdy odpowiedzi nie ma, format wyniku (indeksy czy wartości, jedna czy wszystkie), czy wolno modyfikować wejście."
:::
