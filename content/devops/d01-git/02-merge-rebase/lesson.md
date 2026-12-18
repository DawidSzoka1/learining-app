---
id: d01-git.l02
title: "Merge, rebase i konflikty"
estimated_minutes: 40
objectives:
  - "Odróżniam fast-forward od scalenia trójstronnego i wiem, kiedy powstaje merge commit"
  - "Rozumiem, że rebase tworzy nowe commity, i znam zasadę, kiedy go nie używać"
  - "Umiem przeczytać znaczniki konfliktu i dokończyć albo przerwać scalanie"
  - "Potrafię uzasadnić wybór merge albo rebase na rozmowie"
sources:
  - title: "Pro Git, rozdz. 3.2: Basic Branching and Merging"
    url: "https://git-scm.com/book/en/v2/Git-Branching-Basic-Branching-and-Merging"
    kind: book
  - title: "Pro Git, rozdz. 3.6: Rebasing"
    url: "https://git-scm.com/book/en/v2/Git-Branching-Rebasing"
    kind: book
  - title: "Dokumentacja: git-merge"
    url: "https://git-scm.com/docs/git-merge"
    kind: docs
---
## Fast-forward: gałąź tylko się przesuwa
Zrobiłeś gałąź `feature` z `main`, dodałeś commit B, a na `main` w tym czasie nic się nie wydarzyło:

```
A --- B
^     ^
main  feature
```

`git merge feature` wykonane na `main` nie ma czego łączyć. Git po prostu **przesuwa wskaźnik `main` do przodu**
na commit B. To się nazywa **fast-forward** („przewinięcie”). Nie powstaje żaden nowy commit, a historia zostaje
linią prostą.

Fast-forward jest możliwy tylko wtedy, gdy obecna gałąź jest **przodkiem** gałęzi scalanej, czyli gdy od
rozgałęzienia nie doszedł na niej żaden commit.

Jeśli zespół chce zawsze widzieć w historii moment scalenia, używa `git merge --no-ff`. Ta opcja wymusza commit
scalający nawet tam, gdzie wystarczyłoby przesunięcie wskaźnika.

:::quiz_single{id=kiedy-ff}
question: "Kiedy `git merge feature` na gałęzi `main` zakończy się jako fast-forward?"
options:
  - {text: "Gdy `main` nie dostał żadnego commita od momentu odgałęzienia `feature`", correct: true}
  - {text: "Gdy `feature` ma tylko jeden commit", correct: false, why: "Liczba commitów na `feature` nie ma znaczenia; ważne, czy `main` poszedł własną drogą."}
  - {text: "Zawsze, o ile nie ma konfliktów", correct: false, why: "Brak konfliktów nie wystarcza. Jeśli obie gałęzie mają własne commity, potrzebny jest commit scalający."}
:::

## Scalenie trójstronne i merge commit
Częściej obie gałęzie idą do przodu:

```
A --- B --- D        main
       \
        C            login
```

Teraz `main` (D) nie jest przodkiem `login` (C), więc przesunięcie wskaźnika nie wystarczy. Git robi
**scalenie trójstronne** (three-way merge). Bierze trzy migawki:

1. **wspólnego przodka** obu gałęzi (merge base, tutaj B),
2. czubek Twojej gałęzi (D),
3. czubek gałęzi scalanej (C).

Dla każdego fragmentu sprawdza, kto go zmienił względem przodka. Jeśli tylko jedna strona, bierze jej wersję.
Jeśli żadna, zostawia. Jeśli obie zmieniły to samo miejsce inaczej, zgłasza **konflikt**.

Wynikiem jest **merge commit**: commit z **dwoma rodzicami**.

```
A --- B --- D --- M   main
       \         /
        C ------     login
```

Pierwszy rodzic (`M^1`) to gałąź, na której byłeś, a drugi (`M^2`) to gałąź scalana. Ta kolejność ma znaczenie
przy cofaniu scalenia, do czego wrócimy w następnej lekcji.

:::quiz_single{id=merge-base}
question: "Po co Gitowi wspólny przodek (merge base) przy scalaniu dwóch gałęzi?"
options:
  - {text: "Żeby ustalić, która strona zmieniła dany fragment; bez przodka widać tylko, że wersje się różnią", correct: true}
  - {text: "Żeby wiedzieć, która gałąź jest starsza i ma pierwszeństwo", correct: false, why: "Git nie daje pierwszeństwa żadnej gałęzi ze względu na wiek."}
  - {text: "Żeby cofnąć obie gałęzie do tego commita przed scaleniem", correct: false, why: "Scalanie niczego nie cofa; przodek służy tylko do porównania."}
explanation: "Jeśli przodek ma `port = 8000`, moja gałąź też, a Twoja ma `8080`, to wiadomo, że zmiana pochodzi od Ciebie i można ją wziąć bez pytania."
:::

## Konflikty: skąd się biorą i jak je czytać
Konflikt powstaje, gdy **obie strony zmieniły ten sam fragment** pliku (albo jedna zmieniła plik, a druga go
usunęła). Git nie zgaduje. Zatrzymuje scalanie i wpisuje do pliku obie wersje:

```
<<<<<<< HEAD
port = 9000
=======
port = 8080
>>>>>>> port-a
debug = false
```

- Między `<<<<<<< HEAD` a `=======` jest **Twoja** wersja, czyli z gałęzi, na której jesteś.
- Między `=======` a `>>>>>>> port-a` jest wersja z gałęzi **scalanej**.
- Linie poza znacznikami (`debug = false`) scaliły się bez problemu.

Procedura jest zawsze ta sama:

1. `git status` pokaże pliki w sekcji „Unmerged paths”.
2. Edytujesz plik tak, żeby zawierał poprawną treść, i **usuwasz wszystkie znaczniki**.
3. `git add plik` oznacza konflikt jako rozwiązany.
4. `git commit` kończy scalanie (przy rebase: `git rebase --continue`).

Jeśli się zgubisz, `git merge --abort` przywraca stan sprzed scalania.

Rozwiązanie konfliktu to nie zawsze „moje albo ich”. Często poprawna treść łączy obie zmiany, dlatego po
rozwiązaniu trzeba uruchomić testy.

:::quiz_single{id=znaczniki}
question: "Podczas `git merge port-a` na gałęzi `main` widzisz w pliku blok ze znacznikami. Co jest między `<<<<<<< HEAD` a `=======`?"
options:
  - {text: "Wersja z `main`, czyli z gałęzi, na której wykonano merge", correct: true}
  - {text: "Wersja z gałęzi `port-a`", correct: false, why: "Wersja gałęzi scalanej jest w dolnej części, między `=======` a `>>>>>>> port-a`."}
  - {text: "Wersja ze wspólnego przodka", correct: false, why: "Przodka domyślnie nie widać. Pokazuje go dopiero styl `diff3` lub `zdiff3` (ustawienie `merge.conflictStyle`)."}
:::

:::order{id=rozwiazanie-konfliktu}
question: "Ułóż kroki rozwiązywania konfliktu przy `git merge`."
steps:
  - "`git status`: sprawdzasz, które pliki są w „Unmerged paths”"
  - "Edytujesz plik: zostawiasz poprawną treść i usuwasz znaczniki"
  - "`git add plik`: oznaczasz konflikt jako rozwiązany"
  - "`git commit`: powstaje merge commit"
explanation: "`git add` nie sprawdza, czy znaczniki zniknęły. Jeśli je zostawisz, trafią do commita, dlatego warto przejrzeć `git diff --staged` i uruchomić testy."
:::

## Rebase: te same zmiany, nowe commity
Wróćmy do rozgałęzionej historii. Zamiast scalać, możesz **przenieść** swoje commity na czubek `main`:

```
przed:   A --- B --- D        main
                \
                 C            login

po `git rebase main` na gałęzi login:

         A --- B --- D        main
                      \
                       C'     login
```

Rebase robi trzy rzeczy: znajduje wspólnego przodka (B), odkłada na bok commity, które są tylko na Twojej
gałęzi (C), a potem **odtwarza je po kolei** na nowej podstawie (D).

Najważniejsze: **C' to nowy commit**. Ma tę samą zmianę i wiadomość co C, ale innego rodzica, a więc inny hash.
Stary C nadal istnieje w bazie obiektów, tylko gałąź już na niego nie wskazuje.

Po rebase `main` jest przodkiem `login`, więc scalenie będzie zwykłym fast-forward i historia zostanie liniowa.

Konflikty przy rebase rozwiązuje się tak samo, ale kończy się komendą `git rebase --continue`, a rezygnuje przez
`git rebase --abort`. Uwaga na pułapkę: w trakcie rebase `HEAD` to **nowa podstawa** (np. `main`), a dolna część
bloku konfliktu to Twój odtwarzany commit. Jest odwrotnie niż przy merge.

**Rebase interaktywny** (`git rebase -i HEAD~3`) pozwala przed wysłaniem uporządkować własne commity: połączyć
kilka w jeden (`squash`, `fixup`), zmienić wiadomość (`reword`), zmienić kolejność albo usunąć commit (`drop`).

:::quiz_single{id=rebase-hash}
question: "Gałąź `login` ma commit C o hashu `0d3cdb6`. Robisz `git rebase main` i nie ma konfliktów. Co jest prawdą?"
options:
  - {text: "Na `login` jest nowy commit z tą samą zmianą, ale innym hashem; `0d3cdb6` został osierocony", correct: true}
  - {text: "Commit `0d3cdb6` został przeniesiony i zachował hash, bo zmiana jest ta sama", correct: false, why: "Hash zależy od rodzica. Nowy rodzic oznacza nowy hash."}
  - {text: "Na `login` powstał merge commit łączący C i `main`", correct: false, why: "Rebase nie tworzy merge commitów; odtwarza commity jeden po drugim."}
:::

## Merge czy rebase? Zasada bezpieczeństwa
Oba sposoby dają ten sam końcowy kod. Różnią się **historią**.

| | Merge | Rebase |
|---|---|---|
| Historia | prawdziwa: widać rozgałęzienie i moment scalenia | liniowa: wygląda, jakby praca szła po kolei |
| Istniejące commity | nietknięte | zastąpione nowymi (nowe hashe) |
| Konflikty | rozwiązujesz raz, w merge commicie | możliwe przy każdym odtwarzanym commicie |
| Ryzyko | „szum” z merge commitów | zepsucie pracy innym, jeśli przepiszesz wspólną historię |

**Złota zasada rebase:** nie rób rebase commitów, które są już na wspólnej gałęzi i ktoś mógł na nich oprzeć
pracę. Po rebase Twoja gałąź i gałąź kolegi mają „te same” zmiany pod różnymi hashami, a następne scalenie daje
duplikaty i konflikty.

Typowy, bezpieczny schemat w firmach:

- **Własną** gałąź z funkcją aktualizujesz przez `git rebase main` (albo `git pull --rebase`). Nikt poza Tobą
  na niej nie pracuje, więc przepisanie historii nikomu nie szkodzi.
- Do **wspólnej** gałęzi `main` zmiany wchodzą przez pull request, a nie przez przepisywanie historii.

Po rebase gałęzi, którą już wypchnąłeś, zwykły `git push` zostanie odrzucony, bo zdalna gałąź ma stare commity.
Potrzebny jest `git push --force-with-lease`, opisany w następnej lekcji.

:::quiz_single{id=zlota-zasada}
question: "Którą gałąź można bezpiecznie przepisać przez rebase?"
options:
  - {text: "Własną gałąź z funkcją, na której nikt inny nie opiera pracy", correct: true}
  - {text: "`main`, z którego korzysta cały zespół", correct: false, why: "Każdy, kto ma stare commity, dostanie rozjechaną historię i duplikaty zmian."}
  - {text: "Każdą, o ile nie ma konfliktów", correct: false, why: "Problemem nie są konflikty, tylko zmiana hashy commitów, które inni już mają."}
:::

## Ćwiczenia w terminalu (na komputerze)
Zrobisz po kolei: fast-forward, scalenie trójstronne, konflikt i rebase. Po każdym kroku patrz na graf.

**a) Przygotowanie:**
```bash
git init merge-lab && cd merge-lab
```
```bash
echo "port = 8000" > config.txt && git add . && git commit -m "A: start"
```

**b) Fast-forward:**
```bash
git switch -c feature
```
```bash
echo "debug = false" >> config.txt && git commit -am "B: debug"
```
```bash
git switch main && git merge feature
```
W wyniku jest słowo `Fast-forward`. `git log --oneline --graph` pokazuje prostą linię z dwoma commitami.

**c) Scalenie trójstronne:**
```bash
git switch -c login
```
```bash
echo "login" > login.txt && git add . && git commit -m "C: login"
```
```bash
git switch main
```
```bash
echo "docs" > README.md && git add . && git commit -m "D: readme"
```
```bash
git merge login -m "Merge login"
```
Wypisze `Merge made by the 'ort' strategy.` (`ort` to domyślna strategia scalania).
```bash
git log --oneline --graph
```
Graf rozdziela się i schodzi w commicie `Merge login`.
```bash
git cat-file -p HEAD
```
Są dwie linie `parent`: to merge commit.

**d) Konflikt:**
```bash
git switch -c port-a
```
```bash
sed -i 's/8000/8080/' config.txt && git commit -am "E: port 8080"
```
```bash
git switch main
```
```bash
sed -i 's/8000/9000/' config.txt && git commit -am "F: port 9000"
```
```bash
git merge port-a
```
Wypisze `CONFLICT (content): Merge conflict in config.txt`. (Na macOS `sed -i` wymaga pustego argumentu: `sed -i ''`.)
```bash
cat config.txt
```
Zobaczysz blok ze znacznikami: `port = 9000` w części `HEAD` i `port = 8080` w części `port-a`.
```bash
git status --short
```
Wypisze `UU config.txt` (U jak unmerged, po obu stronach). Rozwiąż konflikt, wybierając 8080:
```bash
printf 'port = 8080\ndebug = false\n' > config.txt
```
```bash
git add config.txt && git commit -m "Merge port-a: zostaje 8080"
```

**e) Rebase:** utwórz gałąź od commita sprzed scalenia i dodaj na niej commit.
```bash
git switch -c search HEAD~1
```
```bash
echo "search" > search.txt && git add . && git commit -m "G: search"
```
```bash
git log --oneline --graph --all
```
Zapamiętaj skrócony hash commita `G: search`. Gałąź `search` odchodzi od `F: port 9000` i nie zawiera scalenia.
```bash
git rebase main
```
Wypisze `Successfully rebased and updated refs/heads/search.`
```bash
git log --oneline --graph
```
Commit `G: search` jest teraz nad commitem scalającym i ma **inny hash** niż przed chwilą.
```bash
git switch main && git merge search
```
Wynik to `Fast-forward`, bo po rebase `main` jest przodkiem `search`.

**f) Konflikt w trakcie rebase i wycofanie się:**
```bash
git switch -c port-b
```
```bash
sed -i 's/8080/7000/' config.txt && git commit -am "H: port 7000"
```
```bash
git switch main
```
```bash
sed -i 's/8080/6000/' config.txt && git commit -am "I: port 6000"
```
```bash
git switch port-b && git rebase main
```
Rebase zatrzyma się z komunikatem `CONFLICT (content)`.
```bash
cat config.txt
```
Tym razem w części `HEAD` jest `port = 6000`, czyli wersja z `main`, a Twoja zmiana (7000) jest na dole.
```bash
git rebase --abort
```
`git log --oneline -1` znów pokazuje `H: port 7000`: gałąź wróciła do stanu sprzed rebase.

## Sprawdź się

:::quiz_single{id=no-ff}
question: "Zespół chce, żeby każde scalenie gałęzi z funkcją było widoczne w historii `main` jako osobny commit, nawet gdy możliwy jest fast-forward. Czego użyć?"
options:
  - {text: "`git merge --no-ff feature`", correct: true}
  - {text: "`git merge --ff-only feature`", correct: false, why: "`--ff-only` robi odwrotnie: pozwala wyłącznie na fast-forward, a w innym wypadku kończy się błędem."}
  - {text: "`git rebase feature`", correct: false, why: "Rebase nie tworzy commita scalającego, tylko przepisuje commity obecnej gałęzi."}
:::

:::quiz_single{id=rebase-head}
question: "Podczas `git rebase main` na gałęzi `port-b` pojawia się konflikt. Co jest w bloku między `<<<<<<< HEAD` a `=======`?"
options:
  - {text: "Wersja z `main`, bo rebase odtwarza Twoje commity na czubku `main` i tam jest wtedy HEAD", correct: true}
  - {text: "Twoja wersja z `port-b`, tak samo jak przy merge", correct: false, why: "Przy rebase role są odwrócone: Twój commit jest tym, który jest właśnie nakładany, więc trafia do dolnej części."}
  - {text: "Wersja ze wspólnego przodka", correct: false, why: "Przodek nie jest pokazywany w domyślnym stylu konfliktu."}
explanation: "Z tego samego powodu opcje `--ours` i `--theirs` znaczą przy rebase odwrotnie, niż podpowiada intuicja."
:::

:::quiz_multi{id=po-rebase}
question: "Zrobiłeś rebase gałęzi, którą wcześniej wypchnąłeś na serwer. Co jest prawdą? Zaznacz wszystkie poprawne."
options:
  - {text: "Zwykły `git push` zostanie odrzucony jako non-fast-forward", correct: true}
  - {text: "Commity na gałęzi mają nowe hashe", correct: true}
  - {text: "Osoba, która oparła pracę na starych commitach, będzie miała problem przy aktualizacji", correct: true}
  - {text: "Stare commity zostały natychmiast usunięte z lokalnej bazy obiektów", correct: false, why: "Stare commity zostają w bazie i są widoczne w reflogu; Git usuwa je dopiero po czasie."}
:::

:::true_false{id=konflikt-rozne-pliki}
statement: "Jeśli dwie gałęzie zmieniły ten sam plik, ale w różnych, odległych od siebie miejscach, Git zwykle scali je bez konfliktu."
answer: true
why: "Scalenie trójstronne porównuje fragmenty, a nie całe pliki. Konflikt powstaje, gdy obie strony zmieniły te same lub sąsiadujące linie."
:::

:::match{id=komendy-w-trakcie}
question: "Dopasuj sytuację do komendy"
pairs:
  - {left: "Rezygnuję ze scalania i wracam do stanu sprzed", right: "git merge --abort"}
  - {left: "Rozwiązałem konflikt podczas rebase i idę dalej", right: "git rebase --continue"}
  - {left: "Chcę połączyć trzy ostatnie własne commity w jeden", right: "git rebase -i HEAD~3"}
  - {left: "Chcę scalić tylko wtedy, gdy nie powstanie merge commit", right: "git merge --ff-only"}
explanation: "Stan „w trakcie” scalania lub rebase zawsze pokazuje `git status`, razem z podpowiedzią, jak kontynuować albo przerwać."
:::

:::quiz_single{id=rozmowa-merge-rebase}
question: "Na rozmowie pada pytanie: „merge czy rebase?”. Która odpowiedź jest najlepsza?"
options:
  - {text: "Rebase do porządkowania i aktualizowania własnej, niewspólnej gałęzi; merge (zwykle przez pull request) do łączenia pracy ze wspólną gałęzią", correct: true}
  - {text: "Zawsze rebase, bo liniowa historia jest czytelniejsza", correct: false, why: "Rebase wspólnej gałęzi zmienia hashe commitów, które inni już mają."}
  - {text: "Zawsze merge, bo rebase gubi zmiany", correct: false, why: "Rebase nie gubi zmian; odtwarza je jako nowe commity. Ryzyko dotyczy wspólnej historii, a nie utraty kodu."}
:::

:::flashcard{id=fiszka-ff}
front: "Fast-forward a scalenie trójstronne: kiedy które?"
back: "Fast-forward: obecna gałąź jest przodkiem scalanej, więc Git tylko przesuwa wskaźnik i nie tworzy commita. Trójstronne: obie gałęzie mają własne commity; Git porównuje oba czubki ze wspólnym przodkiem i tworzy merge commit z dwoma rodzicami."
:::

:::flashcard{id=fiszka-zlota}
front: "Złota zasada rebase i dlaczego?"
back: "Nie przepisuj commitów, które są już na wspólnej gałęzi. Rebase tworzy nowe commity z nowymi hashami; kto ma stare, dostaje rozjechaną historię, duplikaty zmian i konflikty."
:::
