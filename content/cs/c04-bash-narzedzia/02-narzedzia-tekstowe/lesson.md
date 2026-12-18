---
id: c04-bash-narzedzia.l02
title: "Narzędzia tekstowe: grep, sed, awk, sort, uniq, find i xargs"
estimated_minutes: 45
objectives:
  - "Filtruję linie przez grep i wiem, co robią -i, -v, -c, -r, -E i -o"
  - "Wyciągam kolumny i liczę sumy w awk oraz podmieniam tekst w sed"
  - "Buduję potok „top N” z sort, uniq -c i head"
  - "Szukam plików przez find i bezpiecznie przekazuję je do xargs"
sources:
  - title: "GNU Grep Manual"
    url: "https://www.gnu.org/software/grep/manual/grep.html"
    kind: docs
  - title: "GNU sed Manual"
    url: "https://www.gnu.org/software/sed/manual/sed.html"
    kind: docs
  - title: "The GNU Awk User's Guide"
    url: "https://www.gnu.org/software/gawk/manual/gawk.html"
    kind: docs
  - title: "GNU Findutils Manual (find, xargs)"
    url: "https://www.gnu.org/software/findutils/manual/html_mono/find.html"
    kind: docs
---
## Filozofia: małe narzędzia połączone potokiem
Narzędzia z tej lekcji robią każde jedną rzecz i czytają tekst **linia po linii**. Siła bierze się z łączenia
ich potokami. Typowe zadanie z rozmowy SRE: „masz log serwera WWW, podaj 3 adresy IP z największą liczbą żądań”.
Odpowiedź to jedna linia i po tej lekcji napiszesz ją z pamięci.

Wszystkie przykłady działają na małym pliku `access.log`. Każda linia to: adres IP, metoda, ścieżka, kod
odpowiedzi HTTP, rozmiar odpowiedzi w bajtach.

```text
10.0.0.1 GET /index.html 200 512
10.0.0.2 GET /api/users 200 1024
10.0.0.1 POST /api/login 401 128
10.0.0.3 GET /index.html 200 512
10.0.0.2 GET /api/orders 500 64
10.0.0.1 GET /api/users 200 2048
10.0.0.4 GET /favicon.ico 404 0
10.0.0.2 GET /api/orders 500 64
```

Plik utworzysz w ćwiczeniach na końcu. Do podglądu służą: `head -n 3 plik` (pierwsze 3 linie), `tail -n 3 plik`
(ostatnie 3), `tail -f plik` (śledzenie na żywo) i `wc -l plik` (liczba linii).

## grep: które linie pasują
`grep WZORZEC plik` wypisuje linie zawierające wzorzec. Wzorzec to **wyrażenie regularne**, nie zwykły tekst.

| Opcja | Działanie |
|---|---|
| `-i` | ignoruj wielkość liter |
| `-v` | odwróć: linie, które **nie** pasują |
| `-c` | wypisz tylko liczbę pasujących linii |
| `-n` | dodaj numery linii |
| `-r` | szukaj we wszystkich plikach w katalogu i podkatalogach |
| `-l` | wypisz tylko nazwy plików z dopasowaniem |
| `-o` | wypisz tylko pasujący fragment, nie całą linię |
| `-E` | rozszerzone wyrażenia regularne: `+`, `?`, `|`, `( )`, `{n}` bez ukośników |
| `-A 2`, `-B 2` | pokaż też 2 linie po dopasowaniu lub przed nim |
| `-q` | nic nie wypisuj, tylko ustaw kod wyjścia (do `if`) |

Przykłady na naszym pliku:

```bash
grep -c ' 500 ' access.log            # 2
grep -v ' 200 ' access.log | wc -l    # 4 linie z kodem innym niż 200
grep -E ' (4|5)[0-9]{2} ' access.log  # wszystkie błędy 4xx i 5xx
```

Dwie pułapki:

- Kropka w wyrażeniu regularnym znaczy **dowolny znak**. Wzorzec `10.0.0.1` pasuje też do `10x0y0z1`. Dosłowną kropkę zapisuje się jako `\.`, a cały wzorzec można potraktować dosłownie opcją `-F`.
- Wzorzec bierz w **pojedyncze cudzysłowy**, żeby shell nie rozwinął gwiazdki ani dolara, zanim grep je zobaczy.

Kod wyjścia grepa: 0, gdy coś znalazł, 1, gdy nic, 2 przy błędzie (np. brak pliku).

:::quiz_single{id=grep-v-c}
question: "Co policzy `grep -vc ' 200 ' access.log` na pliku z lekcji?"
options:
  - {text: "Liczbę linii, które nie zawierają ` 200 `, czyli 4", correct: true}
  - {text: "Liczbę linii z kodem 200, czyli 4", correct: false, why: "Liczba się zgadza przypadkiem (plik ma 8 linii, po połowie), ale -v odwraca dopasowanie: liczone są linie bez ` 200 `."}
  - {text: "Liczbę wystąpień słowa 200 w całym pliku", correct: false, why: "-c liczy linie, a nie wystąpienia. Jedna linia z dwoma dopasowaniami liczy się raz."}
explanation: "-v wybiera linie niepasujące, -c zamienia wynik na liczbę linii. Opcje jednoliterowe można sklejać."
:::

:::quiz_single{id=grep-kropka}
question: "W logu jest tylko linia `GET /v1x2/status`. Czy `grep 'v1.2' plik` ją znajdzie?"
options:
  - {text: "Tak, bo kropka w wyrażeniu regularnym pasuje do dowolnego znaku", correct: true}
  - {text: "Nie, bo w linii nie ma kropki", correct: false, why: "Tak byłoby z `grep -F 'v1.2'` albo ze wzorcem `v1\\.2`. Bez tego kropka jest znakiem specjalnym."}
  - {text: "Nie, bo grep szuka tylko całych słów", correct: false, why: "Dopasowanie całych słów włącza dopiero opcja -w."}
explanation: "To częste źródło fałszywych trafień przy adresach IP i numerach wersji. Dosłowne szukanie: `grep -F`."
:::

## sort, uniq, cut i wc: liczenie i ranking
- `sort` sortuje linie. Domyślnie **alfabetycznie**, więc `10` jest przed `9`. Liczbowo: `sort -n`. Malejąco: `-r`. Według kolumny: `-k 5,5n` (piąta kolumna, liczbowo). Separator kolumn: `-t`.
- `uniq` usuwa **sąsiadujące** powtórzenia. Dlatego prawie zawsze poprzedza go `sort`. `uniq -c` dopisuje liczbę powtórzeń, a `uniq -d` pokazuje tylko linie zduplikowane.
- `cut -d' ' -f3` wycina trzecie pole, gdy pola dzieli dokładnie jeden znak separatora.
- `sort -u` to skrót dla `sort | uniq`.

Z tych klocków powstaje najważniejszy potok tej lekcji, czyli **ranking „top N”**:

```bash
awk '{print $1}' access.log | sort | uniq -c | sort -rn | head -3
```

Krok po kroku: wytnij pierwszą kolumnę (IP), posortuj, żeby takie same adresy stały obok siebie, policz
powtórzenia, posortuj liczbowo malejąco po liczniku, weź trzy pierwsze linie. Wynik dla naszego pliku:

```text
      3 10.0.0.2
      3 10.0.0.1
      1 10.0.0.4
```

:::order{id=top-n}
question: "Ułóż etapy potoku, który wypisze 3 adresy IP z największą liczbą żądań."
steps:
  - "awk '{print $1}' access.log (wytnij kolumnę z adresem IP)"
  - "sort (ustaw takie same adresy obok siebie)"
  - "uniq -c (policz powtórzenia)"
  - "sort -rn (posortuj liczbowo malejąco po liczniku)"
  - "head -3 (zostaw trzy pierwsze linie)"
explanation: "Pierwszy sort jest potrzebny, bo uniq łączy tylko sąsiadujące linie. Drugi sort układa już policzone grupy."
:::

:::quiz_single{id=uniq-bez-sort}
question: "Co się stanie, gdy w potoku rankingowym pominiesz pierwszy `sort` i od razu dasz `uniq -c`?"
options:
  - {text: "Ten sam adres policzy się kilka razy osobno, bo uniq łączy tylko sąsiadujące identyczne linie", correct: true}
  - {text: "Wynik będzie taki sam, tylko w innej kolejności", correct: false, why: "W naszym pliku adresy się przeplatają, więc każda linia dostałaby licznik 1."}
  - {text: "uniq zgłosi błąd, że wejście nie jest posortowane", correct: false, why: "uniq nie sprawdza posortowania. Po cichu daje zły wynik, co jest gorsze niż błąd."}
explanation: "uniq porównuje linię tylko z poprzednią. Stąd idiom `sort | uniq -c`."
:::

:::quiz_single{id=sort-n}
question: "Plik zawiera trzy linie: 10, 9, 100. W jakiej kolejności wypisze je `sort` bez opcji?"
options:
  - {text: "10, 100, 9", correct: true}
  - {text: "9, 10, 100", correct: false, why: "To wynik `sort -n`. Bez -n porównywane są znaki, a „1” jest przed „9”."}
  - {text: "100, 10, 9", correct: false, why: "To porządek malejący liczbowo, czyli `sort -rn`."}
explanation: "Domyślne sortowanie jest tekstowe. Przy licznikach i rozmiarach zawsze dodawaj -n (albo -h dla wartości typu 2K, 1G)."
:::

## awk: kolumny, warunki i sumy
`awk` dzieli każdą linię na pola. Domyślnym separatorem jest **dowolna liczba spacji i tabulatorów**, dlatego awk
radzi sobie tam, gdzie `cut` się gubi. Pola to `$1`, `$2` i tak dalej, `$0` to cała linia, `NF` to liczba pól
(więc `$NF` to ostatnie pole), a `NR` to numer bieżącej linii.

Program awk ma postać `warunek { akcja }`. Akcja wykonuje się dla linii, które spełniają warunek. Gdy nie ma
warunku, akcja wykonuje się dla każdej linii. Gdy nie ma akcji, linia jest po prostu wypisywana.

```bash
awk '{print $1, $4}' access.log              # IP i kod odpowiedzi
awk '$4 >= 500 {print $1, $3}' access.log    # kto i gdzie dostał 5xx
awk '{s += $5} END {print s}' access.log     # suma bajtów: 4352
awk -F: '{print $1}' /etc/passwd             # inny separator: dwukropek
```

Blok `END { ... }` wykonuje się raz, po przeczytaniu całego wejścia. Zmiennych nie trzeba deklarować: zaczynają
od zera lub pustego napisu.

awk ma też tablice asocjacyjne (słowniki), więc potrafi sam grupować i liczyć:

```bash
awk '{c[$4]++} END {for (k in c) print k, c[k]}' access.log
```

Wypisze liczbę żądań dla każdego kodu odpowiedzi (200: 4, 401: 1, 404: 1, 500: 2). Kolejność kluczy w `for (k in c)`
nie jest określona, więc wynik zwykle przepuszcza się jeszcze przez `sort`.

Program awk też bierz w pojedyncze cudzysłowy. W podwójnych shell podmieniłby `$1` na własny argument, zanim awk go zobaczy.

:::quiz_single{id=awk-suma}
question: "Co wypisze `awk '$4 == 500 {s += $5} END {print s}' access.log` na pliku z lekcji?"
options:
  - {text: "128, czyli sumę rozmiarów odpowiedzi z kodem 500", correct: true}
  - {text: "2, czyli liczbę linii z kodem 500", correct: false, why: "Liczbę linii dałoby `n++` zamiast `s += $5`. Tutaj dodawana jest wartość piątego pola: 64 + 64."}
  - {text: "4352, czyli sumę rozmiarów wszystkich odpowiedzi", correct: false, why: "Warunek `$4 == 500` ogranicza akcję do dwóch linii."}
explanation: "Wzór „warunek, akcja, END” wystarcza do większości szybkich statystyk z logów."
:::

## sed: podmiana tekstu w strumieniu
`sed` czyta linie, stosuje do nich polecenia i wypisuje wynik. Najczęściej używane polecenie to podmiana:

```bash
sed 's/stare/nowe/' plik      # pierwsze wystąpienie w każdej linii
sed 's/stare/nowe/g' plik     # wszystkie wystąpienia (g jak global)
```

Inne przydatne formy:

```bash
sed -n '2,3p' access.log      # wypisz tylko linie 2 i 3
sed '/favicon/d' access.log   # usuń linie pasujące do wzorca
sed -E 's/([0-9]+)-([0-9]+)/\2-\1/' plik   # grupy i odwołania \1, \2
```

Co trzeba pamiętać:

- sed domyślnie **nie zmienia pliku**, tylko wypisuje wynik na stdout. Zmianę w miejscu robi `sed -i`. Bezpieczniej z kopią: `sed -i.bak 's/a/b/' plik` zostawia oryginał jako `plik.bak`.
- Lewa strona `s/.../.../` to wyrażenie regularne, więc kropka znów znaczy dowolny znak.
- Separatorem nie musi być ukośnik. Przy ścieżkach wygodniej pisać `s|/stara/sciezka|/nowa|`.

Kiedy co: **grep** wybiera linie, **sed** je przerabia, **awk** liczy i pracuje na kolumnach.

:::quiz_single{id=sed-g}
question: "Co wypisze `echo \"a.b.c\" | sed 's/\\./-/'`?"
options:
  - {text: "a-b.c", correct: true}
  - {text: "a-b-c", correct: false, why: "Bez flagi g sed podmienia tylko pierwsze dopasowanie w linii."}
  - {text: "-.b.c", correct: false, why: "Kropka jest poprzedzona ukośnikiem wstecznym, więc oznacza dosłowną kropkę, a nie dowolny znak."}
explanation: "Wszystkie wystąpienia podmienia `s/\\./-/g`. Gdyby kropka nie była poprzedzona ukośnikiem, z flagą g każdy znak zamieniłby się na myślnik."
:::

:::true_false{id=sed-i}
statement: "`sed 's/GET/get/' access.log` zmienia zawartość pliku access.log na dysku."
answer: false
why: "Bez opcji -i sed tylko wypisuje zmieniony tekst na stdout. Plik zostaje nietknięty."
:::

## find i xargs: znajdź pliki i coś z nimi zrób
`find KATALOG warunki akcja` przechodzi przez drzewo katalogów i sprawdza każdy plik.

```bash
find /var/log -name '*.log'            # po nazwie (wzorzec w cudzysłowach!)
find . -type f -size +100M             # zwykłe pliki większe niż 100 MiB
find . -type f -mtime +7               # modyfikowane dawniej niż 7 dni temu
find . -maxdepth 1 -type d             # tylko katalogi na pierwszym poziomie
find . -name '*.tmp' -delete           # usuń znalezione
find . -name '*.py' -exec wc -l {} +   # uruchom komendę na znalezionych
```

Wzorzec dla `-name` musi być w cudzysłowach. Inaczej shell sam rozwinie `*.log` na pliki z bieżącego katalogu,
zanim `find` wystartuje.

`xargs` czyta listę ze stdin i **zamienia ją na argumenty** innej komendy. Jest potrzebny, bo wiele programów
(`rm`, `ls`, `gzip`) przyjmuje pliki jako argumenty, a nie na wejściu:

```bash
find . -name '*.log' | xargs gzip
```

Pułapka: `xargs` domyślnie dzieli wejście po spacjach i znakach nowej linii, więc plik `moj raport.log` stanie
się dwoma argumentami. Bezpieczna para to **`find -print0` i `xargs -0`**. Nazwy są wtedy oddzielone bajtem
zerowym, który nie może wystąpić w nazwie pliku:

```bash
find . -name '*.log' -print0 | xargs -0 gzip
```

Przydatne opcje xargs: `-n 1` (jedno wywołanie komendy na jeden argument), `-I{}` (wstaw argument w miejsce `{}`),
`-P 4` (do 4 wywołań równolegle).

:::quiz_single{id=find-print0}
question: "Po co w `find . -name '*.log' -print0 | xargs -0 rm` są opcje `-print0` i `-0`?"
options:
  - {text: "Żeby nazwy plików ze spacjami lub znakami nowej linii nie zostały pocięte na kilka argumentów", correct: true}
  - {text: "Żeby usuwanie działało szybciej", correct: false, why: "Wydajność jest ta sama. Chodzi o poprawność przy nietypowych nazwach."}
  - {text: "Żeby find nie wchodził do podkatalogów", correct: false, why: "Głębokość ogranicza `-maxdepth`."}
explanation: "Bajt zerowy to jedyny znak, którego nie może być w nazwie pliku w Linuksie, więc jest bezpiecznym separatorem."
:::

:::quiz_single{id=find-cudzyslow}
question: "W bieżącym katalogu jest plik `a.log`, a w podkatalogu `sub` plik `b.log`. Co znajdzie `find . -name *.log` (bez cudzysłowów)?"
options:
  - {text: "Tylko pliki o nazwie a.log, bo shell zamienił wzorzec na `a.log`, zanim uruchomił find", correct: true}
  - {text: "Oba pliki, cudzysłowy niczego tu nie zmieniają", correct: false, why: "Zmieniają: bez nich wzorzec rozwija shell, a nie find. find dostaje już gotową nazwę a.log."}
  - {text: "Nic, bo find wymaga podania -type", correct: false, why: "-type jest opcjonalne."}
explanation: "Gdyby w bieżącym katalogu były dwa pliki .log, find dostałby dwa argumenty po -name i zgłosiłby błąd. Zawsze pisz `-name '*.log'`."
:::

## Ćwiczenia w terminalu (na komputerze)
Pracuj w pustym katalogu: `mkdir -p ~/cw-tekst && cd ~/cw-tekst`. Najpierw utwórz plik z lekcji:
```bash
cat > access.log <<'EOF'
10.0.0.1 GET /index.html 200 512
10.0.0.2 GET /api/users 200 1024
10.0.0.1 POST /api/login 401 128
10.0.0.3 GET /index.html 200 512
10.0.0.2 GET /api/orders 500 64
10.0.0.1 GET /api/users 200 2048
10.0.0.4 GET /favicon.ico 404 0
10.0.0.2 GET /api/orders 500 64
EOF
```

**a) grep:**
```bash
grep -c ' 500 ' access.log
```
```bash
grep -n POST access.log
```
```bash
grep -E ' (4|5)[0-9]{2} ' access.log | wc -l
```
Kolejno: `2`, potem linia numer 3 z żądaniem POST, potem `4` (cztery odpowiedzi z błędem).

**b) Ranking adresów IP:**
```bash
awk '{print $1}' access.log | sort | uniq -c | sort -rn | head -3
```
Na górze są `10.0.0.2` i `10.0.0.1` z licznikiem 3. Usuń pierwszy `sort` i zobacz, że każdy licznik spada do 1.

**c) awk:**
```bash
awk '$4 >= 500 {print $1, $3}' access.log
```
```bash
awk '{s += $5} END {print s}' access.log
```
```bash
awk '{c[$4]++} END {for (k in c) print k, c[k]}' access.log | sort
```
Dwie linie `10.0.0.2 /api/orders`, potem `4352`, potem liczniki: `200 4`, `401 1`, `404 1`, `500 2`.

**d) sed:**
```bash
sed 's/10\.0\.0\./192.168.1./' access.log | head -2
```
```bash
sed -n '2,3p' access.log
```
```bash
sed -i.bak 's/GET/get/' access.log; ls; head -1 access.log
```
Trzecia komenda zmienia plik w miejscu i zostawia kopię `access.log.bak`. Przywróć oryginał:
```bash
mv access.log.bak access.log
```

**e) sort po kolumnie:**
```bash
sort -k5,5n access.log | tail -2
```
Dwie największe odpowiedzi: 1024 i 2048 bajtów.

**f) find i xargs z nazwą ze spacją:**
```bash
mkdir -p d/sub; touch d/a.log d/b.txt "d/sub/c d.log"
```
```bash
find d -type f -name '*.log' | xargs ls
```
```bash
find d -type f -name '*.log' -print0 | xargs -0 ls
```
Pierwsza wersja zgłosi błędy dla `d/sub/c` i `d.log`. Druga wypisze oba pliki poprawnie.

**g) xargs -n i -I:**
```bash
echo "a b c" | xargs -n 1 echo
```
```bash
printf 'x\ny\n' | xargs -I{} echo "plik-{}"
```
Najpierw trzy linie (a, b, c), potem `plik-x` i `plik-y`.

**h) Na prawdziwych danych (jeśli masz systemd):**
```bash
journalctl -b --no-pager | awk '{print $5}' | sort | uniq -c | sort -rn | head -5
```
Piąte pole linii dziennika to nazwa programu z numerem PID, więc zobaczysz pięć procesów, które zapisały najwięcej linii od startu systemu.

## Sprawdź się

:::match{id=ktore-narzedzie}
question: "Dopasuj zadanie do narzędzia, które pasuje najlepiej"
pairs:
  - {left: "Wypisz linie zawierające słowo ERROR", right: "grep"}
  - {left: "Zamień w każdej linii http na https", right: "sed"}
  - {left: "Zsumuj wartości z piątej kolumny", right: "awk"}
  - {left: "Znajdź pliki większe niż 100 MiB", right: "find"}
  - {left: "Przekaż listę ze stdin jako argumenty do rm", right: "xargs"}
explanation: "grep wybiera linie, sed je przerabia, awk liczy na kolumnach, find szuka plików, a xargs zamienia wejście na argumenty."
:::

:::quiz_single{id=cut-awk}
question: "Wynik `ps aux` ma kolumny wyrównane zmienną liczbą spacji. Czym najprościej wyciągnąć drugą kolumnę (PID)?"
options:
  - {text: "`awk '{print $2}'`", correct: true}
  - {text: "`cut -d' ' -f2`", correct: false, why: "cut liczy każdą pojedynczą spację jako separator, więc przy kilku spacjach z rzędu zwróci puste pola."}
  - {text: "`grep -o PID`", correct: false, why: "To znalazłoby tylko napis PID w nagłówku."}
explanation: "awk traktuje dowolny ciąg spacji i tabulatorów jako jeden separator. cut sprawdza się przy plikach z jednym znakiem separatora, np. CSV lub /etc/passwd."
:::

:::flashcard{id=top-ip}
front: "Jedna linia: 5 adresów IP z największą liczbą żądań w access.log (IP w pierwszej kolumnie)."
back: "`awk '{print $1}' access.log | sort | uniq -c | sort -rn | head -5`. Wytnij kolumnę, posortuj, policz powtórzenia, posortuj liczbowo malejąco, weź pierwsze 5."
:::

:::flashcard{id=find-stare}
front: "Jak bezpiecznie skompresować pliki .log starsze niż 7 dni w /var/log/app?"
back: "`find /var/log/app -type f -name '*.log' -mtime +7 -print0 | xargs -0 gzip`. Wzorzec w cudzysłowach, a -print0 z -0 chronią przed spacjami w nazwach."
:::
