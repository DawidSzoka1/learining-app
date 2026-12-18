---
id: d01-git.l03
title: "Cofanie zmian, reflog i praca z pull requestami"
estimated_minutes: 45
objectives:
  - "Wiem, co reset --soft, --mixed i --hard robią z HEAD, indexem i working tree"
  - "Odróżniam reset od revert i wiem, którego użyć na wspólnej gałęzi"
  - "Umiem odzyskać „utracone” commity z reflogu"
  - "Znam przebieg pracy z pull requestem i trzy metody scalania na GitHubie"
sources:
  - title: "Pro Git, rozdz. 7.7: Reset Demystified"
    url: "https://git-scm.com/book/en/v2/Git-Tools-Reset-Demystified"
    kind: book
  - title: "Dokumentacja: git-reflog"
    url: "https://git-scm.com/docs/git-reflog"
    kind: docs
  - title: "Dokumentacja: git-push (opcja --force-with-lease)"
    url: "https://git-scm.com/docs/git-push"
    kind: docs
  - title: "GitHub Docs: About pull request merges"
    url: "https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/incorporating-changes-from-a-pull-request/about-pull-request-merges"
    kind: docs
---
## git reset: przesuwanie gałęzi wstecz
`git reset <commit>` **przesuwa obecną gałąź** na wskazany commit. Trzy tryby różnią się tym, co dzieje się
z indexem i plikami na dysku:

| Tryb | Gałąź (HEAD) | Index | Working tree | Efekt |
|---|---|---|---|---|
| `--soft` | przesunięta | bez zmian | bez zmian | zmiany z cofniętych commitów czekają w indexie, gotowe do commita |
| `--mixed` (domyślny) | przesunięta | wyczyszczony do stanu commita | bez zmian | zmiany zostają w plikach, ale nie są w indexie |
| `--hard` | przesunięta | wyczyszczony | **nadpisany** | pliki wyglądają jak we wskazanym commicie |

Zapamiętaj to jako trzy kroki, z których każdy tryb wykonuje o jeden więcej: przesuń gałąź (soft), dopasuj
index (mixed), dopasuj pliki (hard).

Typowe użycia:

- `git reset --soft HEAD~3`, a potem jeden `git commit`: trzy ostatnie commity stają się jednym.
- `git reset HEAD~1`: „cofnij commit, ale zostaw mi zmiany w plikach, chcę je podzielić inaczej”.
- `git reset --hard HEAD~1`: „wyrzuć ostatni commit razem ze zmianami”.

`--hard` jest jedyną z tych komend, która niszczy **niezacommitowane** zmiany w śledzonych plikach. Tego,
co nigdy nie trafiło do commita, Git nie odzyska.

:::match{id=tryby-reset}
question: "Dopasuj komendę do stanu po jej wykonaniu"
pairs:
  - {left: "git reset --soft HEAD~1", right: "zmiany z cofniętego commita są w indexie"}
  - {left: "git reset HEAD~1", right: "zmiany są w plikach, ale poza indexem"}
  - {left: "git reset --hard HEAD~1", right: "zmian nie ma ani w indexie, ani w plikach"}
explanation: "Bez opcji działa tryb `--mixed`. We wszystkich trzech przypadkach gałąź wskazuje teraz poprzedni commit."
:::

:::quiz_single{id=reset-hard-niezapisane}
question: "Masz niezacommitowane zmiany w śledzonym pliku i wpisujesz `git reset --hard HEAD`. Co się stanie?"
options:
  - {text: "Zmiany przepadną bezpowrotnie, bo nigdy nie były zapisane jako commit", correct: true}
  - {text: "Zmiany trafią do stasha", correct: false, why: "Reset niczego nie odkłada. Do stasha trzeba je odłożyć samodzielnie przez `git stash`."}
  - {text: "Zmiany da się odzyskać z reflogu", correct: false, why: "Reflog pamięta pozycje HEAD i gałęzi, czyli commity. Niezacommitowanej treści pliku tam nie ma."}
explanation: "Wyjątek: jeśli zmiana przeszła przez `git add`, jej blob istnieje w bazie i da się go znaleźć przez `git fsck --lost-found`, ale to żmudne."
:::

## git revert: cofnięcie przez nowy commit
`git revert <commit>` nie rusza historii. Tworzy **nowy commit**, który wprowadza zmianę **odwrotną** do
wskazanego commita.

```
reset:   A --- B --- C          ->   A --- B            (C znika z gałęzi)
revert:  A --- B --- C          ->   A --- B --- C --- C'   (C' odwraca C)
```

Kiedy co?

- Commit jest **tylko u Ciebie**: możesz użyć `reset`, bo nikt nie ma starej historii.
- Commit jest już na **wspólnej gałęzi**: używasz `revert`. Historia tylko rośnie, więc nikomu nic się nie
  rozjeżdża, a w logu zostaje ślad, co i dlaczego cofnięto.

Cofanie **merge commita** wymaga wskazania, który rodzic jest „linią główną”: `git revert -m 1 <merge>` cofa to,
co scalenie wniosło względem pierwszego rodzica. Bez `-m` Git odmówi, bo nie wie, którą stronę zostawić.

:::quiz_single{id=revert-czy-reset}
question: "Wadliwy commit jest od wczoraj na `main` i pobrało go pięć osób. Jak go cofnąć?"
options:
  - {text: "`git revert <hash>` i zwykły push", correct: true}
  - {text: "`git reset --hard <hash>~1` i `git push --force`", correct: false, why: "To usuwa z `main` commity, które inni już mają; przy następnym pushu ktoś może je przywrócić albo stracić własną pracę."}
  - {text: "`git commit --amend` z poprawką", correct: false, why: "Amend zmienia tylko ostatni commit i też przepisuje historię, więc wymagałby force push na wspólną gałąź."}
:::

## Reflog: siatka bezpieczeństwa
Git zapisuje lokalnie **każdą zmianę pozycji HEAD i gałęzi**: commit, reset, rebase, switch, merge. Ten dziennik
to **reflog**.

```
ca7ad65 HEAD@{0}: reset: moving to HEAD~2
ddfd7e2 HEAD@{1}: commit: commit 4 (trzeci raz)
27a6e37 HEAD@{2}: reset: moving to HEAD~1
```

`HEAD@{1}` znaczy „tam, gdzie HEAD był jeden ruch temu”. Jeśli po `git reset --hard` albo nieudanym rebase
„zniknęły” commity, to one nadal są w bazie obiektów. Wystarczy odczytać hash z `git reflog` i wrócić:

```bash
git reset --hard 'HEAD@{1}'
```

Trzy rzeczy, które trzeba wiedzieć:

- Reflog jest **lokalny**. Nie jest wysyłany przez `push` i nie ma go w świeżym klonie.
- Wpisy wygasają: domyślnie po 90 dniach, a wpisy o commitach nieosiągalnych z żadnej gałęzi po 30 dniach.
  Potem `git gc` może usunąć osierocone obiekty.
- Reflog pamięta **commity**. Nie uratuje zmian, które nigdy nie zostały zacommitowane.

Wniosek praktyczny: commituj często. Commit, nawet brzydki, da się prawie zawsze odzyskać.

:::quiz_single{id=reflog-odzysk}
question: "Zrobiłeś `git reset --hard HEAD~3` i zorientowałeś się, że trzy commity były potrzebne. Co robisz?"
options:
  - {text: "`git reflog`, odczytuję pozycję sprzed resetu i robię `git reset --hard` na ten wpis", correct: true}
  - {text: "Nic się nie da zrobić, `--hard` usuwa commity z dysku", correct: false, why: "Reset przesuwa tylko wskaźnik gałęzi. Obiekty commitów zostają w bazie i są osiągalne z reflogu."}
  - {text: "`git revert HEAD`", correct: false, why: "Revert odwróciłby zmiany z obecnego ostatniego commita, a nie przywrócił trzy usunięte z gałęzi."}
:::

:::true_false{id=reflog-lokalny}
statement: "Po sklonowaniu repozytorium na nowy komputer masz dostęp do reflogu z poprzedniego komputera."
answer: false
why: "Reflog to lokalny dziennik ruchów wskaźników w danym klonie. Nie jest częścią historii i nie jest przesyłany przez push ani clone."
:::

## Mniejsze narzędzia: restore, amend, stash, cherry-pick
- **`git restore plik`**: wyrzuca niezacommitowane zmiany w pliku (przywraca wersję z indexu).
  **`git restore --staged plik`** wyjmuje plik z indexu, ale zostawia zmiany na dysku.
- **`git commit --amend`**: zastępuje ostatni commit nowym (poprawiona wiadomość albo dołożone pliki).
  To przepisanie historii, więc tylko dla commitów, których jeszcze nikt nie pobrał.
- **`git stash`**: odkłada niezacommitowane zmiany na stos i czyści katalog roboczy. `git stash pop` przywraca je
  i usuwa ze stosu. Przydatne, gdy musisz na chwilę przełączyć gałąź.
- **`git cherry-pick <hash>`**: kopiuje **jeden commit** na obecną gałąź jako nowy commit (nowy hash). Typowe
  użycie: przeniesienie pilnej poprawki z `main` na gałąź wydania.

:::quiz_single{id=restore-staged}
question: "Zrobiłeś `git add sekret.env` przez pomyłkę, ale jeszcze nie było commita. Jak wyjąć plik z indexu, nie tracąc go z dysku?"
options:
  - {text: "`git restore --staged sekret.env`", correct: true}
  - {text: "`git restore sekret.env`", correct: false, why: "Bez `--staged` komenda dotyczy working tree: przywraca plik do wersji z indexu, a nie wyjmuje go z indexu."}
  - {text: "`git reset --hard`", correct: false, why: "To skasowałoby też wszystkie inne niezacommitowane zmiany w śledzonych plikach."}
explanation: "Jeśli sekret trafił już do commita i na serwer, samo usunięcie go z historii nie wystarczy: trzeba go unieważnić (wygenerować nowy)."
:::

## Zdalne repozytorium i bezpieczny force push
**Remote** (np. `origin`) to inne repozytorium. Twoje repo trzyma **gałęzie śledzące** (remote-tracking
branches), np. `origin/main`: lokalną kopię tego, gdzie zdalna gałąź była przy ostatnim kontakcie.

- `git fetch` pobiera nowe obiekty i przesuwa `origin/*`. **Nie zmienia** Twoich gałęzi ani plików.
- `git pull` to `fetch`, a potem scalenie `origin/main` do Twojej gałęzi (`merge` albo, z `--rebase`, `rebase`).
- `git push` wysyła commity i prosi serwer o przesunięcie gałęzi. Serwer zgadza się bez pytań tylko na
  **fast-forward**. Jeśli zdalna gałąź ma commity, których nie masz, push zostaje odrzucony (`non-fast-forward`).

Po `rebase` albo `amend` wypchniętej gałęzi push zawsze będzie odrzucony, bo zastąpiłeś commity innymi.
Wtedy potrzebne jest wymuszenie, ale w bezpiecznej wersji:

```bash
git push --force-with-lease
```

`--force` nadpisuje zdalną gałąź bez względu na to, co na niej jest. `--force-with-lease` nadpisuje ją tylko
wtedy, gdy zdalna gałąź jest dokładnie tam, gdzie wskazuje Twoje `origin/<gałąź>`. Jeśli ktoś w międzyczasie
coś dopchnął, komenda odmówi, zamiast skasować cudzą pracę.

:::quiz_single{id=force-lease}
question: "Czym `git push --force-with-lease` różni się od `git push --force`?"
options:
  - {text: "Odmawia nadpisania, jeśli zdalna gałąź zmieniła się od Twojego ostatniego pobrania", correct: true}
  - {text: "Działa tylko na gałęzi `main`", correct: false, why: "Opcja działa na dowolnej gałęzi; na `main` force push jest zwykle w ogóle zablokowany regułami repozytorium."}
  - {text: "Robi przed wysłaniem automatyczny rebase", correct: false, why: "Niczego nie scala ani nie przepisuje; tylko sprawdza warunek przed nadpisaniem."}
:::

## Pull request: jak zmiana trafia do main
W firmach nikt nie pushuje prosto do `main`. Zmiana przechodzi przez **pull request (PR)**: prośbę o scalenie
gałęzi, na której odbywa się przegląd kodu (code review) i automatyczne testy.

Typowy przebieg:

1. `git switch -c feature/logowanie` od aktualnego `main`.
2. Małe, logiczne commity z wiadomościami, które mówią **dlaczego**.
3. `git push -u origin feature/logowanie` i otwarcie PR (w przeglądarce albo `gh pr create`).
4. CI uruchamia testy; recenzent komentuje; dopychasz kolejne commity na tę samą gałąź.
5. Jeśli `main` uciekł do przodu: aktualizujesz gałąź (rebase na `main` albo merge `main` do gałęzi).
6. Po akceptacji PR jest scalany, a gałąź usuwana.

GitHub oferuje trzy metody scalenia PR:

| Metoda | Co trafia na `main` | Kiedy |
|---|---|---|
| **Create a merge commit** | wszystkie commity z gałęzi i merge commit | chcesz zachować pełną historię gałęzi |
| **Squash and merge** | **jeden** nowy commit ze wszystkimi zmianami PR | commity robocze („fix”, „wip”) nie są nic warte osobno |
| **Rebase and merge** | commity z gałęzi odtworzone na czubku `main`, bez merge commita | chcesz liniowej historii i zachowania pojedynczych commitów |

Wspólną gałąź chronią **reguły** (branch protection rules albo rulesets): wymagany PR, wymagana liczba
akceptacji, wymagane zielone testy, zakaz force push.

Dobry PR jest **mały** (łatwiej go zrozumieć i wycofać), robi **jedną rzecz** i ma opis: co, dlaczego i jak
to sprawdzić.

:::quiz_single{id=squash}
question: "PR ma 7 commitów roboczych. Scalasz go metodą „Squash and merge”. Co pojawi się na `main`?"
options:
  - {text: "Jeden nowy commit zawierający wszystkie zmiany z PR", correct: true}
  - {text: "Siedem commitów i jeden merge commit", correct: false, why: "To efekt metody „Create a merge commit”."}
  - {text: "Siedem commitów odtworzonych bez merge commita", correct: false, why: "To efekt metody „Rebase and merge”."}
explanation: "Po squashu commit na `main` ma inny hash niż commity na gałęzi, więc lokalną gałąź usuwa się przez `git branch -D`; zwykłe `-d` uzna ją za niescaloną."
:::

## Ćwiczenia w terminalu (na komputerze)
**a) Repozytorium z czterema commitami:**
```bash
git init undo-lab && cd undo-lab
```
```bash
for i in 1 2 3 4; do echo "linia $i" >> notes.txt; git add .; git commit -qm "commit $i"; done
```
```bash
git log --oneline
```
Cztery commity, od `commit 4` na górze do `commit 1`.

**b) Reset `--soft`:**
```bash
git reset --soft HEAD~1 && git status --short
```
Wypisze `M  notes.txt` z literą M w **pierwszej** kolumnie: zmiana jest w indexie.
```bash
git commit -qm "commit 4 (ponownie)"
```

**c) Reset domyślny (`--mixed`):**
```bash
git reset HEAD~1
```
```bash
git status --short
```
Wypisze ` M notes.txt` z literą M w **drugiej** kolumnie: zmiana jest w pliku, ale poza indexem.
```bash
git add . && git commit -qm "commit 4 (trzeci raz)"
```

**d) Reset `--hard` i ratunek z reflogu:**
```bash
git reset --hard HEAD~2
```
```bash
cat notes.txt
```
Zostały tylko `linia 1` i `linia 2`, a `git log --oneline` pokazuje dwa commity.
```bash
git reflog
```
Pierwszy wpis to `HEAD@{0}: reset: moving to HEAD~2`, a drugi to `HEAD@{1}: commit: commit 4 (trzeci raz)`.
```bash
git reset --hard 'HEAD@{1}'
```
```bash
cat notes.txt
```
Znów są cztery linie. Commity nigdy nie zniknęły, tylko gałąź na nie nie wskazywała.

**e) Revert:**
```bash
git revert --no-edit HEAD
```
```bash
git log --oneline
```
Na górze jest nowy commit `Revert "commit 4 (trzeci raz)"`, a pod nim cofany commit, który **został** w historii.
Plik `notes.txt` ma znów trzy linie.

**f) Restore i stash:**
```bash
echo "w trakcie" >> notes.txt && git stash
```
```bash
git status --short
```
Nic nie wypisze: katalog roboczy jest czysty. `git stash list` pokazuje jeden wpis `stash@{0}`.
```bash
git stash pop
```
Zmiana wróciła (` M notes.txt`). Teraz ją wyrzuć:
```bash
git restore notes.txt
```
`git status --short` znów nic nie wypisuje.

**g) Odrzucony push i `--force-with-lease`:** zdalne repozytorium udaje katalog obok.
```bash
git init -q --bare ../remote.git && git remote add origin ../remote.git
```
```bash
git push -u origin main
```
Wypisze `* [new branch]      main -> main`. Teraz przepisz ostatni commit:
```bash
git commit --amend -m "Cofniecie commita 4"
```
```bash
git push
```
Push zostanie odrzucony: `! [rejected]        main -> main (non-fast-forward)`.
```bash
git push --force-with-lease
```
Wypisze linię ze znakiem `+` i dopiskiem `(forced update)`. Tu było to bezpieczne, bo zdalne repo jest tylko Twoje.

**h) Dla chętnych:** przejdź sekcję „Remote” na [Learn Git Branching](https://learngitbranching.js.org/)
i otwórz prawdziwy PR we własnym repozytorium na GitHubie, a potem scal go metodą „Squash and merge”.

## Sprawdź się

:::quiz_single{id=revert-merge}
question: "Dlaczego `git revert <merge-commit>` bez dodatkowej opcji kończy się błędem?"
options:
  - {text: "Merge commit ma dwóch rodziców i Git nie wie, względem którego liczyć cofane zmiany; trzeba podać `-m 1` albo `-m 2`", correct: true}
  - {text: "Merge commitów nie da się cofać", correct: false, why: "Da się: `git revert -m 1 <hash>` cofa to, co scalenie wniosło do pierwszego rodzica."}
  - {text: "Revert działa tylko na ostatnim commicie", correct: false, why: "Revert przyjmuje dowolny commit z historii."}
:::

:::quiz_multi{id=przepisuja-historie}
question: "Które komendy tworzą nowe commity w miejsce istniejących, czyli przepisują historię? Zaznacz wszystkie."
options:
  - {text: "`git commit --amend`", correct: true}
  - {text: "`git rebase main`", correct: true}
  - {text: "`git revert HEAD`", correct: false, why: "Revert dodaje nowy commit na końcu i nie zmienia istniejących."}
  - {text: "`git merge feature`", correct: false, why: "Merge dodaje najwyżej jeden merge commit; istniejące commity zostają nietknięte."}
  - {text: "`git fetch`", correct: false, why: "Fetch tylko pobiera obiekty i przesuwa gałęzie śledzące."}
:::

:::cloze{id=pull-sklad}
text: "Komenda git pull to dwa kroki: najpierw git {{c1::fetch}}, a potem scalenie pobranej gałęzi przez merge albo, z opcją --rebase, przez {{c2::rebase}}."
accept:
  c1: ["fetch"]
  c2: ["rebase"]
explanation: "Gdy gałęzie się rozeszły, a nie ustawiono sposobu łączenia, nowsze wersje Gita przerywają `pull` i każą wybrać: `--rebase`, `--no-rebase` albo `--ff-only`."
:::

:::quiz_single{id=pr-aktualizacja}
question: "Twój PR ma konflikt z `main`, a na Twojej gałęzi pracujesz sam. Recenzent prosi o aktualizację. Który zestaw kroków jest poprawny?"
options:
  - {text: "`git fetch`, `git rebase origin/main`, rozwiązanie konfliktów, `git push --force-with-lease`", correct: true}
  - {text: "`git fetch`, `git rebase origin/main`, `git push`", correct: false, why: "Po rebase gałąź ma nowe hashe, więc zwykły push zostanie odrzucony jako non-fast-forward."}
  - {text: "`git switch main`, `git reset --hard feature`, `git push --force`", correct: false, why: "To nadpisałoby wspólną gałąź `main` z pominięciem przeglądu; reguły repozytorium zwykle to blokują."}
explanation: "Alternatywa bez przepisywania historii: `git merge origin/main` na swojej gałęzi i zwykły push."
:::

:::flashcard{id=fiszka-reset}
front: "reset --soft, --mixed, --hard: co każdy zmienia?"
back: "Wszystkie przesuwają obecną gałąź. `--soft`: nic więcej (zmiany zostają w indexie). `--mixed` (domyślny): dodatkowo czyści index (zmiany zostają w plikach). `--hard`: dodatkowo nadpisuje pliki; niezacommitowane zmiany przepadają."
:::

:::flashcard{id=fiszka-reflog}
front: "Co to reflog i czego nie uratuje?"
back: "Lokalny dziennik każdej zmiany pozycji HEAD i gałęzi. Pozwala wrócić do commitów „utraconych” po reset, rebase czy amend (`git reflog`, potem `git reset --hard HEAD@{n}`). Nie jest wysyłany na serwer, wpisy wygasają (domyślnie 90 i 30 dni) i nie zawiera zmian, które nigdy nie były commitem."
:::
