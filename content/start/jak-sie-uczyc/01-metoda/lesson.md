---
id: jak-sie-uczyc.l01
title: "Metoda nauki: co działa i dlaczego"
estimated_minutes: 20
objectives:
  - "Wiem, które techniki nauki mają najmocniejsze potwierdzenie w badaniach"
  - "Rozumiem, po co są codzienne powtórki i dlaczego wracają w rosnących odstępach"
  - "Wiem, jak robić zadanie z kodem, żeby czegoś się nauczyć, a nie tylko je „zaliczyć”"
sources:
  - title: "Dunlosky i in. (2013), Psychological Science in the Public Interest 14(1)"
    url: "https://doi.org/10.1177/1529100612453266"
    kind: article
  - title: "Roediger i Karpicke (2006), Psychological Science 17(3)"
    url: "https://doi.org/10.1111/j.1467-9280.2006.01693.x"
    kind: article
  - title: "Cepeda i in. (2006), Psychological Bulletin 132(3)"
    url: "https://doi.org/10.1037/0033-2909.132.3.354"
    kind: article
  - title: "Rohrer i Taylor (2007), Instructional Science 35"
    url: "https://doi.org/10.1007/s11251-007-9015-8"
    kind: article
---

Ta platforma jest zbudowana wokół kilku metod, które w badaniach nad uczeniem się wypadają najlepiej. Ta lekcja
wyjaśnia, co to za metody i jak z nich korzystać. Pytania w środku trafią do Twoich pierwszych powtórek.

## Sprawdzanie się działa lepiej niż czytanie

Najlepiej zbadana technika to **praktyka przypominania** (*retrieval practice*, *testing effect*): zamiast drugi
raz czytać notatki, zamykasz je i próbujesz sobie przypomnieć albo rozwiązać zadanie. W eksperymencie Roedigera
i Karpicke’a (2006) studenci, którzy po przeczytaniu tekstu sprawdzali się z jego treści, po tygodniu pamiętali
więcej niż ci, którzy w tym samym czasie czytali tekst ponownie. Ponowne czytanie daje za to złudzenie, że
„już to umiem”.

W dużym przeglądzie dziesięciu popularnych technik (Dunlosky i in., 2013) najwyższą ocenę przydatności
dostały dwie: **sprawdzanie się** i **rozkładanie nauki w czasie**. Podkreślanie tekstu i wielokrotne czytanie
dostały ocenę niską.

Dlatego w każdej lekcji są pytania, a nie tylko tekst, a błędna odpowiedź to nie porażka, tylko część nauki.

:::true_false{id=czytanie}
statement: "Dwukrotne przeczytanie lekcji daje zwykle lepsze zapamiętanie niż jedno przeczytanie plus sprawdzenie się z pytań."
answer: false
why: "Badania nad efektem testowania pokazują odwrotnie: próba przypomnienia sobie utrwala materiał mocniej niż ponowne czytanie, nawet gdy w czasie samej nauki czytanie „wydaje się” skuteczniejsze."
:::

## Powtórki rozłożone w czasie

Ten sam czas nauki daje trwalszy efekt, gdy jest rozłożony na kilka sesji z przerwami, niż gdy jest w jednym
bloku (*spacing effect*; metaanaliza: Cepeda i in., 2006). Najlepiej powtarzać wtedy, gdy zaczynasz zapominać.

Aplikacja robi to za Ciebie algorytmem **FSRS**: po każdej odpowiedzi szacuje, kiedy prawdopodobieństwo, że
pamiętasz odpowiedź, spadnie do 90%, i wtedy pokazuje pytanie ponownie. Pytanie, które umiesz, wraca po coraz
dłuższym czasie (dni, tygodnie, miesiące). Pytanie, którego nie umiałeś, wraca szybko.

Co z tego wynika w praktyce:
- **Powtórki rób codziennie**, nawet 5 minut na przerwie. Pominięte dni się kumulują.
- **Oceniaj uczciwie.** „Dobrze” klikaj tylko wtedy, gdy wiedziałeś bez zgadywania.
- Nie rób „przeglądu wszystkiego” przed snem zamiast powtórek: to jest nauka w jednym bloku.

:::quiz_single{id=kiedy-powtarzac}
question: "Kiedy według badań nad rozłożoną nauką najlepiej wrócić do materiału?"
options:
  - {text: "Gdy zaczynasz go zapominać, a odstępy rosną z każdą udaną powtórką", correct: true}
  - {text: "Codziennie tyle samo razy, niezależnie od tego, czy pamiętasz", correct: false, why: "Powtarzanie tego, co dobrze pamiętasz, zabiera czas, a daje mało. Stałe odstępy działają gorzej niż rosnące."}
  - {text: "Raz, ale bardzo dokładnie, tuż przed egzaminem", correct: false, why: "To nauka w jednym bloku: działa krótko, potem szybko się zapomina."}
:::

## Przeplatanie tematów

Gdy ćwiczysz kilka typów zadań wymieszanych (*interleaving*), musisz za każdym razem rozpoznać, **który sposób
pasuje**. W badaniu Rohrera i Taylora (2007) uczniowie ćwiczący wymieszane zadania z matematyki wypadli w
późniejszym teście lepiej niż ci, którzy ćwiczyli blokami, mimo że w czasie ćwiczeń szło im gorzej.

Na rozmowie nikt nie mówi, że to zadanie „na dwa wskaźniki”. Dlatego w platformie są: powtórki z różnych modułów
naraz, zadania „do powtórki” z dawnych tematów i **projekty łączące algorytmy**, w których treść podaje tylko
wymagania czasu i pamięci, bez nazwy techniki.

:::quiz_single{id=po-co-mieszac}
question: "Dlaczego projekty łączące algorytmy nie mówią, jakiej techniki użyć?"
options:
  - {text: "Bo rozpoznanie, która technika pasuje, to osobna umiejętność, a na rozmowie nikt jej nie podpowie", correct: true}
  - {text: "Bo technika nie ma znaczenia, liczy się tylko wynik", correct: false, why: "Ma znaczenie: testy sprawdzają czas i pamięć, a zła technika ich nie przejdzie."}
  - {text: "Żeby zadania były trudniejsze bez powodu", correct: false, why: "Trudność ma cel: przygotować do sytuacji z rozmowy."}
:::

## Jak robić zadanie z kodem

Przy nauce umiejętności liczy się **praktyka celowa** (*deliberate practice*): zadania trochę powyżej obecnego
poziomu, szybka informacja zwrotna i poprawianie błędów (Ericsson i in., 1993). Dla zadań z algorytmów oznacza to:

1. Przeczytaj treść i powiedz własnymi słowami, co ma wyjść. Rozpisz mały przykład na kartce.
2. Najpierw najprostsze poprawne rozwiązanie, potem pytanie: czy da się szybciej albo z mniejszą pamięcią?
3. **Limit czasu:** 25 min (easy) albo 40 min (medium). Utknąłeś? Weź jedną podpowiedź (`learn task hint`), a nie
   rozwiązanie.
4. Uruchom testy publiczne, potem `learn task submit`: testy ukryte sprawdzą przypadki brzegowe, czas i pamięć.
5. Po zaliczeniu przeczytaj rozwiązanie wzorcowe i porównaj. Powiedz na głos po angielsku, jaka jest złożoność.
6. Zadanie wraca do ponownego rozwiązania po 3 i 7 dniach. Rozwiązuj je **od zera**, bez zaglądania do starego kodu.

Jeśli poddasz się i obejrzysz rozwiązanie, to nic złego: zadanie wróci szybciej (po 1 dniu) i wtedy rozwiążesz je
samodzielnie. Najgorsze, co można zrobić, to przepisać rozwiązanie i uznać temat za zrobiony.

:::order{id=kolejnosc-zadania}
question: "Ułóż kroki pracy nad zadaniem z kodem."
steps:
  - "Opisz zadanie własnymi słowami i rozpisz przykład"
  - "Napisz najprostsze poprawne rozwiązanie"
  - "Popraw złożoność, jeśli treść tego wymaga"
  - "Uruchom testy, a potem `learn task submit`"
  - "Porównaj z rozwiązaniem wzorcowym i powiedz złożoność na głos"
:::

:::quiz_single{id=utknalem}
question: "Minęło 25 minut nad zadaniem easy i nie masz pomysłu. Co robisz?"
options:
  - {text: "Biorę jedną podpowiedź i próbuję dalej", correct: true, why: "Podpowiedź daje kierunek, ale samo rozwiązanie nadal piszesz Ty, więc nadal się uczysz."}
  - {text: "Siedzę dalej bez limitu, aż wymyślę", correct: false, why: "Po limicie zysk z dalszego siedzenia jest mały, a czas przepada. Podpowiedź jest od tego."}
  - {text: "Kopiuję rozwiązanie wzorcowe i idę dalej", correct: false, why: "Bez samodzielnego napisania rozwiązania niewiele zostaje w pamięci. Jeśli już patrzysz, rozwiąż zadanie ponownie od zera za dzień."}
:::

## Telefon i komputer

- **Telefon (codziennie, 5–15 min):** powtórki, nowe lekcje teorii, quizy. Działa bez internetu.
- **Komputer (4–5 razy w tygodniu):** zadania z kodem (`learn task …`), projekty, terminal, kursy z ćwiczeniami.
- **Plan** (zakładka Więcej) mówi, co robić w danym miesiącu. Zasada złego tygodnia: jeśli nie zdążysz, nie
  nadrabiasz wszystkiego. Przenosisz tylko najważniejszy cel, resztę skreślasz. Ciągłość jest ważniejsza niż komplet.

:::flashcard{id=dwie-najlepsze}
front: "Które dwie techniki nauki mają najmocniejsze potwierdzenie w badaniach (Dunlosky i in., 2013)?"
back: "Sprawdzanie się (*practice testing*, przypominanie z pamięci) i rozkładanie nauki w czasie (*distributed practice*)."
:::

:::flashcard{id=zly-tydzien}
front: "Co robisz, gdy tydzień poszedł źle i plan się nie udał?"
back: "Nie nadrabiam wszystkiego. Przenoszę tylko najważniejszy cel tygodnia, resztę skreślam, a powtórki robię dalej codziennie."
:::
