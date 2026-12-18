---
id: c02-linux-pliki.l01
title: "Linux: pliki, uprawnienia i użytkownicy"
estimated_minutes: 100
objectives:
  - "Znam układ katalogów (FHS) i wiem, co przechowuje i-węzeł"
  - "Odróżniam dowiązanie twarde od miękkiego"
  - "Czytam i ustawiam uprawnienia rwx (zapis literowy i liczbowy), rozumiem umask i bity specjalne"
  - "Zarządzam użytkownikami i grupami, rozumiem różnicę między su a sudo"
sources:
  - title: "roadmap.sh: Linux (Files, Permissions, Users)"
    url: "https://roadmap.sh/linux"
    kind: docs
  - title: "The Linux Command Line, rozdz. 9 „Permissions” (darmowy PDF)"
    url: "https://linuxcommand.org/tlcl.php"
    kind: book
---
## „Wszystko jest plikiem” i drzewo katalogów (FHS)
W Linuksie prawie wszystko wygląda jak plik: zwykłe pliki, katalogi, urządzenia (`/dev/sda` to dysk,
`/dev/null` to „czarna dziura”), a nawet informacje o procesach (`/proc`, znasz z lekcji 1). Dzięki temu te
same narzędzia (`cat`, `ls`, uprawnienia) działają na wszystkim.

Wszystko wisi na jednym drzewie, które zaczyna się od `/`. Nie ma liter dysków jak `C:`. Układ katalogów opisuje
standard **FHS** (Filesystem Hierarchy Standard), żeby każda dystrybucja trzymała rzeczy w tych samych miejscach:

| Katalog | Co tam jest | Przykład z życia |
|---|---|---|
| `/etc` | konfiguracja systemu i usług | `/etc/hosts`, `/etc/ssh/sshd_config`, Caddyfile często w `/etc/caddy` |
| `/home` | katalogi domowe użytkowników | `/home/dawid` |
| `/root` | katalog domowy roota (nie w `/home`) | |
| `/var` | dane, które się zmieniają | logi w `/var/log`, Docker w `/var/lib/docker`, bazy w `/var/lib/postgresql` |
| `/tmp` | pliki tymczasowe, kasowane przy restarcie | |
| `/usr` | zainstalowane programy i biblioteki | `/usr/bin/python3`; `/usr/local` na rzeczy instalowane ręcznie |
| `/bin`, `/sbin`, `/lib` | podstawowe programy i biblioteki | w nowych systemach to tylko dowiązania do `/usr/bin` itd. |
| `/opt` | duże programy spoza dystrybucji | |
| `/dev` | urządzenia | `/dev/sda`, `/dev/null` |
| `/proc`, `/sys` | wirtualne: informacje z jądra, nie leżą na dysku | `/proc/<PID>` z lekcji 1 |
| `/boot` | jądro i bootloader | |
| `/mnt`, `/media` | miejsca do montowania dysków i pendrive'ów | |
| `/srv`, `/run` | dane usług, pliki działających usług (PID-y, sockety) | |

**Ścieżka bezwzględna** zaczyna się od `/` (`/home/dawid/notatki.txt`). **Względna** liczy się od bieżącego
katalogu (`notatki.txt`, `../inny`). `.` to bieżący katalog, `..` to nadrzędny, `~` to Twój katalog domowy.

## I-węzeł (inode): gdzie Linux trzyma informacje o pliku
Każdy plik ma swój **i-węzeł**: strukturę z metadanymi, którą rozpoznaje się po **numerze i-węzła**. I-węzeł
przechowuje: typ pliku, uprawnienia, właściciela i grupę, rozmiar, czasy (modyfikacji, zmiany, dostępu), liczbę
dowiązań i wskaźniki do bloków z danymi na dysku.

**I-węzeł nie przechowuje nazwy pliku.** Nazwę trzyma katalog. Katalog to w praktyce tabelka
„nazwa → numer i-węzła”.

Analogia: biblioteka. I-węzeł to karta katalogowa książki (autor, liczba stron, gdzie stoi na półce), a sama
książka na półce to dane. Nazwa pliku to tylko wpis w spisie treści działu, który wskazuje na kartę.

- `ls -i` pokazuje numery i-węzłów, `stat plik` pokazuje wszystko z i-węzła.
- I-węzłów na dysku jest skończona liczba. Można mieć wolne miejsce, a i tak nie móc stworzyć pliku, bo
  skończyły się i-węzły (np. miliony małych plików sesji). Sprawdzasz to przez `df -i`.

## Dowiązania: twarde (hard link) i miękkie (soft / symbolic link)
| | Twarde (`ln cel nazwa`) | Miękkie (`ln -s cel nazwa`) |
|---|---|---|
| Czym jest | druga nazwa dla **tego samego i-węzła** | osobny mały plik, w którym zapisana jest **ścieżka** do celu |
| Numer i-węzła | taki sam jak oryginału | własny |
| Gdy skasujesz oryginał | dane zostają, bo druga nazwa nadal wskazuje na i-węzeł | link się „psuje” (dangling link), wskazuje w próżnię |
| Między dyskami / partycjami | nie da się | da się |
| Na katalogi | zwykle nie wolno | wolno |
| W `ls -l` | wygląda jak zwykły plik, rośnie licznik dowiązań | `l` na początku i `nazwa -> cel` |

Ważna konsekwencja: `rm` nie „kasuje danych”, tylko usuwa jedną nazwę (wpis w katalogu). Dane znikają dopiero,
gdy licznik dowiązań spadnie do 0 i żaden proces nie ma już tego pliku otwartego.

Analogia: twarde dowiązanie to drugi wpis w spisie treści, który wskazuje tę samą kartę. Miękkie to karteczka
„książka stoi w dziale B, półka 3”. Jeśli ktoś ją przeniesie, karteczka kłamie.

Przykład z życia: w `/etc/nginx/sites-enabled/` trzyma się miękkie dowiązania do plików z `sites-available/`.
Wyłączenie strony to usunięcie dowiązania, a sam plik konfiguracji zostaje.

## Uprawnienia: rwx dla właściciela, grupy i reszty
Wynik `ls -l`:
```
-rwxr-x---  1  dawid  devs  1234  gru 11 10:00  skrypt.sh
│└┬┘└┬┘└┬┘     └─┬─┘  └┬─┘
│ │  │  │        │     └ grupa pliku
│ │  │  │        └ właściciel (user)
│ │  │  └ others: reszta świata
│ │  └ group: członkowie grupy pliku
│ └ user (owner): właściciel
└ typ: - plik, d katalog, l dowiązanie miękkie, c/b urządzenie, s socket, p potok
```

Trzy prawa:
| | Dla pliku | Dla katalogu |
|---|---|---|
| `r` (read) | czytać zawartość | wypisać nazwy w środku (`ls`) |
| `w` (write) | zmieniać zawartość | tworzyć, usuwać i zmieniać nazwy plików w środku |
| `x` (execute) | uruchomić jako program | wejść do środka (`cd`) i dostać się do plików |

Dwie rzeczy, które zaskakują i o które pytają na rozmowach:
- **O skasowaniu pliku decyduje prawo `w` do katalogu, a nie do pliku.** Plik tylko do odczytu da się usunąć,
  jeśli masz `w` (i `x`) do katalogu, w którym leży.
- Katalog z `r`, ale bez `x`: widzisz nazwy plików, ale nie wejdziesz i nie otworzysz żadnego z nich.

**Zapis liczbowy (ósemkowy):** `r = 4`, `w = 2`, `x = 1`, sumujesz osobno dla user, group, others.
| Zapis | Znaczy | Typowo dla |
|---|---|---|
| `755` | `rwxr-xr-x` | programy, skrypty, katalogi |
| `644` | `rw-r--r--` | zwykłe pliki |
| `600` | `rw-------` | klucze SSH, pliki z hasłami (`.env`) |
| `700` | `rwx------` | prywatne katalogi, np. `~/.ssh` |
| `777` | wszyscy wszystko | prawie nigdy; zwykle to błąd bezpieczeństwa |

Przykład z życia: SSH **odmówi użycia klucza**, jeśli plik klucza prywatnego ma uprawnienia szersze niż
`600` („UNPROTECTED PRIVATE KEY FILE”).

**Kolejność sprawdzania:** jeśli jesteś właścicielem, liczą się tylko prawa user. Jeśli nie, ale jesteś w grupie
pliku, liczą się prawa group. W pozostałych przypadkach liczą się prawa others. Root omija te sprawdzenia
(z wyjątkiem `x`: nawet root nie uruchomi pliku, który nie ma `x` dla nikogo).

## Zmiana uprawnień i właściciela: chmod, chown, chgrp, umask
- **`chmod`** zmienia uprawnienia. Liczbowo: `chmod 640 plik`. Symbolicznie: `chmod u+x plik` (dodaj x
  właścicielowi), `chmod g-w plik` (zabierz w grupie), `chmod o= plik` (zabierz reszcie wszystko),
  `chmod a+r plik` (dodaj r wszystkim). `-R` działa rekurencyjnie.
- **`chown`** zmienia właściciela: `sudo chown www-data:www-data plik` (user:grupa naraz). Zmienić właściciela
  może tylko root.
- **`chgrp`** zmienia samą grupę: `chgrp devs plik`. Wolno Ci to zrobić, jeśli jesteś właścicielem i należysz
  do tej grupy.
- **`umask`** to „maska”, która **zabiera** uprawnienia nowym plikom. Programy tworzą pliki z prawami 666,
  a katalogi z 777, a umask odejmuje z tego swoje bity. Przy umask `022` nowy plik ma `644`, a katalog `755`.
  Przy `002` plik ma `664`, a katalog `775`. Swoją maskę sprawdzisz komendą `umask`.

**Bity specjalne** (wystarczy wiedzieć, co to jest):
- **setuid** (`s` w miejscu x właściciela): program działa z prawami **właściciela pliku**, a nie tego, kto go
  uruchomił. Przykład: `/usr/bin/passwd` należy do roota i ma setuid. Dzięki temu zwykły użytkownik może zmienić
  swoje hasło, które leży w `/etc/shadow`, a tam pisać może tylko root.
- **setgid** na katalogu: nowe pliki w środku dziedziczą grupę katalogu. Wygodne we wspólnych katalogach zespołu.
- **sticky bit** (`t` na końcu, np. `/tmp` ma `drwxrwxrwt`): w katalogu, do którego wszyscy mogą pisać, każdy
  może kasować tylko swoje pliki.

## Użytkownicy i grupy
Dla jądra użytkownik to po prostu liczba **UID**, a grupa to liczba **GID**. Nazwy są tylko dla ludzi.
- **UID 0 to root.** Konta systemowe (dla usług, np. `www-data`, `postgres`, `systemd-network`) mają zwykle
  UID poniżej 1000 i nie da się na nie zalogować. Zwykli ludzie zaczynają się od 1000.
- Usługi działają na osobnych kontach, żeby włamanie do jednej nie dawało dostępu do wszystkiego (zasada
  najmniejszych uprawnień).
- Każdy użytkownik ma **grupę główną** (zwykle o tej samej nazwie, co on) i może należeć do **grup dodatkowych**.
  Grupa pozwala dać kilku osobom dostęp do plików bez dawania im roota.

Gdzie to jest zapisane:
| Plik | Co zawiera | Kto czyta |
|---|---|---|
| `/etc/passwd` | `nazwa:x:UID:GID:opis:katalog_domowy:powłoka` | wszyscy |
| `/etc/shadow` | hashe haseł i daty ich ważności | tylko root |
| `/etc/group` | `grupa:x:GID:członkowie` | wszyscy |

Komendy (wymienione na roadmap.sh):
- **Użytkownicy:** `useradd` (niskopoziomowa; bez `-m` nie tworzy katalogu domowego), `adduser` (wygodny,
  interaktywny skrypt w Debianie/Ubuntu), `userdel` / `deluser` (usuwanie; `userdel -r` kasuje też katalog
  domowy), `usermod` (zmiana konta), `passwd` (zmiana hasła).
- **Grupy:** `groupadd`, `groupdel`, `groupmod` (np. zmiana nazwy), `gpasswd -a user grupa` /
  `gpasswd -d user grupa` (dodaj / usuń członka).
- **`usermod -aG grupa user`** dodaje użytkownika do grupy dodatkowej. **`-a` jest kluczowe:** bez niego
  `-G` zastępuje całą listę grup użytkownika, który traci resztę grup.
- **Sprawdzanie:** `id`, `groups`, `whoami`, `getent passwd dawid`.
- Nowa grupa zaczyna działać dopiero **po ponownym zalogowaniu** (albo w nowej powłoce przez `newgrp grupa`).

Przykład z życia: `sudo usermod -aG docker $USER`, żeby używać Dockera bez `sudo`. Uwaga: członkostwo
w grupie `docker` daje w praktyce uprawnienia roota, bo możesz uruchomić kontener z zamontowanym `/`.

## Root, su i sudo
**Root** może wszystko: czytać i kasować każdy plik, zabić każdy proces, zmienić każde ustawienie. Dlatego na
co dzień się na niego nie loguje.
| | `su - nazwa` | `sudo komenda` |
|---|---|---|
| Co robi | przełącza Cię na innego użytkownika (domyślnie roota) na całą sesję | uruchamia **jedną** komendę jako root |
| Czyje hasło | hasło **docelowego** użytkownika | **Twoje** hasło |
| Kto może | ktoś, kto zna hasło | tylko osoby wpisane w `/etc/sudoers` (lub w grupie `sudo`/`wheel`) |
| Ślad | trudno powiedzieć, kto co zrobił | każde użycie jest logowane (kto, kiedy, jaka komenda) |

- `/etc/sudoers` edytuje się tylko przez `sudo visudo`, który sprawdza składnię. Błąd w tym pliku może odciąć
  Ci `sudo` całkiem.
- `sudo -l` pokazuje, co wolno Ci uruchamiać. `sudo -i` daje powłokę roota (używaj oszczędnie).
- `su -` z myślnikiem ładuje pełne środowisko docelowego użytkownika (jego katalog i zmienne). Bez myślnika
  zostajesz w swoim środowisku.

**Dlaczego sudo, a nie logowanie na roota:** każda komenda jest świadoma (wpisujesz `sudo`), wszystko jest
w logach, nie dzielisz się jednym hasłem roota z całym zespołem, a pomyłka w zwykłej komendzie nie zniszczy
systemu.

## Ćwiczenia w terminalu (na komputerze)
Wszystkie ćwiczenia robisz w osobnym katalogu, żeby niczego nie popsuć. Przy każdej komendzie zapisz w zeszycie
jednym zdaniem, co pokazała.

**a) Rozejrzyj się po drzewie:**
```bash
ls /
```
```bash
ls -l /etc | head -15
```
```bash
ls -l /dev/null /dev/sda* 2>/dev/null
```
Przy `/dev` pierwsza litera to `c` albo `b` (urządzenia znakowe i blokowe), a nie `-`.

**b) Katalog do ćwiczeń i pierwszy plik:**
```bash
mkdir -p ~/lekcja2 && cd ~/lekcja2
```
```bash
touch notatka.txt && ls -l notatka.txt
```
```bash
umask
```
Sprawdź, czy uprawnienia nowego pliku zgadzają się z tym, co wynika z Twojego umaska (666 minus maska).

**c) i-węzeł i stat:**
```bash
echo "ala ma kota" > dane.txt
```
```bash
ls -li dane.txt
```
```bash
stat dane.txt
```
Znajdź w wyniku `stat`: numer i-węzła (Inode), liczbę dowiązań (Links), uprawnienia (Access) i właściciela.

**d) Twarde i miękkie dowiązanie:**
```bash
ln dane.txt twardy.txt
```
```bash
ln -s dane.txt miekki.txt
```
```bash
ls -li
```
Porównaj numery i-węzłów: `twardy.txt` ma ten sam co `dane.txt`, a `miekki.txt` inny. Licznik dowiązań przy
`dane.txt` wzrósł do 2.

**e) Skasuj oryginał i zobacz, co zostało:**
```bash
rm dane.txt
```
```bash
cat twardy.txt
```
```bash
cat miekki.txt
```
```bash
ls -l
```
Twarde dowiązanie nadal pokazuje tekst, a miękkie zgłasza błąd. W `ls -l` miękkie wskazuje na nieistniejący
plik (często na czerwono).

**f) Uprawnienia pliku: skrypt, który nie chce się uruchomić:**
```bash
printf '#!/bin/bash\necho "Działam jako: $(whoami)"\n' > skrypt.sh
```
```bash
./skrypt.sh
```
Dostaniesz „Permission denied”, bo nie ma `x`. Teraz:
```bash
chmod u+x skrypt.sh && ls -l skrypt.sh && ./skrypt.sh
```
```bash
chmod 600 skrypt.sh && ls -l skrypt.sh
```
```bash
chmod 755 skrypt.sh && ls -l skrypt.sh
```
Przy każdej zmianie przetłumacz sobie zapis literowy na liczbowy i odwrotnie.

**g) Uprawnienia katalogu: kasowanie pliku tylko do odczytu:**
```bash
mkdir szuflada && echo tajne > szuflada/plik.txt && chmod 444 szuflada/plik.txt
```
```bash
ls -l szuflada
```
```bash
rm -f szuflada/plik.txt && ls szuflada
```
Plik był tylko do odczytu, a i tak zniknął, bo masz `w` do katalogu `szuflada`.

**h) Katalog bez x:**
```bash
echo test > szuflada/a.txt && chmod 644 szuflada && ls -ld szuflada
```
```bash
ls szuflada
```
```bash
cat szuflada/a.txt
```
```bash
chmod 755 szuflada
```
Bez `x` nazwy plików jeszcze widać (`ls` może wypisać błędy przy szczegółach), ale `cat` dostaje „Permission
denied”. Ostatnia komenda przywraca normalne prawa.

**i) Bity specjalne w systemie:**
```bash
ls -l /usr/bin/passwd
```
```bash
ls -ld /tmp
```
Przy `passwd` szukaj `s` w miejscu x właściciela (setuid), a przy `/tmp` litery `t` na końcu (sticky bit).

**j) Kim jesteś i do jakich grup należysz:**
```bash
id
```
```bash
groups
```
```bash
getent passwd $USER
```
Rozbij wynik `getent` na pola: nazwa, x, UID, GID, opis, katalog domowy, powłoka.

**k) Konta w systemie i plik z hasłami:**
```bash
cut -d: -f1,3,7 /etc/passwd | head -20
```
```bash
ls -l /etc/passwd /etc/shadow
```
```bash
cat /etc/shadow
```
Ostatnia komenda kończy się „Permission denied”. Porównaj uprawnienia obu plików. Zwróć uwagę, że konta
systemowe mają UID poniżej 1000 i powłokę w rodzaju `/usr/sbin/nologin`.

**l) Co wolno Ci przez sudo:**
```bash
sudo -l
```
Zobaczysz, czy masz pełne `sudo` (np. `(ALL : ALL) ALL`). Przez `sudo` czasem przechodzisz dzięki grupie `sudo`
albo `adm`: sprawdź w wyniku `groups`.

**m) Ile i-węzłów zostało na dysku:**
```bash
df -i /
```
Kolumna `IUse%` mówi, ile procent i-węzłów jest już zajętych.

**n) Opcjonalnie: użytkownik testowy (zmienia system, więc na końcu go usuń):**
```bash
sudo useradd -m -s /bin/bash testowy
```
```bash
sudo passwd testowy
```
```bash
getent passwd testowy && ls -ld /home/testowy
```
```bash
sudo groupadd zespol && sudo usermod -aG zespol testowy && id testowy
```
```bash
su - testowy
```
W środku sprawdź `whoami` i `pwd`, spróbuj `ls ~dawid` i `sudo ls` (nie zadziała, bo `testowy` nie ma sudo),
potem wyjdź komendą `exit`. Sprzątanie:
```bash
sudo userdel -r testowy && sudo groupdel zespol
```

**o) Sprzątanie katalogu ćwiczeń:**
```bash
cd ~ && trash-put ~/lekcja2
```

## Bandit (opcjonalnie)
[OverTheWire: Bandit](https://overthewire.org/wargames/bandit/): poziomy 3 → 4 → 5 → 6. Ćwiczysz pliki ukryte
(`ls -a`), typ pliku (`file`) i szukanie po rozmiarze, właścicielu i uprawnieniach (`find -size`, `-user`,
`-group`, `-readable`). To dokładnie materiał z dzisiejszej lekcji.

## Sprawdź się

:::match{id=fhs}
question: "Dopasuj katalog do zawartości"
pairs:
  - {left: "/etc", right: "konfiguracja systemu i usług"}
  - {left: "/var/log", right: "logi"}
  - {left: "/tmp", right: "pliki tymczasowe"}
  - {left: "/proc", right: "wirtualne informacje z jądra o procesach"}
  - {left: "/home", right: "katalogi domowe użytkowników"}
:::

:::quiz_single{id=nazwa-pliku}
question: "Gdzie Linux przechowuje nazwę pliku?"
options:
  - {text: "We wpisie katalogu, który mapuje nazwę na numer i-węzła", correct: true}
  - {text: "W i-węźle razem z uprawnieniami", correct: false, why: "I-węzeł ma metadane (typ, prawa, właściciel, rozmiar, czasy, liczba dowiązań, bloki), ale nie nazwę. Dzięki temu jeden i-węzeł może mieć kilka nazw (dowiązania twarde)."}
  - {text: "Na początku bloku z danymi pliku", correct: false}
:::

:::quiz_single{id=inody}
question: "`df -h` pokazuje 40% wolnego miejsca, a mimo to nie da się utworzyć nowego pliku („No space left on device”). Co sprawdzasz?"
options:
  - {text: "`df -i`, bo mogły się skończyć i-węzły (np. miliony małych plików)", correct: true}
  - {text: "`free -h`, bo skończyła się pamięć RAM", correct: false, why: "Brak RAM nie daje tego błędu przy tworzeniu pliku."}
  - {text: "`chmod`, bo brakuje uprawnień", correct: false, why: "Brak uprawnień daje „Permission denied”, a nie „No space left on device”."}
:::

:::quiz_multi{id=linki}
question: "Tworzysz `ln plik.txt twardy` i `ln -s plik.txt miekki`, a potem `rm plik.txt`. Co jest prawdą?"
options:
  - {text: "`cat twardy` dalej pokazuje zawartość", correct: true, why: "Twarde dowiązanie wskazuje ten sam i-węzeł; licznik dowiązań spadł z 2 do 1, więc dane zostają."}
  - {text: "`cat miekki` kończy się błędem „No such file or directory”", correct: true, why: "Miękkie dowiązanie zawiera ścieżkę `plik.txt`, której już nie ma."}
  - {text: "`twardy` i `miekki` mają ten sam numer i-węzła", correct: false, why: "Miękkie dowiązanie to osobny plik z własnym i-węzłem."}
  - {text: "Dane pliku zostały usunięte z dysku", correct: false, why: "Dane znikają dopiero, gdy licznik dowiązań spadnie do 0 i żaden proces nie ma pliku otwartego."}
:::

:::quiz_single{id=kasowanie}
question: "Plik `raport.txt` ma uprawnienia `r--r--r--` i należy do innego użytkownika. Masz prawa `rwx` do katalogu, w którym leży (katalog bez sticky bit). Czy możesz go usunąć?"
options:
  - {text: "Tak, bo usunięcie pliku to zmiana katalogu, a do katalogu masz `w` i `x`", correct: true}
  - {text: "Nie, bo plik nie ma prawa `w`", correct: false, why: "Prawo `w` do pliku pozwala zmieniać jego zawartość, a nie usuwać wpis z katalogu."}
  - {text: "Tylko jako root", correct: false}
explanation: "Gdyby katalog miał sticky bit (jak `/tmp`), mógłbyś kasować tylko swoje pliki."
:::

:::cloze{id=osemkowo}
text: "Zapis `rwxr-x---` to liczbowo {{c1::750}}, a `rw-r--r--` to {{c2::644}}."
accept: {c1: ["750"], c2: ["644"]}
:::

:::quiz_single{id=klucz-ssh}
question: "Jakie uprawnienia powinien mieć prywatny klucz SSH `~/.ssh/id_ed25519`?"
options:
  - {text: "`600`", correct: true}
  - {text: "`644`", correct: false, why: "Inni mogliby czytać klucz; SSH odmówi jego użycia („UNPROTECTED PRIVATE KEY FILE”)."}
  - {text: "`755`", correct: false}
  - {text: "`777`", correct: false}
:::

:::quiz_single{id=umask}
question: "Twój umask to `027`. Jakie uprawnienia dostanie nowy plik utworzony przez `touch` (domyślnie 666)?"
options:
  - {text: "`640`", correct: true, why: "666 bez bitów 027: właściciel rw-, grupa traci w (r--), inni tracą wszystko (---)."}
  - {text: "`750`", correct: false, why: "To wynik dla katalogu (777 bez 027). Pliki zaczynają od 666, więc nie dostają `x`."}
  - {text: "`644`", correct: false, why: "To wynik dla umask 022."}
  - {text: "`027`", correct: false}
:::

:::match{id=bity-specjalne}
question: "Dopasuj bit specjalny do opisu"
pairs:
  - {left: "setuid na programie", right: "program działa z prawami właściciela pliku (np. passwd)"}
  - {left: "setgid na katalogu", right: "nowe pliki dziedziczą grupę katalogu"}
  - {left: "sticky bit na katalogu", right: "każdy kasuje tylko swoje pliki (np. /tmp)"}
:::

:::true_false{id=usermod}
statement: "`sudo usermod -G docker jan` dodaje użytkownika jan do grupy docker i zachowuje jego pozostałe grupy dodatkowe."
answer: false
why: "Bez `-a` opcja `-G` zastępuje całą listę grup dodatkowych. Poprawnie: `sudo usermod -aG docker jan`, a zmiana działa po ponownym zalogowaniu."
:::

:::quiz_single{id=grupa-docker}
question: "Dlaczego członkostwo w grupie `docker` uważa się za równoważne z rootem?"
options:
  - {text: "Można uruchomić kontener z zamontowanym `/` hosta i zmieniać w nim dowolne pliki", correct: true}
  - {text: "Grupa docker ma GID 0", correct: false}
  - {text: "Docker loguje się automatycznie na konto roota przez su", correct: false}
:::

:::match{id=pliki-kont}
question: "Dopasuj plik do zawartości"
pairs:
  - {left: "/etc/passwd", right: "konta: UID, GID, katalog domowy, powłoka; czytelny dla wszystkich"}
  - {left: "/etc/shadow", right: "hashe haseł; czyta tylko root"}
  - {left: "/etc/group", right: "grupy i ich członkowie"}
  - {left: "/etc/sudoers", right: "kto może używać sudo; edycja przez visudo"}
:::

:::flashcard{id=su-sudo}
front: "`su` a `sudo`?"
back: "`su` przełącza na innego użytkownika (domyślnie root) na całą sesję i wymaga jego hasła. `sudo` uruchamia jedną komendę jako root na Twoje hasło, tylko jeśli pozwala na to `/etc/sudoers`, i każde użycie jest logowane."
:::

:::flashcard{id=x-katalog}
front: "Co daje prawo `x`, a co `r` na katalogu?"
back: "`x`: wejście do katalogu i dostęp do plików w środku (po nazwie). `r`: wypisanie nazw (`ls`). Z samym `r` bez `x` widzisz nazwy, ale nie otworzysz plików."
:::
