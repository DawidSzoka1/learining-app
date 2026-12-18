---
id: c04-bash-narzedzia.l01
title: "Bash: potoki, cytowanie, kody wyjścia i bezpieczne skrypty"
estimated_minutes: 45
objectives:
  - "Łączę komendy potokami i przekierowuję stdout oraz stderr"
  - "Wiem, kiedy cudzysłowy są konieczne i co robią pojedyncze, a co podwójne"
  - "Używam kodów wyjścia w if, && i ||"
  - "Rozumiem, co dokładnie włącza set -euo pipefail i jakie ma wyjątki"
sources:
  - title: "GNU Bash Reference Manual"
    url: "https://www.gnu.org/software/bash/manual/bash.html"
    kind: docs
  - title: "Greg's Wiki: BashFAQ 105 (pułapki set -e)"
    url: "https://mywiki.wooledge.org/BashFAQ/105"
    kind: article
  - title: "The Linux Command Line (William Shotts)"
    url: "https://linuxcommand.org/tlcl.php"
    kind: book
---
## Trzy strumienie i przekierowania
Każdy proces startuje z trzema otwartymi strumieniami. Mają numery, czyli deskryptory plików:

| Numer | Nazwa | Domyślnie |
|---|---|---|
| 0 | stdin (wejście) | klawiatura |
| 1 | stdout (wyjście) | ekran |
| 2 | stderr (błędy) | ekran |

Shell pozwala je przepiąć, zanim uruchomi program:

| Zapis | Znaczenie |
|---|---|
| `cmd > plik` | stdout do pliku (plik jest **nadpisywany**) |
| `cmd >> plik` | stdout dopisywany na koniec pliku |
| `cmd 2> plik` | stderr do pliku |
| `cmd > plik 2>&1` | stdout i stderr do tego samego pliku |
| `cmd < plik` | stdin z pliku |
| `cmd 2>/dev/null` | wyrzuć komunikaty błędów |

`2>&1` znaczy: „skieruj deskryptor 2 tam, gdzie **w tej chwili** wskazuje deskryptor 1”. Przekierowania są
wykonywane od lewej do prawej, więc kolejność ma znaczenie:

- `cmd > plik 2>&1`: najpierw stdout idzie do pliku, potem stderr tam, gdzie stdout. Oba są w pliku.
- `cmd 2>&1 > plik`: najpierw stderr idzie tam, gdzie stdout wskazuje teraz (ekran), potem stdout do pliku. Błędy zostają na ekranie.

Po co są dwa strumienie wyjściowe: żeby wynik dało się przetwarzać dalej, a komunikaty o błędach nie mieszały się z danymi.

:::quiz_single{id=kolejnosc-przekierowan}
question: "Katalog `/nie-ma` nie istnieje. Gdzie trafi komunikat błędu?"
code: |
  ls /nie-ma 2>&1 > wynik.txt
language: bash
options:
  - {text: "Na ekran, a plik wynik.txt będzie pusty", correct: true}
  - {text: "Do pliku wynik.txt", correct: false, why: "Tak byłoby przy zapisie `> wynik.txt 2>&1`. Tutaj stderr został skierowany na ekran, zanim stdout przepięto do pliku."}
  - {text: "Nigdzie, błąd zostanie wyrzucony", correct: false, why: "Do wyrzucania służy `2>/dev/null`."}
explanation: "Przekierowania działają od lewej do prawej. `2>&1` kopiuje aktualny cel stdout (ekran), a dopiero potem stdout jest przepinany do pliku."
:::

## Potoki
**Potok (pipe)** `a | b` łączy stdout programu `a` ze stdin programu `b`. Oba programy działają **jednocześnie**
jako osobne procesy, a dane płyną między nimi przez bufor w jądrze.

```bash
ps aux | grep python | wc -l
```

Co warto wiedzieć:

- Potok przenosi tylko **stdout**. Błędy (stderr) lewego programu dalej lecą na ekran. Żeby też trafiły do potoku, napisz `a 2>&1 | b`.
- Każdy element potoku to osobny proces. Zmienna ustawiona w pętli `while` po prawej stronie potoku znika po jego zakończeniu, bo pętla działa w procesie potomnym (subshell).
- Kod wyjścia całego potoku to domyślnie kod **ostatniej** komendy. Błąd wcześniejszej komendy ginie. Wrócimy do tego przy `pipefail`.

Przydatne dodatki: `cmd | tee plik` pokazuje dane na ekranie i jednocześnie zapisuje do pliku. `$(cmd)` to
**podstawienie komendy**: wstawia jej stdout w miejsce zapisu, np. `dzis=$(date +%F)`.

:::quiz_single{id=potok-kod}
question: "Co wypisze ten kod w domyślnych ustawieniach basha?"
code: |
  false | true
  echo $?
language: bash
options:
  - {text: "0", correct: true}
  - {text: "1", correct: false, why: "Tak byłoby po `set -o pipefail`. Domyślnie liczy się tylko ostatnia komenda potoku, a `true` zwraca 0."}
  - {text: "Nic, bo `false` przerywa potok", correct: false, why: "Elementy potoku startują jednocześnie i niezależnie. Błąd pierwszego nie zatrzymuje drugiego."}
explanation: "Bez pipefail kod wyjścia potoku to kod ostatniej komendy. Dlatego `curl ... | sh` albo `pg_dump ... | gzip` mogą „udać się” mimo błędu po lewej stronie."
:::

## Zmienne i cytowanie
Zmienną ustawiasz **bez spacji** wokół znaku równości, a czytasz ze znakiem dolara:

```bash
plik="moj raport.txt"
echo "$plik"
```

Najważniejsza zasada basha: **zmienne bierz w podwójne cudzysłowy**. Bez nich shell po podstawieniu wartości
robi jeszcze dwie rzeczy: tnie ją na słowa po spacjach (word splitting) i rozwija znaki `*` oraz `?` w nazwy plików
(globbing). `rm $plik` z przykładu wyżej spróbuje usunąć dwa pliki: `moj` i `raport.txt`.

| Zapis | Co robi shell |
|---|---|
| `"$x"` | podstawia wartość, traktuje ją jako **jedno** słowo |
| `$x` | podstawia wartość, potem tnie na słowa i rozwija `*` |
| `'$x'` | nic nie podstawia: dosłowny tekst `$x` |

Zmienna jest widoczna tylko w bieżącym shellu. Żeby zobaczyły ją uruchamiane programy, trzeba ją
**wyeksportować** do środowiska: `export KLUCZ=wartosc`.

Przydatne zapisy:

- `${x:-domyslna}`: wartość `x`, a jeśli jest pusta lub nieustawiona, to `domyslna`.
- `$1`, `$2`: argumenty skryptu. `$#` to ich liczba, a `"$@"` to wszystkie argumenty, każdy jako osobne słowo.
- `$?`: kod wyjścia ostatniej komendy. `$$`: PID shella.
- `$((a + b))`: arytmetyka na liczbach całkowitych.

:::quiz_single{id=cytowanie-rm}
question: "W katalogu są pliki `moj`, `raport.txt` i `moj raport.txt`. Co usunie ten kod?"
code: |
  plik="moj raport.txt"
  rm $plik
language: bash
options:
  - {text: "Pliki `moj` i `raport.txt`, a `moj raport.txt` zostanie", correct: true}
  - {text: "Tylko plik `moj raport.txt`", correct: false, why: "Tak byłoby przy `rm \"$plik\"`. Bez cudzysłowów wartość jest cięta na dwa argumenty."}
  - {text: "Nic, bash zgłosi błąd składni", correct: false, why: "Składnia jest poprawna. Problem polega na cichym podziale wartości na słowa."}
explanation: "To jedna z najczęstszych przyczyn błędów w skryptach. ShellCheck zgłasza ją jako SC2086."
:::

:::match{id=cudzyslowy}
question: "Zmienna `x` ma wartość `a   b` (trzy spacje w środku). Dopasuj komendę do tego, co wypisze."
pairs:
  - {left: "echo \"$x\"", right: "a   b (trzy spacje zachowane)"}
  - {left: "echo $x", right: "a b (jedna spacja)"}
  - {left: "echo '$x'", right: "$x (dosłownie)"}
explanation: "Bez cudzysłowów echo dostaje dwa osobne argumenty i samo wstawia między nie jedną spację. Pojedyncze cudzysłowy wyłączają wszelkie podstawianie."
:::

## Kody wyjścia, if, && i ||
Każda komenda kończy się **kodem wyjścia** (exit code) od 0 do 255. **Zero znaczy sukces**, każda inna wartość
to błąd. Jest odwrotnie niż z prawdą i fałszem w Pythonie, bo sukces jest jeden, a rodzajów błędów wiele.

Kody, które warto rozpoznawać:

| Kod | Znaczenie |
|---|---|
| 0 | sukces |
| 1 | ogólny błąd (w `grep`: nic nie znaleziono) |
| 126 | plik znaleziony, ale nie da się go wykonać (np. brak prawa `x`) |
| 127 | nie znaleziono komendy |
| 128 + N | proces zabity sygnałem N, np. 137 to SIGKILL (128 + 9), a 143 to SIGTERM |

`if` w bashu nie sprawdza „wartości logicznej”, tylko **uruchamia komendę i patrzy na jej kod wyjścia**:

```bash
if grep -q "ERROR" app.log; then
  echo "są błędy"
fi
```

Nawias `[ ... ]` to też komenda (`test`), a `[[ ... ]]` to jej wygodniejsza wersja wbudowana w bash. Liczby
porównuje się przez `-eq`, `-ne`, `-lt`, `-gt`, napisy przez `==` i `!=`, a pliki przez `-f` (jest plikiem),
`-d` (jest katalogiem), `-e` (istnieje).

Skrócone formy:

- `a && b`: uruchom `b` tylko wtedy, gdy `a` się **udało**.
- `a || b`: uruchom `b` tylko wtedy, gdy `a` się **nie udało**.

Na przykład `mkdir -p out && cd out` albo `cd /srv/app || exit 1`.

:::quiz_single{id=kod-137}
question: "Kontener albo skrypt zakończył się kodem 137. Co to najpewniej znaczy?"
options:
  - {text: "Proces został zabity sygnałem SIGKILL (128 + 9), często przez OOM killer", correct: true}
  - {text: "Nie znaleziono komendy", correct: false, why: "Brak komendy to kod 127."}
  - {text: "Program sam zwrócił 137 błędów", correct: false, why: "Kody powyżej 128 shell zgłasza dla procesów zabitych sygnałem: 128 plus numer sygnału."}
explanation: "137 to klasyka z Dockera i Kubernetes: proces przekroczył limit pamięci albo dostał `kill -9`. 143 to z kolei SIGTERM (128 + 15)."
:::

:::quiz_single{id=and-or}
question: "Co wypisze ten kod?"
code: |
  false && echo A || echo B
  true && echo C || echo D
language: bash
options:
  - {text: "B, a potem C", correct: true}
  - {text: "A, a potem C", correct: false, why: "`false` zwraca kod 1, więc część po && jest pomijana."}
  - {text: "B, a potem D", correct: false, why: "`true && echo C` się udaje, więc część po || nie jest uruchamiana."}
explanation: "&& wykonuje prawą stronę po sukcesie, || po porażce. Uwaga: `a && b || c` to nie jest pełny if-else, bo `c` wykona się także wtedy, gdy `a` się udało, a `b` zawiodło."
:::

## Pętle i funkcje
Pętla `for` chodzi po liście słów. Najbezpieczniej podać jej wzorzec plików (glob), a nie wynik `ls`:

```bash
for f in *.log; do
  echo "Przetwarzam: $f"
  gzip "$f"
done
```

Wzorzec `*.log` shell sam zamienia na listę nazw i każda nazwa jest jednym słowem, także ta ze spacją.
Zapis `for f in $(ls)` tnie nazwy po spacjach, więc plik `moj raport.log` stałby się dwoma słowami.

Pętla `while` z `read` czyta plik linia po linii:

```bash
while read -r linia; do
  echo "Linia: $linia"
done < plik.txt
```

`-r` wyłącza specjalne traktowanie ukośnika wstecznego. Plik jest podany przez `<` po `done`, a nie przez
`cat plik.txt | while ...`, dzięki czemu pętla działa w bieżącym shellu i zmienne ustawione w środku przetrwają.

Funkcja dostaje argumenty tak jak skrypt (`$1`, `$2`) i zwraca **kod wyjścia** przez `return`, a dane wypisuje na stdout:

```bash
loguj() {
  echo "[$(date +%T)] $1" >&2
}
loguj "start"
```

`>&2` wysyła komunikat na stderr, więc nie zmiesza się z danymi skryptu.

:::quiz_single{id=while-subshell}
question: "Co wypisze ten skrypt?"
code: |
  n=0
  printf 'a\nb\n' | while read -r l; do
    n=$((n + 1))
  done
  echo "$n"
language: bash
options:
  - {text: "0", correct: true}
  - {text: "2", correct: false, why: "Pętla rzeczywiście liczy do 2, ale w procesie potomnym. Zmienna `n` w głównym shellu się nie zmienia."}
  - {text: "Błąd: n nie jest ustawiona", correct: false, why: "n jest ustawiona na 0 w pierwszej linii i tak zostaje."}
explanation: "Każdy element potoku działa w subshellu. Rozwiązanie: podać dane przez przekierowanie, np. `done < plik` albo `done < <(komenda)`."
:::

## set -euo pipefail
Domyślnie bash po błędzie komendy **idzie dalej**. W skrypcie wdrożeniowym to groźne: `cd` się nie udało,
a `rm -rf *` w następnej linii wykonuje się w złym katalogu. Dlatego skrypty zaczyna się tak:

```bash
#!/usr/bin/env bash
set -euo pipefail
```

| Opcja | Co zmienia |
|---|---|
| `-e` | skrypt kończy się, gdy komenda zwróci niezerowy kod |
| `-u` | użycie nieustawionej zmiennej jest błędem (zamiast pustego napisu) |
| `-o pipefail` | potok zwraca błąd, jeśli **którakolwiek** jego komenda zawiodła, nie tylko ostatnia |

`-u` chroni przed literówkami: bez tej opcji `rm -rf "$KATLOG/"` przy literówce w nazwie zmiennej zamienia
się w `rm -rf /`.

`-e` ma **wyjątki**, o które pytają na rozmowach. Skrypt **nie** kończy się, gdy komenda zawiedzie:

- w warunku `if`, `while` lub `until`,
- po lewej stronie `&&` lub `||`,
- gdy jej wynik jest odwrócony przez `!`,
- w środku potoku (liczy się tylko wynik całego potoku, stąd `pipefail`).

To celowe: `if grep -q wzorzec plik` ma prawo „zawieść”. Jeśli chcesz świadomie zignorować błąd jednej
komendy, napisz `komenda || true`.

Pierwsza linia `#!/usr/bin/env bash` (shebang) mówi jądru, jakim programem uruchomić plik. Żeby wywołać skrypt
przez `./skrypt.sh`, potrzebuje on prawa wykonywania: `chmod +x skrypt.sh`.

:::quiz_multi{id=set-e-wyjatki}
question: "Skrypt zaczyna się od `set -e`. W których przypadkach skrypt NIE zakończy się, mimo że `grep` nic nie znalazł (kod 1)?"
options:
  - {text: "`if grep -q x plik; then echo jest; fi`", correct: true}
  - {text: "`grep -q x plik || echo brak`", correct: true}
  - {text: "`grep -q x plik` w osobnej linii", correct: false, why: "Zwykła komenda z niezerowym kodem to dokładnie przypadek, w którym `set -e` kończy skrypt."}
  - {text: "`wynik=$(grep x plik)` w osobnej linii", correct: false, why: "Kod wyjścia przypisania z podstawieniem komendy to kod tej komendy, więc skrypt się zakończy."}
explanation: "Komenda sprawdzana w warunku if albo stojąca przed || jest „obsłużona”, więc set -e jej nie liczy."
:::

:::quiz_single{id=pipefail}
question: "Skrypt ma `set -e`, ale bez `pipefail`. Plik `/nie/ma` nie istnieje. Co się stanie?"
code: |
  set -e
  cat /nie/ma | wc -l
  echo "dalej"
language: bash
options:
  - {text: "`wc` wypisze 0, a skrypt pójdzie dalej i wypisze „dalej”", correct: true}
  - {text: "Skrypt zakończy się na linii z `cat`", correct: false, why: "Bez pipefail kod potoku to kod `wc -l`, czyli 0. Błąd `cat` jest niewidoczny dla set -e."}
  - {text: "Skrypt zakończy się, bo `wc` dostał puste wejście", correct: false, why: "Puste wejście nie jest błędem. `wc -l` wypisuje 0 i zwraca kod 0."}
explanation: "Z `set -o pipefail` potok zwróciłby kod 1 (od cat) i skrypt zakończyłby się przed „dalej”."
:::

## Ćwiczenia w terminalu (na komputerze)
Pracuj w pustym katalogu: `mkdir -p ~/cw-bash && cd ~/cw-bash`.

**a) Rozdzielanie stdout i stderr:**
```bash
ls /etc/hostname /nie-ma > out.txt 2> err.txt
```
```bash
cat out.txt; echo "---"; cat err.txt
```
W `out.txt` jest `/etc/hostname`, a w `err.txt` komunikat `No such file or directory`.

**b) Kolejność przekierowań:**
```bash
ls /nie-ma 2>&1 > /dev/null | wc -l
```
Wynik `1`: komunikat błędu poszedł do potoku, bo `2>&1` skopiowało cel stdout, zanim stdout trafił do `/dev/null`.

**c) Kody wyjścia:**
```bash
grep -q root /etc/passwd; echo $?
```
```bash
grep -q nie-ma-takiego /etc/passwd; echo $?
```
```bash
nie-ma-komendy; echo $?
```
Kolejno `0`, `1` i `127` (z komunikatem `command not found`).

**d) Cytowanie:**
```bash
touch "moj raport.txt"
```
```bash
f="moj raport.txt"; ls $f
```
```bash
ls "$f"
```
Bez cudzysłowów `ls` zgłosi dwa błędy (dla `moj` i `raport.txt`), z cudzysłowami pokaże plik.

**e) pipefail:**
```bash
false | true; echo $?
```
```bash
bash -c 'set -o pipefail; false | true; echo $?'
```
Najpierw `0`, potem `1`.

**f) Pierwszy bezpieczny skrypt.** Zapisz jako `licz.sh`:
```bash
cat > licz.sh <<'EOF'
#!/usr/bin/env bash
set -euo pipefail

katalog="${1:-.}"

if [[ ! -d "$katalog" ]]; then
  echo "Brak katalogu: $katalog" >&2
  exit 1
fi

for f in "$katalog"/*; do
  if [[ -f "$f" ]]; then
    linie=$(wc -l < "$f")
    echo "$f: $linie"
  fi
done
EOF
```
```bash
chmod +x licz.sh
```
```bash
./licz.sh
```
```bash
./licz.sh /nie-ma; echo "kod: $?"
```
Pierwsze wywołanie (bez argumentu, więc dla bieżącego katalogu) wypisze pliki z liczbą linii, np. `./out.txt: 1`.
Drugie wypisze komunikat o braku katalogu i `kod: 1`.

**g) set -u w praktyce:**
```bash
bash -c 'set -u; echo "x=$nieustawiona"; echo dalej'; echo "kod: $?"
```
Zobaczysz błąd `unbound variable`, a słowo `dalej` się nie wypisze.

## Sprawdź się

:::cloze{id=bezpieczny-naglowek}
text: "Bezpieczny początek skryptu to: set {{c1::-euo}} {{c2::pipefail}}"
accept:
  c1: ["-eu -o", "-ue -o", "-ueo"]
explanation: "-e kończy skrypt po błędzie, -u zgłasza nieustawione zmienne, a -o pipefail sprawia, że błąd w środku potoku nie ginie."
:::

:::quiz_single{id=export}
question: "W terminalu wpisujesz `KLUCZ=abc`, a potem uruchamiasz `python3 app.py`. Program nie widzi zmiennej KLUCZ w `os.environ`. Dlaczego?"
options:
  - {text: "Zmienna nie została wyeksportowana, więc istnieje tylko w shellu i nie trafia do procesów potomnych", correct: true}
  - {text: "Python nie ma dostępu do zmiennych środowiskowych", correct: false, why: "Ma, przez `os.environ`. Zmienna po prostu nie jest częścią środowiska."}
  - {text: "Nazwy zmiennych środowiskowych muszą zaczynać się od znaku dolara", correct: false, why: "Dolar służy do odczytu wartości w shellu, nie jest częścią nazwy."}
explanation: "Pomaga `export KLUCZ=abc` albo zapis w jednej linii: `KLUCZ=abc python3 app.py`, który ustawia zmienną tylko dla tej jednej komendy."
:::

:::quiz_single{id=for-ls}
question: "Dlaczego `for f in $(ls *.log)` jest gorsze niż `for f in *.log`?"
options:
  - {text: "Wynik `$(ls)` jest cięty na słowa po spacjach, więc nazwa pliku ze spacją rozpada się na dwa elementy", correct: true}
  - {text: "`ls` nie potrafi wypisać plików .log", correct: false, why: "Potrafi. Problem pojawia się dopiero przy podziale wyniku na słowa."}
  - {text: "Glob `*.log` działa tylko wewnątrz `$(...)`", correct: false, why: "Odwrotnie: glob działa bezpośrednio w liście pętli i jest tam najbezpieczniejszy."}
explanation: "Wzorzec rozwinięty przez shell daje każdą nazwę jako jedno słowo. To ta sama zasada co przy cudzysłowach wokół zmiennych."
:::

:::flashcard{id=kody-wyjscia}
front: "Co znaczą kody wyjścia 0, 1, 126, 127 i 137?"
back: "0: sukces. 1: ogólny błąd. 126: pliku nie da się wykonać (np. brak prawa x). 127: nie znaleziono komendy. 137: zabity przez SIGKILL (128 + 9), często OOM."
:::

:::flashcard{id=set-e-kiedy-nie}
front: "Kiedy `set -e` NIE kończy skryptu mimo błędu komendy?"
back: "Gdy komenda jest warunkiem if, while lub until, stoi przed && lub ||, jest zanegowana przez ! albo jest w środku potoku (bez pipefail liczy się tylko ostatnia komenda potoku)."
:::
