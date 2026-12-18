---
id: d01-git.l01
title: "Model obiektów: blob, tree, commit i gałęzie"
estimated_minutes: 40
objectives:
  - "Wiem, że Git to baza obiektów adresowana treścią, i umiem obejrzeć obiekt komendą git cat-file"
  - "Odróżniam blob, tree i commit i wiem, co każdy z nich przechowuje"
  - "Rozumiem, że gałąź i HEAD to wskaźniki, a nie kopie plików"
  - "Wiem, czym są working tree, index (staging) i repozytorium"
sources:
  - title: "Pro Git, rozdz. 10.2: Git Internals - Git Objects"
    url: "https://git-scm.com/book/en/v2/Git-Internals-Git-Objects"
    kind: book
  - title: "Pro Git, rozdz. 3.1: Branches in a Nutshell"
    url: "https://git-scm.com/book/en/v2/Git-Branching-Branches-in-a-Nutshell"
    kind: book
  - title: "Pro Git, rozdz. 10.3: Git References"
    url: "https://git-scm.com/book/en/v2/Git-Internals-Git-References"
    kind: book
---
## Git to baza obiektów adresowana treścią
Większość osób zna Gita jako zestaw komend: `add`, `commit`, `push`. Na rozmowach i przy awariach wygrywa ten,
kto wie, co te komendy robią **pod spodem**. A pod spodem Git jest zaskakująco prosty.

Katalog `.git/objects` to **baza klucz-wartość**. Wartością jest obiekt (np. treść pliku), a kluczem jest
**hash tej treści**. Domyślnie to SHA-1, czyli 40 znaków szesnastkowych, np. `ce4228a3...`. Nazywa się to
przechowywaniem adresowanym treścią (content-addressable storage).

Z tego jednego pomysłu wynikają trzy ważne własności:

- **Ta sama treść daje zawsze ten sam hash**, na każdym komputerze. Dwa identyczne pliki to jeden obiekt.
- **Obiektów się nie zmienia.** Zmiana choćby jednego bajta daje inny hash, czyli inny obiekt.
- **Hash jest sumą kontrolną.** Jeśli dysk uszkodzi obiekt, Git to wykryje, bo treść nie będzie pasować do klucza.

Git obsługuje też repozytoria z SHA-256 (`git init --object-format=sha256`), ale domyślnym formatem jest SHA-1.

:::quiz_single{id=ten-sam-plik}
question: "W repozytorium są dwa pliki o różnych nazwach i identycznej treści. Ile obiektów z treścią pliku przechowuje Git?"
options:
  - {text: "Jeden, bo klucz obiektu to hash treści, a treść jest ta sama", correct: true}
  - {text: "Dwa, bo pliki mają różne nazwy", correct: false, why: "Nazwa pliku nie jest częścią obiektu z treścią; nazwy trzyma obiekt tree."}
  - {text: "Zero, bo Git zapisuje tylko różnice między wersjami", correct: false, why: "Git zapisuje pełną treść każdej wersji pliku jako obiekt, a nie różnice."}
explanation: "To samo dzieje się w czasie: jeśli plik nie zmienił się między commitami, oba commity wskazują ten sam obiekt."
:::

## Trzy typy obiektów: blob, tree, commit
- **Blob** to sama **treść pliku**. Nie zna swojej nazwy ani uprawnień.
- **Tree** (drzewo) to **katalog**: lista wpisów „tryb, typ, hash, nazwa”. Wpis wskazuje blob (plik) albo inne
  tree (podkatalog). To tutaj mieszkają nazwy plików.
- **Commit** to mały obiekt tekstowy, który zawiera: hash **jednego tree** (stan całego projektu), hashe
  **rodziców** (poprzednich commitów), autora, committera, daty i wiadomość.

Tak wygląda prawdziwy commit obejrzany komendą `git cat-file -p HEAD`:

```
tree 38859697e146fd57101d402b7d98c8b48ebdd002
parent 7fd6d76381d16bc543f0a7c9ac37ae40b554b402
author Dawid <dawid@example.com> 1797603375 +0000
committer Dawid <dawid@example.com> 1797603375 +0000

Kopia w katalogu
```

Pierwszy commit w repozytorium nie ma rodzica. Zwykły commit ma jednego. Commit scalający (merge commit) ma
dwóch lub więcej.

Jest też czwarty typ: **tag z adnotacją** (`git tag -a`), czyli obiekt z opisem, autorem i wskazaniem na commit.

:::match{id=typy-obiektow}
question: "Dopasuj obiekt Gita do tego, co przechowuje"
pairs:
  - {left: "blob", right: "treść pliku, bez nazwy"}
  - {left: "tree", right: "listę nazw z hashami plików i podkatalogów"}
  - {left: "commit", right: "hash tree, hashe rodziców, autora i wiadomość"}
  - {left: "tag z adnotacją", right: "opis i wskazanie na commit, np. wydanie v1.0"}
explanation: "Nazwy plików są w tree, a nie w blobie. Dlatego zmiana nazwy pliku bez zmiany treści nie tworzy nowego bloba."
:::

## Commit to migawka, a hash zależy od historii
Commit wskazuje **tree całego projektu**. To znaczy, że commit jest **migawką** (snapshot) wszystkich plików, a nie
listą zmian. Różnicę (diff) Git wylicza dopiero wtedy, gdy o nią prosisz, porównując dwie migawki.

Czy to nie marnuje miejsca? Nie, bo pliki, które się nie zmieniły, są tymi samymi blobami co wcześniej. Nowy
commit dodaje tylko nowe bloby i te tree, które leżą na ścieżce do zmienionego pliku. Dodatkowo `git gc`
pakuje obiekty do plików pack i tam kompresuje podobne wersje.

Druga konsekwencja jest kluczowa dla całego modułu. Hash commita liczy się z jego treści, a w treści jest
**hash rodzica**. Dlatego:

> Nie da się zmienić starego commita. Można tylko stworzyć **nowy** commit z innym hashem, a wtedy wszystkie
> commity po nim też muszą dostać nowe hashe.

To właśnie robią `commit --amend` i `rebase`: nie poprawiają historii, tylko piszą ją od nowa. Stąd bierze się
zasada „nie przepisuj historii, którą ktoś już pobrał”.

:::quiz_single{id=migawka}
question: "Zmieniasz jedną linię w pliku `src/app.py` i robisz commit. Projekt ma 500 plików. Jakie nowe obiekty powstaną?"
options:
  - {text: "Jeden blob (nowa treść app.py), nowe tree dla `src` i dla katalogu głównego oraz commit", correct: true}
  - {text: "500 blobów, bo commit to migawka całego projektu", correct: false, why: "Migawka wskazuje istniejące bloby niezmienionych plików; nie kopiuje ich."}
  - {text: "Tylko jeden obiekt z różnicą (diff) względem poprzedniego commita", correct: false, why: "Git nie zapisuje diffów jako obiektów; diff jest liczony na żądanie z dwóch migawek."}
explanation: "Zmienia się blob, więc zmienia się hash we wpisie w tree `src`, więc zmienia się tree główne, więc powstaje nowy commit. Reszta jest współdzielona."
:::

:::true_false{id=amend-hash}
statement: "`git commit --amend`, który zmienia tylko literówkę w wiadomości, zostawia ten sam hash commita."
answer: false
why: "Wiadomość jest częścią treści commita, więc zmienia się hash. Powstaje nowy commit, a stary przestaje być wskazywany przez gałąź."
:::

## Trzy obszary: working tree, index, repozytorium
Plik w projekcie żyje w trzech miejscach naraz:

1. **Working tree** (katalog roboczy): zwykłe pliki na dysku, które edytujesz.
2. **Index**, inaczej **staging area** (poczekalnia): lista tego, co wejdzie do **następnego** commita.
   To plik `.git/index`.
3. **Repozytorium**: obiekty w `.git/objects`, czyli zapisana historia.

Komendy przenoszą treść między tymi obszarami:

- `git add plik` zapisuje treść jako blob i wpisuje ją do indexu.
- `git commit` buduje tree z indexu i tworzy commit.
- `git restore plik` przywraca plik w working tree do wersji z indexu.

`git status` pokazuje dwie różnice: „Changes to be committed” to index kontra ostatni commit, a „Changes not
staged for commit” to working tree kontra index. `git diff` pokazuje tę drugą, a `git diff --staged` tę pierwszą.

Po co poczekalnia? Żeby z bałaganu w katalogu roboczym wybrać **spójny kawałek** do jednego commita, np. przez
`git add -p`, które pyta o każdy fragment zmian osobno.

:::quiz_single{id=add-blob}
question: "Edytujesz plik, robisz `git add plik`, potem edytujesz go jeszcze raz i robisz `git commit`. Która wersja trafi do commita?"
options:
  - {text: "Wersja z chwili `git add`, bo commit powstaje z indexu", correct: true}
  - {text: "Najnowsza wersja z dysku", correct: false, why: "Commit nie czyta working tree. Druga edycja zostanie jako zmiana „not staged”."}
  - {text: "Git odmówi commita, bo plik zmienił się po `add`", correct: false, why: "To zwykła, dozwolona sytuacja: `git status` pokaże ten sam plik w obu sekcjach."}
explanation: "`git add` zapisuje blob od razu. Żeby dołączyć drugą edycję, trzeba zrobić `git add` jeszcze raz (albo `git commit -a` dla plików już śledzonych)."
:::

## Gałąź to wskaźnik, HEAD to wskaźnik na gałąź
**Gałąź (branch)** to plik w `.git/refs/heads/`, w którym jest **jeden hash commita**. Nic więcej. Utworzenie
gałęzi to zapisanie 41 bajtów, dlatego jest natychmiastowe nawet w ogromnym projekcie.

**HEAD** to plik `.git/HEAD`, który mówi, gdzie teraz jesteś. Zwykle zawiera nazwę gałęzi:

```
ref: refs/heads/main
```

Gdy robisz commit, Git tworzy obiekt commit z rodzicem równym obecnemu commitowi i **przesuwa gałąź wskazywaną
przez HEAD** na nowy commit. Inne gałęzie stoją w miejscu.

**Detached HEAD** („odłączony HEAD”) to stan, w którym `.git/HEAD` zawiera hash commita zamiast nazwy gałęzi,
np. po `git switch --detach HEAD~1` albo `git checkout v1.0`. Commity zrobione w tym stanie nie należą do żadnej
gałęzi. Po przełączeniu się gdzie indziej nic na nie nie wskazuje i z czasem zostaną usunięte. Ratunek jest
prosty: `git switch -c nowa-galaz`, zanim odejdziesz.

**Tag** to też wskaźnik na commit, ale taki, który się nie przesuwa. Tag lekki to sam wskaźnik, a tag
z adnotacją to osobny obiekt.

Przydatne zapisy: `HEAD~1` to rodzic obecnego commita, `HEAD~3` to trzy commity wstecz, a `HEAD^2` to drugi
rodzic commita scalającego.

:::quiz_single{id=galaz-wskaznik}
question: "Co fizycznie robi `git branch feature` w repozytorium z 10 000 plików?"
options:
  - {text: "Tworzy plik `.git/refs/heads/feature` z hashem obecnego commita", correct: true}
  - {text: "Kopiuje wszystkie pliki do nowego katalogu gałęzi", correct: false, why: "Tak działały stare systemy kontroli wersji. W Gicie gałąź to tylko wskaźnik."}
  - {text: "Tworzy nowy commit, który zaczyna gałąź", correct: false, why: "Nie powstaje żaden obiekt. Nowa gałąź wskazuje ten sam commit co obecna."}
:::

:::cloze{id=detached}
text: "Stan, w którym plik HEAD zawiera hash commita zamiast nazwy gałęzi, nazywa się {{c1::detached}} HEAD. Commity zrobione w tym stanie ratuje komenda git switch z opcją {{c2::-c}}, która tworzy nową gałąź."
accept:
  c1: ["detached", "odłączony", "odlaczony"]
  c2: ["-c", "c", "--create"]
explanation: "`git switch -c nazwa` tworzy gałąź wskazującą obecny commit i przełącza na nią HEAD."
:::

## Ćwiczenia w terminalu (na komputerze)
Każdą komendę wpisz samodzielnie i porównaj wynik z opisem. Hash bloba będzie u Ciebie **identyczny** jak
w tekście, a hashe commitów inne, bo zawierają Twoje dane i czas.

**a) Nowe repozytorium i wnętrze `.git`:**
```bash
git init git-lab && cd git-lab
```
```bash
ls .git
```
Zobaczysz m.in. `HEAD`, `objects` i `refs`. Katalog `objects` jest na razie pusty.

**b) Blob powstaje już przy `git add`:**
```bash
echo "wersja 1" > plik.txt
```
```bash
git hash-object plik.txt
```
Wypisze `ce4228a371711d7c1bb5040eed7572140baf6e86`. Ten hash zależy tylko od treści, więc u Ciebie jest taki sam.
```bash
git add plik.txt
```
```bash
find .git/objects -type f
```
Pojawił się plik `.git/objects/ce/4228a3...`: dwa pierwsze znaki hasha to katalog, reszta to nazwa pliku.

**c) Oglądanie obiektów:**
```bash
git cat-file -t ce4228a
```
```bash
git cat-file -p ce4228a
```
Pierwsza komenda wypisze `blob`, a druga `wersja 1`. Opcja `-t` pokazuje typ, a `-p` treść.

**d) Commit i jego tree:**
```bash
git commit -m "Pierwszy commit"
```
```bash
git cat-file -p HEAD
```
Zobaczysz linie `tree`, `author`, `committer` i wiadomość. Nie ma linii `parent`, bo to pierwszy commit.
```bash
git cat-file -p 'HEAD^{tree}'
```
Wypisze jeden wpis: `100644 blob ce4228a371711d7c1bb5040eed7572140baf6e86	plik.txt`.
```bash
find .git/objects -type f | wc -l
```
Wynik to `3`: blob, tree i commit.

**e) Ta sama treść, drugi plik:**
```bash
mkdir src && echo "wersja 1" > src/kopia.txt
```
```bash
git add . && git commit -m "Kopia w katalogu"
```
```bash
git cat-file -p 'HEAD^{tree}'
```
Zobaczysz dwa wpisy: `blob ce4228a...` dla `plik.txt` i `tree` dla `src`.
```bash
find .git/objects -type f | wc -l
```
Wynik to `6`, a nie 7: doszły commit, nowe tree główne i tree dla `src`. Blob został ten sam, bo treść jest ta sama.

**f) Gałąź i HEAD to pliki tekstowe:**
```bash
cat .git/HEAD
```
```bash
cat .git/refs/heads/main
```
Pierwsza komenda wypisze `ref: refs/heads/main`, a druga pełny hash ostatniego commita (ten sam co `git rev-parse HEAD`).
Jeśli Twoja gałąź nazywa się `master`, podstaw tę nazwę.
```bash
git switch -c feature
```
```bash
cat .git/HEAD
```
Teraz HEAD to `ref: refs/heads/feature`.
```bash
git branch -v
```
Obie gałęzie pokazują ten sam skrócony hash: to dwa wskaźniki na jeden commit.

**g) Detached HEAD:**
```bash
git switch --detach HEAD~1
```
```bash
cat .git/HEAD
```
W pliku jest teraz goły hash pierwszego commita, a `git status` zaczyna się od `HEAD detached at ...`.
```bash
git switch main
```

**h) Dwa rodzaje tagów:**
```bash
git tag v1.0 && git tag -a v1.1 -m "wydanie 1.1"
```
```bash
git cat-file -t v1.0 && git cat-file -t v1.1
```
Wypisze `commit` i `tag`: tag lekki wskazuje wprost na commit, a tag z adnotacją jest osobnym obiektem.

## Sprawdź się

:::order{id=co-robi-commit}
question: "Ułóż, co dzieje się od edycji pliku do przesunięcia gałęzi."
steps:
  - "Edytujesz plik w working tree"
  - "`git add` zapisuje treść jako blob i wpisuje ją do indexu"
  - "`git commit` buduje obiekty tree z zawartości indexu"
  - "Powstaje obiekt commit ze wskazaniem na tree i na rodzica"
  - "Gałąź wskazywana przez HEAD przesuwa się na nowy commit"
explanation: "Blob powstaje przy `add`, a tree i commit przy `commit`. Na końcu zmienia się tylko jeden mały plik w `.git/refs/heads/`."
:::

:::quiz_multi{id=co-w-commicie}
question: "Co jest zapisane w obiekcie commit? Zaznacz wszystkie poprawne."
options:
  - {text: "Hash tree z migawką całego projektu", correct: true}
  - {text: "Hashe commitów-rodziców", correct: true}
  - {text: "Autor, committer i wiadomość", correct: true}
  - {text: "Nazwa gałęzi, na której powstał", correct: false, why: "Commit nie wie, na jakiej gałęzi powstał. Gałęzie to zewnętrzne wskaźniki na commity."}
  - {text: "Lista zmienionych linii (diff)", correct: false, why: "Diff jest wyliczany przez porównanie tree commita z tree rodzica."}
:::

:::quiz_single{id=rename}
question: "Zmieniasz nazwę pliku przez `git mv stary.py nowy.py`, bez zmiany treści, i robisz commit. Co powstaje?"
options:
  - {text: "Nowe tree (z inną nazwą przy tym samym blobie) i commit; blob zostaje ten sam", correct: true}
  - {text: "Nowy blob, bo zmieniła się nazwa pliku", correct: false, why: "Blob nie zawiera nazwy, więc jego hash się nie zmienia."}
  - {text: "Specjalny obiekt „rename”, który pamięta starą nazwę", correct: false, why: "Git nie zapisuje zmian nazw. Wykrywa je później, porównując podobieństwo treści w dwóch migawkach."}
explanation: "Dlatego `git log --follow plik` zgaduje zmiany nazw na podstawie podobieństwa treści, a nie odczytuje ich z historii."
:::

:::quiz_single{id=detached-commity}
question: "Jesteś w stanie detached HEAD, robisz dwa commity i wpisujesz `git switch main`. Co się stało z tymi commitami?"
options:
  - {text: "Nadal są w bazie obiektów, ale nie wskazuje na nie żadna gałąź; da się je odzyskać po hashu lub z reflogu, dopóki Git ich nie posprząta", correct: true}
  - {text: "Zostały automatycznie dołączone do `main`", correct: false, why: "`switch` niczego nie scala; `main` wskazuje to samo co wcześniej."}
  - {text: "Zostały natychmiast i trwale usunięte", correct: false, why: "Obiekty nie znikają od razu. Git przy przełączaniu wypisuje nawet ich hashe i podpowiada, jak utworzyć gałąź."}
explanation: "Wystarczy `git branch ratunek <hash>`. Niedostępne obiekty usuwa dopiero `git gc`, i to po upływie okresu ochronnego."
:::

:::cloze{id=diff-staged}
text: "Zmiany, które są już w indexie i wejdą do następnego commita, pokazuje git diff z opcją {{c1::--staged}}."
accept:
  c1: ["--staged", "staged", "--cached", "cached"]
explanation: "Samo `git diff` porównuje working tree z indexem. `--staged` (synonim: `--cached`) porównuje index z ostatnim commitem."
:::

:::flashcard{id=fiszka-obiekty}
front: "Trzy główne typy obiektów Gita i co łączy je w historię?"
back: "Blob (treść pliku), tree (katalog: nazwy i hashe), commit (hash tree, rodzice, autor, wiadomość). Commit wskazuje rodzica, więc commity tworzą graf skierowany bez cykli (DAG). Gałęzie i HEAD to tylko wskaźniki na commity."
:::

:::flashcard{id=fiszka-niezmiennosc}
front: "Dlaczego nie da się „poprawić” starego commita?"
back: "Hash commita liczy się z jego treści, a treść zawiera hash rodzica. Każda zmiana daje nowy commit z nowym hashem i wymusza nowe hashe wszystkich potomków. `amend` i `rebase` tworzą nowe commity, a stare zostają osierocone."
:::
