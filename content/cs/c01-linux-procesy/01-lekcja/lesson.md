---
id: c01-linux-procesy.l01
title: "Linux: jądro, procesy i sygnały"
estimated_minutes: 90
objectives:
  - "Rozumiem różnicę między jądrem a user space i czym jest syscall"
  - "Odróżniam program, proces i wątek; wiem, co to PID, PPID i PID 1"
  - "Wiem, jak powstaje proces (fork + exec) i jak go zatrzymać sygnałami"
  - "Czytam stany procesów, load average i sprawdzam, kto zajmuje port"
sources:
  - title: "roadmap.sh: Linux (Process Management)"
    url: "https://roadmap.sh/linux"
    kind: docs
  - title: "The Linux Command Line, rozdz. 10 „Processes” (darmowy PDF)"
    url: "https://linuxcommand.org/tlcl.php"
    kind: book
---
## Kernel (jądro) a user space
**Jądro** to centralna część systemu. Tylko ono ma bezpośredni dostęp do sprzętu: procesora, pamięci RAM, dysku
i karty sieciowej. Decyduje, który program dostaje procesor, ile pamięci i do jakich plików ma dostęp.

**User space** (przestrzeń użytkownika) to miejsce, gdzie działają zwykłe programy: Twój Python, przeglądarka,
`bash`. Nie mogą same dotknąć sprzętu, więc **proszą jądro** przez **wywołania systemowe (syscalls)**, np.
`open` (otwórz plik), `read`, `write`, `fork`.

> Analogia: restauracja. Kuchnia to jądro, klienci to programy. Klient nie wchodzi do kuchni, tylko składa
> zamówienie u kelnera, czyli przez syscall.

Dlaczego to ważne w DevOps: **kontenery Dockera dzielą jedno jądro hosta.** Dlatego są lekkie i dlatego
kontener z Linuksem potrzebuje jądra Linuksa.

## Program a proces a wątek
- **Program** to plik na dysku, np. `/usr/bin/python3`. Sam nic nie robi.
- **Proces** to uruchomiony program: ma własną **pamięć**, własny numer **PID**, otwarte pliki i stan.
  Ten sam program możesz uruchomić 5 razy i dostaniesz 5 procesów.
- **Wątek (thread)** to „pracownik” wewnątrz procesu. Wątki jednego procesu **dzielą pamięć**, a procesy
  domyślnie mają osobne pamięci.

> Analogia: program to przepis w książce. Proces to gotowanie według przepisu w osobnej kuchni. Wątki to kilku
> kucharzy w **tej samej** kuchni: korzystają z tych samych garnków, więc mogą sobie przeszkadzać.

Związek z Pythonem: przez **GIL** wątki w CPythonie nie liczą równolegle na kilku rdzeniach, dlatego do obliczeń
używa się osobnych procesów (`multiprocessing`). Gunicorn i Celery też uruchamiają kilka procesów (workers).

## PID, rodzic i dziecko
- Każdy proces ma **PID** (numer) i **PPID** (numer rodzica, czyli procesu, który go uruchomił).
- Procesy tworzą **drzewo**. Gdy w terminalu wpiszesz `python app.py`, rodzicem jest Twój `bash`.
- **PID 1** to pierwszy proces po starcie systemu, dziś zwykle **systemd**. Jest przodkiem wszystkich procesów.
  (W kontenerze PID 1 to główny proces aplikacji, wrócimy do tego przy Dockerze.)

## Jak powstaje nowy proces: fork + exec
1. **`fork`:** proces robi kopię samego siebie. Powstaje dziecko z nowym PID.
2. **`exec`:** dziecko podmienia swój kod na inny program.

Tak `bash` uruchamia każdą komendę: najpierw robi kopię siebie (fork), potem ta kopia zamienia się np. w `ls` (exec).

## Sygnały
**Sygnał** to krótka wiadomość wysłana do procesu przez jądro albo innego użytkownika. Najważniejsze:

| Sygnał | Numer | Co znaczy | Czy proces może go obsłużyć |
|---|---|---|---|
| **SIGTERM** | 15 | „Zakończ się, proszę” (domyślny przy `kill`) | Tak: może posprzątać, zapisać dane i wyjść |
| **SIGKILL** | 9 | Natychmiastowe zabicie przez jądro | **Nie.** Nie da się go przechwycić ani zignorować |
| **SIGINT** | 2 | To, co wysyła **Ctrl+C** | Tak |
| **SIGHUP** | 1 | „Zamknięto terminal”, często też „przeładuj konfigurację” | Tak |

Dobra praktyka: najpierw SIGTERM, a SIGKILL dopiero wtedy, gdy proces nie reaguje. `docker stop` robi
dokładnie to: SIGTERM, czeka 10 sekund, potem SIGKILL.

## Zombie i sierota (orphan)
- **Zombie:** proces już się zakończył, ale rodzic jeszcze nie odebrał jego kodu wyjścia. Zostaje tylko wpis
  w tabeli procesów (stan `Z`). Nie zużywa CPU, ale bardzo dużo zombie oznacza błąd w rodzicu.
- **Sierota (orphan):** rodzic umarł, a dziecko nadal działa. Jądro „adoptuje” je i nowym rodzicem zostaje PID 1
  (albo specjalny proces „subreaper”).

## Stany procesu (zobaczysz je w `ps` i `top`)
- `R`: działa albo czeka na procesor (running).
- `S`: śpi, czeka na coś, np. dane z sieci albo czas (sleeping). Większość procesów jest w tym stanie.
- `D`: śpi i nie da się go przerwać, zwykle czeka na dysk.
- `T`: zatrzymany (np. Ctrl+Z).
- `Z`: zombie.

## Ćwiczenia w terminalu (na komputerze)
Na komputerze z Linuksem (albo WSL). Przy każdej komendzie powiedz sobie jednym zdaniem, co pokazała.

**a) Wszystkie procesy w systemie:**
```bash
ps aux | head -15
```
Kolumny: `USER` (czyj proces), `PID`, `%CPU`, `%MEM`, `STAT` (stan), `COMMAND`. Znajdź proces z PID 1.

**b) Drzewo procesów:**
```bash
pstree -p | head -30
```
Na samej górze jest `systemd(1)`, a wszystko inne od niego pochodzi.

**c) Twój shell i jego rodzic:**
```bash
echo $$
```
```bash
ps -o pid,ppid,cmd -p $$
```
`$$` to PID Twojego shella, a PPID to proces, który go uruchomił (np. terminal).

**d) Proces w tle i jego rodzic:**
```bash
sleep 300 &
```
```bash
ps -o pid,ppid,stat,cmd -C sleep
```
PPID procesu `sleep` to PID Twojego shella z punktu c. Stan to `S`, bo `sleep` śpi.

**e) Zatrzymanie i wznowienie (Ctrl+Z):** uruchom
```bash
sleep 200
```
Wciśnij **Ctrl+Z**, a potem:
```bash
jobs -l
```
```bash
ps -o pid,stat,cmd -C sleep
```
Jeden `sleep` ma stan `T` (zatrzymany). Wznów go w tle:
```bash
bg
```

**f) Sygnały:**
```bash
kill -TERM $(pgrep -n sleep)
```
```bash
kill -l
```
Pierwsza komenda wysyła SIGTERM do najnowszego `sleep`. Druga pokazuje listę wszystkich sygnałów: znajdź 9 i 15.
Zabij resztę:
```bash
pkill sleep
```

**g) Proces, który przechwytuje SIGTERM:** wklej do terminala:
```bash
bash -c 'trap "echo Dostałem SIGTERM, sprzątam..." TERM; echo "Mój PID: $$"; while true; do sleep 1; done' &
```
Wyślij mu SIGTERM (podstaw jego PID wypisany wyżej):
```bash
kill -TERM <PID>
```
Wypisze komunikat, ale **dalej działa**, bo przechwycił sygnał. Teraz:
```bash
kill -KILL <PID>
```
Tym razem ginie od razu, bo SIGKILL nie da się przechwycić.

**g2) SIGSTOP i SIGCONT, czyli zamrożenie procesu:**
```bash
sleep 500 &
```
```bash
kill -STOP $(pgrep -n sleep)
```
```bash
ps -o pid,stat,cmd -C sleep
```
Stan `T`, proces jest zamrożony. Wznów go:
```bash
kill -CONT $(pgrep -n sleep)
```

**g3) /proc, czyli skąd ps bierze dane:**
```bash
cat /proc/$$/status | head -10
```
To informacje o Twoim shellu: `Name`, `State`, `Pid`, `PPid`. Porównaj z wynikiem `ps -o pid,ppid -p $$`.
```bash
ps -ef | head -5
```
`ps -ef` to inny format listy procesów niż `ps aux` (ma kolumnę PPID). Oba są popularne.

**g4) Priorytety (nice):**
```bash
nice -n 10 sleep 400 &
```
```bash
ps -o pid,ni,pri,cmd -C sleep
```
Kolumna `NI` pokazuje 10. Zmień ją:
```bash
renice -n 15 -p $(pgrep -n sleep)
```
Spróbuj teraz obniżyć z powrotem do 0: `renice -n 0 -p <PID>`. Dostaniesz błąd uprawnień, bo podwyższać priorytet
może tylko root.

**g5) Obciążenie systemu:**
```bash
uptime
```
```bash
nproc
```
Porównaj pierwszą liczbę load average z liczbą rdzeni.

**g6) Kto zajmuje port (lsof):**
```bash
python3 -m http.server 8090 &
```
```bash
lsof -i :8090
```
Zobaczysz proces `python3`, jego PID i port. Tak szuka się procesu, który blokuje port. Zamknij serwer:
```bash
kill %1
```
Jeśli `%1` nie zadziała, użyj PID z `lsof`. Jeśli nie masz `lsof`, zainstaluj go przez `sudo apt install lsof`.

Na koniec posprzątaj wszystkie `sleep`:
```bash
pkill sleep
```

**h) Monitor na żywo:**
```bash
top
```
Spójrz na: `load average` (średnie obciążenie z 1, 5 i 15 minut), `Tasks` (ile procesów w jakim stanie) i kolumnę
`S`. Kolumna `NI` to nice. Wciśnij `P`, żeby posortować po CPU, i `M`, żeby po pamięci. Wyjdź klawiszem `q`.
Jeśli masz `htop`, porównaj.

Narzędzie z roadmapy, które dokładniej poznasz w lekcji o wydajności:
```bash
vmstat 1 5
```
Wypisze 5 pomiarów co sekundę. Kolumna `r` to procesy czekające na CPU, `free` to wolna pamięć, a `wa` to czas
czekania na dysk. Na razie tylko popatrz.

**i) Usługi systemd:**
```bash
systemctl status cron
```
Zobaczysz, czy usługa działa, jej PID i ostatnie logi. Jeśli `cron` nie istnieje, spróbuj `systemctl status ssh`.

## Bandit (opcjonalnie)
[OverTheWire: Bandit](https://overthewire.org/wargames/bandit/): przejdź poziomy 0 → 1 → 2. Łączysz się przez
SSH i w plikach szukasz hasła do kolejnego poziomu. Instrukcja logowania jest na stronie poziomu 0.

## Sprawdź się

:::quiz_single{id=syscall}
question: "Program w Pythonie wywołuje `open(\"dane.txt\")`. Co się dzieje pod spodem?"
options:
  - {text: "Interpreter prosi jądro o otwarcie pliku wywołaniem systemowym (syscall)", correct: true}
  - {text: "Python czyta dysk bezpośrednio, bo działa w user space", correct: false, why: "W user space nie ma bezpośredniego dostępu do sprzętu; to właśnie dlatego istnieją syscalle."}
  - {text: "Plik otwiera powłoka `bash`, która uruchomiła Pythona", correct: false, why: "Powłoka tylko uruchomiła proces; każdy proces sam prosi jądro o pliki."}
explanation: "Wywołanie `open` w Pythonie kończy się syscallem `openat` do jądra. Możesz to zobaczyć narzędziem `strace`."
:::

:::quiz_single{id=watek-proces}
question: "Dwa wątki jednego procesu i dwa osobne procesy: co jest prawdą?"
options:
  - {text: "Wątki dzielą pamięć procesu, procesy domyślnie mają osobne przestrzenie pamięci", correct: true}
  - {text: "Procesy dzielą pamięć, wątki mają osobne", correct: false, why: "Odwrotnie."}
  - {text: "W CPythonie wątki liczą równolegle na wielu rdzeniach, więc procesy nie są potrzebne", correct: false, why: "GIL pozwala w danej chwili wykonywać kod Pythona tylko jednemu wątkowi; do obliczeń używa się `multiprocessing`. (Wyjątkiem jest eksperymentalna wersja CPythona bez GIL od 3.13.)"}
:::

:::order{id=fork-exec}
question: "Ułóż w kolejności, co się dzieje, gdy wpisujesz `ls` w bashu."
steps:
  - "bash wywołuje fork: powstaje kopia procesu bash z nowym PID"
  - "dziecko wywołuje exec: jego kod zostaje podmieniony na program ls"
  - "ls działa i kończy się z kodem wyjścia"
  - "rodzic (bash) odbiera kod wyjścia dziecka (wait)"
:::

:::match{id=sygnaly}
question: "Dopasuj sygnał do opisu"
pairs:
  - {left: "SIGTERM (15)", right: "prośba o zakończenie, proces może posprzątać"}
  - {left: "SIGKILL (9)", right: "natychmiastowe zabicie, nie da się przechwycić"}
  - {left: "SIGINT (2)", right: "wysyłany przez Ctrl+C"}
  - {left: "SIGHUP (1)", right: "zamknięto terminal, często też „przeładuj konfigurację”"}
:::

:::quiz_multi{id=nieprzechwytywalne}
question: "Których sygnałów proces NIE może przechwycić ani zignorować?"
options:
  - {text: "SIGKILL", correct: true}
  - {text: "SIGSTOP", correct: true}
  - {text: "SIGTERM", correct: false, why: "SIGTERM można obsłużyć, np. `trap` w bashu albo `signal.signal` w Pythonie."}
  - {text: "SIGINT", correct: false, why: "Ctrl+C da się przechwycić; w Pythonie domyślnie zamienia się w `KeyboardInterrupt`."}
:::

:::true_false{id=docker-stop}
statement: "`docker stop` od razu wysyła SIGKILL do głównego procesu kontenera."
answer: false
why: "Najpierw wysyła SIGTERM i czeka (domyślnie 10 s). Dopiero gdy proces się nie zakończy, wysyła SIGKILL. Dlatego aplikacja w kontenerze powinna obsługiwać SIGTERM."
:::

:::quiz_single{id=zombie}
question: "W `ps` widzisz proces w stanie `Z`. Co to znaczy?"
options:
  - {text: "Proces się zakończył, ale rodzic nie odebrał jeszcze jego kodu wyjścia", correct: true}
  - {text: "Proces zawiesił się i zużywa 100% CPU", correct: false, why: "Zombie nie działa i nie zużywa CPU, zostaje tylko wpis w tabeli procesów."}
  - {text: "Rodzic procesu umarł, a proces dalej działa", correct: false, why: "To sierota (orphan); adoptuje ją PID 1 albo subreaper."}
  - {text: "Proces czeka na dysk i nie da się go przerwać", correct: false, why: "To stan `D`."}
explanation: "Zombie nie da się zabić sygnałem, bo już nie żyje. Znika, gdy rodzic wywoła `wait` albo gdy rodzic umrze i zombie przejmie PID 1, który je sprząta."
:::

:::match{id=stany}
question: "Dopasuj literę stanu z `ps` do znaczenia"
pairs:
  - {left: "R", right: "działa albo czeka na procesor"}
  - {left: "S", right: "śpi, czeka na zdarzenie (sieć, czas)"}
  - {left: "D", right: "nieprzerywalny sen, zwykle czeka na dysk"}
  - {left: "T", right: "zatrzymany (Ctrl+Z, SIGSTOP)"}
:::

:::quiz_single{id=load}
question: "`uptime` pokazuje load average 6.0, a `nproc` zwraca 4. Co z tego wynika?"
options:
  - {text: "Średnio więcej procesów chce działać (albo czeka na dysk), niż jest rdzeni, więc część czeka w kolejce", correct: true}
  - {text: "Procesor jest zajęty w 6%", correct: false, why: "Load average to średnia liczba procesów, a nie procent."}
  - {text: "System ma 6 uruchomionych procesów", correct: false, why: "Procesów jest zwykle setki; load liczy tylko te w stanie R i D."}
explanation: "W Linuksie load average liczy procesy w stanie R (działające lub czekające na CPU) i D (nieprzerywalny sen, zwykle I/O). Wysoki load przy niskim użyciu CPU często znaczy problem z dyskiem."
:::

:::quiz_single{id=port}
question: "Serwer nie startuje z błędem „Address already in use” na porcie 8080. Którą komendą znajdziesz proces, który zajmuje port?"
options:
  - {text: "`lsof -i :8080` (albo `ss -ltnp`)", correct: true}
  - {text: "`ps aux | grep 8080`", correct: false, why: "Zadziała tylko, jeśli numer portu jest w linii komend procesu; często go tam nie ma."}
  - {text: "`kill -9 8080`", correct: false, why: "To wyśle SIGKILL do procesu o PID 8080, a nie do procesu na porcie 8080."}
:::

:::flashcard{id=pid1}
front: "Co to PID 1 i kto adoptuje sieroty?"
back: "Pierwszy proces po starcie systemu (dziś zwykle systemd), przodek wszystkich procesów. Osierocone procesy przejmuje PID 1 (albo proces oznaczony jako subreaper). W kontenerze PID 1 to główny proces aplikacji."
:::

:::flashcard{id=nice}
front: "Zakres wartości nice i kto może podnieść priorytet?"
back: "Od -20 (najwyższy priorytet) do +19 (najniższy), domyślnie 0. Obniżać priorytet (zwiększać nice) może każdy dla swoich procesów; podwyższać tylko root."
:::

:::flashcard{id=proc}
front: "Co to /proc i skąd `ps` bierze dane?"
back: "Wirtualny system plików od jądra, nie leży na dysku. `/proc/<PID>/` ma informacje o procesie (status, otwarte pliki, linia komend); `ps` i `top` czytają je stamtąd."
:::
