---
id: c06-ssh-tls.l01
title: "SSH: klucze, config, agent i tunele"
estimated_minutes: 45
objectives:
  - "Wyjaśniam, jak działa logowanie kluczem i dlaczego klucz prywatny nie opuszcza mojego komputera"
  - "Wiem, do czego służy known_hosts i co oznacza ostrzeżenie o zmienionym kluczu hosta"
  - "Piszę wpisy w ~/.ssh/config i łączę się przez bastion z ProxyJump"
  - "Zestawiam tunel lokalny (-L) i wiem, czym różni się od zdalnego (-R)"
sources:
  - title: "man ssh(1)"
    url: "https://man.openbsd.org/ssh"
    kind: docs
  - title: "man ssh_config(5)"
    url: "https://man.openbsd.org/ssh_config"
    kind: docs
  - title: "man ssh-keygen(1)"
    url: "https://man.openbsd.org/ssh-keygen"
    kind: docs
  - title: "man sshd_config(5)"
    url: "https://man.openbsd.org/sshd_config"
    kind: docs
---
## Co robi SSH
**SSH** (Secure Shell) to protokół zdalnego logowania i wykonywania komend przez szyfrowane połączenie.
Serwer (`sshd`) domyślnie słucha na porcie TCP **22**. Na SSH działają też `scp`, `sftp`, `rsync` i `git`
(adresy `git@github.com:...`).

Przy każdym połączeniu dzieją się dwie **niezależne** weryfikacje:

1. **Klient sprawdza serwer.** Serwer przedstawia swój **klucz hosta**. Klient porównuje go z zapisanym
   wcześniej w pliku `~/.ssh/known_hosts`. To chroni przed podszyciem się pod serwer.
2. **Serwer sprawdza użytkownika.** Hasłem albo, lepiej, **kluczem**.

Cała sesja jest szyfrowana kluczem ustalonym na początku połączenia, więc nikt po drodze nie widzi ani komend, ani hasła.

Podstawowe użycie:

```bash
ssh uzytkownik@serwer             # interaktywna sesja
ssh uzytkownik@serwer 'uptime'    # jedna komenda i koniec
ssh -p 2222 uzytkownik@serwer     # inny port
scp plik.txt uzytkownik@serwer:/tmp/
```

## Klucze: para publiczny i prywatny
Klucz SSH to **para**: klucz prywatny (zostaje u Ciebie, nikomu go nie dajesz) i klucz publiczny (możesz go
rozdawać). Parę tworzy `ssh-keygen`:

```bash
ssh-keygen -t ed25519 -C "dawid@laptop"
```

Powstają dwa pliki: `~/.ssh/id_ed25519` (prywatny) i `~/.ssh/id_ed25519.pub` (publiczny). `-t ed25519` wybiera
nowoczesny, krótki i szybki typ klucza, a `-C` to komentarz, po którym rozpoznasz klucz. Program zapyta
o **passphrase**, czyli hasło szyfrujące plik klucza prywatnego na dysku. Warto je ustawić: skradziony plik
bez hasła jest wtedy bezużyteczny.

Klucz **publiczny** dopisujesz na serwerze do pliku `~/.ssh/authorized_keys` użytkownika, na którego chcesz
się logować (najprościej przez `ssh-copy-id uzytkownik@serwer`).

Jak przebiega logowanie kluczem:

1. Klient mówi: „chcę się zalogować tym kluczem publicznym”.
2. Serwer sprawdza, czy ten klucz jest w `authorized_keys`.
3. Klient **podpisuje** kluczem prywatnym dane związane z tą konkretną sesją i wysyła podpis.
4. Serwer weryfikuje podpis kluczem publicznym. Zgadza się, więc wpuszcza.

Klucz prywatny **nigdy nie jest wysyłany** do serwera. Serwer nie poznaje niczego, czym mógłby się potem
podszyć pod Ciebie. To przewaga nad hasłem, które trafia do serwera przy każdym logowaniu.

**Uprawnienia plików mają znaczenie.** Klient odmówi użycia klucza prywatnego, który mogą czytać inni
użytkownicy (komunikat `UNPROTECTED PRIVATE KEY FILE`). Serwer zignoruje `authorized_keys`, jeśli ten plik,
katalog `~/.ssh` lub katalog domowy może zapisywać ktoś inny niż właściciel (ustawienie `StrictModes`, domyślnie włączone).
Bezpieczne wartości: katalog `~/.ssh` z prawami `700`, klucz prywatny i `authorized_keys` z prawami `600`.

:::quiz_single{id=klucz-wysylany}
question: "Co jest przesyłane do serwera podczas logowania kluczem SSH?"
options:
  - {text: "Klucz publiczny i podpis wykonany kluczem prywatnym; sam klucz prywatny zostaje na komputerze klienta", correct: true}
  - {text: "Klucz prywatny, zaszyfrowany kluczem hosta", correct: false, why: "Klucz prywatny w żadnej postaci nie opuszcza klienta. Serwerowi wystarcza podpis, który potrafi sprawdzić kluczem publicznym."}
  - {text: "Passphrase klucza", correct: false, why: "Passphrase służy tylko do odszyfrowania pliku klucza lokalnie. Serwer o nim nie wie."}
explanation: "Dlatego przejęty serwer nie pozwala atakującemu zalogować się Twoim kluczem gdzie indziej. Z hasłem jest inaczej: serwer je widzi."
:::

:::quiz_single{id=gdzie-klucz}
question: "Chcesz logować się kluczem na konto `deploy` na serwerze. Co i gdzie umieszczasz?"
options:
  - {text: "Swój klucz publiczny w `/home/deploy/.ssh/authorized_keys` na serwerze", correct: true}
  - {text: "Swój klucz prywatny w `/home/deploy/.ssh/authorized_keys` na serwerze", correct: false, why: "Klucza prywatnego nie kopiuje się na serwery. W authorized_keys są wyłącznie klucze publiczne."}
  - {text: "Swój klucz publiczny w `~/.ssh/known_hosts` na swoim laptopie", correct: false, why: "known_hosts przechowuje klucze hostów (serwerów), a nie klucze użytkowników."}
explanation: "authorized_keys: kto może wejść na to konto. known_hosts: które serwery już znam. To dwa różne kierunki weryfikacji."
:::

:::quiz_single{id=uprawnienia-klucza}
question: "Skopiowałeś klucz prywatny na nowy laptop i `ssh` wypisuje `WARNING: UNPROTECTED PRIVATE KEY FILE!`, po czym pyta o hasło. Co naprawi problem?"
options:
  - {text: "`chmod 600 ~/.ssh/id_ed25519`", correct: true}
  - {text: "`chmod 644 ~/.ssh/id_ed25519`", correct: false, why: "644 pozwala czytać plik grupie i pozostałym. To właśnie zbyt szerokie uprawnienia są powodem ostrzeżenia."}
  - {text: "Wygenerowanie nowego klucza hosta na serwerze", correct: false, why: "Problem jest po stronie klienta i dotyczy pliku klucza użytkownika."}
explanation: "ssh ignoruje klucz prywatny czytelny dla innych użytkowników, więc przechodzi do kolejnej metody, czyli hasła."
:::

## known_hosts: czy to na pewno ten serwer
Przy **pierwszym** połączeniu z nowym serwerem widzisz pytanie:

```text
The authenticity of host 'serwer (203.0.113.10)' can't be established.
ED25519 key fingerprint is SHA256:Xk3...
Are you sure you want to continue connecting (yes/no/[fingerprint])?
```

Klient nie zna jeszcze klucza tego hosta. Po odpowiedzi `yes` zapisuje go w `~/.ssh/known_hosts` i od tej pory
sprawdza przy każdym połączeniu. Ten model nazywa się **TOFU** (trust on first use): ufasz za pierwszym razem,
potem wykrywasz każdą zmianę. Odcisk (fingerprint) warto przy pierwszym połączeniu porównać z tym, co podaje
administrator albo konsola chmury.

Jeśli klucz hosta się **zmieni**, połączenie zostanie przerwane z ostrzeżeniem:

```text
@@@ WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED! @@@
```

Możliwe przyczyny: serwer został postawiony od nowa pod tym samym adresem (częste w chmurze) albo ktoś
przechwytuje połączenie (atak man-in-the-middle). Jeśli **wiesz**, że to pierwszy przypadek, usuń stary wpis:

```bash
ssh-keygen -R serwer
```

Nie wyłączaj sprawdzania na stałe (`StrictHostKeyChecking no`): tracisz wtedy ochronę przed podszyciem się pod serwer.

:::quiz_single{id=host-changed}
question: "Łączysz się z serwerem produkcyjnym, którego nikt ostatnio nie przebudowywał, i dostajesz `REMOTE HOST IDENTIFICATION HAS CHANGED`. Co robisz?"
options:
  - {text: "Przerywam i wyjaśniam przyczynę, bo może to być przechwycenie połączenia", correct: true}
  - {text: "Od razu `ssh-keygen -R serwer` i łączę się ponownie", correct: false, why: "To właściwe dopiero wtedy, gdy znasz niewinną przyczynę zmiany, np. przebudowę serwera. Tutaj takiej nie ma."}
  - {text: "Dodaję `-o StrictHostKeyChecking=no`, żeby ominąć ostrzeżenie", correct: false, why: "To wyłącza jedyny mechanizm, który chroni przed połączeniem z podstawionym serwerem."}
explanation: "Ostrzeżenie znaczy: serwer przedstawia inny klucz niż zapamiętany. Najpierw ustal, dlaczego."
:::

## Plik ~/.ssh/config
Zamiast pamiętać adresy, porty i klucze, zapisz je w `~/.ssh/config`:

```sshconfig
Host bastion
    HostName 203.0.113.10
    User dawid
    IdentityFile ~/.ssh/id_ed25519

Host app1
    HostName 10.0.2.15
    User deploy
    ProxyJump bastion

Host *
    ServerAliveInterval 60
    IdentitiesOnly yes
```

Teraz `ssh app1` wystarczy zamiast długiej komendy. Z tych samych nazw korzystają `scp`, `rsync` i `git`.

- `Host` to **alias** (albo wzorzec z gwiazdką), a `HostName` to prawdziwy adres.
- `ProxyJump bastion`: połącz się najpierw z `bastion`, a przez niego z celem. Tak wchodzi się do serwerów
  w prywatnej podsieci, które nie mają publicznego adresu. Z linii komend to samo robi `ssh -J bastion deploy@10.0.2.15`.
- `ServerAliveInterval 60`: co 60 sekund ciszy wyślij sygnał życia, żeby zapora nie zerwała bezczynnej sesji.
- `IdentitiesOnly yes`: używaj tylko kluczy wskazanych w konfiguracji, a nie wszystkich, które ma agent.

Zasada czytania pliku: dla każdej opcji wygrywa **pierwsza znaleziona wartość**. Dlatego wpisy szczegółowe
umieszcza się na górze, a ogólny blok `Host *` na samym dole.

:::quiz_single{id=config-kolejnosc}
question: "Plik config zaczyna się od bloku `Host *` z linią `User admin`, a niżej jest `Host app1` z linią `User deploy`. Jako kto połączy się `ssh app1`?"
options:
  - {text: "Jako admin, bo dla każdej opcji liczy się pierwsza pasująca wartość w pliku", correct: true}
  - {text: "Jako deploy, bo bardziej szczegółowy blok ma pierwszeństwo", correct: false, why: "ssh nie ocenia szczegółowości. Bierze pierwszą wartość opcji z bloków, które pasują, czytając plik od góry."}
  - {text: "ssh zgłosi błąd konfliktu", correct: false, why: "Powtórzone opcje nie są błędem. Późniejsze wartości są po prostu pomijane."}
explanation: "Dlatego `Host *` z ustawieniami domyślnymi umieszcza się na końcu pliku."
:::

## Agent i przechodzenie przez bastion
Klucz z passphrase wymagałby wpisywania hasła przy każdym połączeniu. **ssh-agent** to proces, który trzyma
odszyfrowane klucze w pamięci i podpisuje nimi w Twoim imieniu:

```bash
eval "$(ssh-agent -s)"       # uruchom agenta w tej sesji (często działa już w systemie)
ssh-add ~/.ssh/id_ed25519    # dodaj klucz (raz pyta o passphrase)
ssh-add -l                   # pokaż klucze w agencie
```

Agent nie wydaje kluczy prywatnych. Odpowiada tylko na prośby „podpisz to”.

Jak dostać się przez bastion do serwera w prywatnej sieci? Są dwa sposoby i warto znać różnicę:

- **ProxyJump (`-J`)**, zalecany. Twój laptop zestawia przez bastion zwykłe przekazanie ruchu TCP i wewnątrz niego
  nawiązuje **drugie, pełne połączenie SSH** z celem. Uwierzytelnianie dzieje się na laptopie. Bastion widzi tylko zaszyfrowane bajty.
- **Przekazywanie agenta (`-A`, ForwardAgent)**. Logujesz się na bastion, a tamtejsze `ssh` prosi przez połączenie
  Twojego agenta o podpisy. Ryzyko: dopóki trwa sesja, **root na bastionie może używać Twojego agenta** i logować się
  Twoimi kluczami na inne serwery. Kluczy nie ukradnie, ale skorzystać z nich może.

Czego nie robić: nie kopiuj klucza prywatnego na bastion.

:::quiz_single{id=agent-forwarding}
question: "Dlaczego `ssh -J bastion app1` jest bezpieczniejsze niż `ssh -A bastion`, a potem `ssh app1` z bastionu?"
options:
  - {text: "Przy -J uwierzytelnianie odbywa się na laptopie, a bastion tylko przekazuje zaszyfrowany ruch; przy -A administrator bastionu może w czasie sesji używać Twojego agenta", correct: true}
  - {text: "Przy -A klucz prywatny jest kopiowany na bastion", correct: false, why: "Klucz nie jest kopiowany. Ryzykiem jest dostęp do gniazda agenta, przez które można zlecać podpisy."}
  - {text: "Przy -J połączenie z bastionem nie jest szyfrowane, więc działa szybciej", correct: false, why: "Oba połączenia są szyfrowane. Połączenie z celem jest dodatkowo zaszyfrowane od laptopa do samego celu."}
explanation: "ProxyJump nie wymaga zaufania do bastionu w sprawie kluczy. Przekazywanie agenta włączaj tylko dla hostów, którym w pełni ufasz."
:::

:::true_false{id=agent-wydaje}
statement: "Program, który ma dostęp do ssh-agenta, może odczytać z niego klucz prywatny."
answer: false
why: "Agent nie udostępnia kluczy prywatnych. Wykonuje tylko operację podpisu na żądanie. To jednak wystarcza, żeby w czasie dostępu do agenta zalogować się gdzieś Twoim kluczem."
:::

## Tunele: przekazywanie portów
SSH potrafi przenosić przez swoje szyfrowane połączenie dowolny ruch TCP. To **tunelowanie** (port forwarding).

**Tunel lokalny `-L`**: otwiera port **na Twoim komputerze** i przekazuje połączenia do celu widzianego **z serwera**.

```bash
ssh -N -L 5433:db.internal:5432 bastion
```

Znaczy to: „wszystko, co przyjdzie na mój `localhost:5433`, wyślij przez `bastion` do `db.internal:5432`”.
Teraz `psql -h localhost -p 5433` łączy się z bazą, która nie jest wystawiona do internetu. Nazwa `db.internal`
jest rozwiązywana po stronie bastionu. `-N` znaczy: nie uruchamiaj zdalnej komendy, tylko trzymaj tunel.

**Tunel zdalny `-R`**: odwrotnie. Otwiera port **na serwerze** i przekazuje połączenia do celu widzianego **z Twojego komputera**.

```bash
ssh -N -R 8080:localhost:3000 serwer
```

Kto połączy się z portem 8080 na serwerze, trafi do aplikacji na Twoim laptopie na porcie 3000. Domyślnie
taki port słucha tylko na loopbacku serwera.

**Dynamiczny `-D 1080`**: lokalny serwer proxy SOCKS. Programy skonfigurowane na ten port wysyłają ruch przez serwer SSH.

Jak zapamiętać: litera mówi, **po której stronie otwiera się port nasłuchujący**. L jak local (u mnie), R jak remote (na serwerze).

:::quiz_single{id=tunel-l}
question: "Baza PostgreSQL działa na `db.internal:5432` i jest dostępna tylko z bastionu. Która komenda pozwoli połączyć się z nią z laptopa przez `localhost:5433`?"
options:
  - {text: "`ssh -N -L 5433:db.internal:5432 bastion`", correct: true}
  - {text: "`ssh -N -R 5433:db.internal:5432 bastion`", correct: false, why: "-R otworzyłby port 5433 na bastionie, a cel byłby szukany od strony laptopa, czyli odwrotnie niż trzeba."}
  - {text: "`ssh -N -L 5432:localhost:5433 bastion`", correct: false, why: "To otwiera lokalny port 5432 i kieruje go na port 5433 samego bastionu, gdzie nic nie słucha."}
explanation: "Składnia -L to: port_lokalny:host_docelowy:port_docelowy. Host docelowy jest widziany z perspektywy serwera SSH."
:::

:::match{id=tunele}
question: "Dopasuj opcję ssh do działania"
pairs:
  - {left: "-L", right: "port nasłuchuje na moim komputerze, ruch wychodzi z serwera SSH"}
  - {left: "-R", right: "port nasłuchuje na serwerze SSH, ruch wychodzi z mojego komputera"}
  - {left: "-D", right: "lokalny serwer proxy SOCKS"}
  - {left: "-J", right: "połączenie do celu przez host pośredni (bastion)"}
  - {left: "-N", right: "bez zdalnej komendy, tylko utrzymanie tuneli"}
explanation: "L i R mówią, po której stronie powstaje port nasłuchujący. Dane płyną zawsze przez szyfrowane połączenie SSH."
:::

## Serwer i diagnoza
Konfiguracja serwera jest w `/etc/ssh/sshd_config`. Trzy ustawienia, o które pytają najczęściej:

| Ustawienie | Zalecana wartość | Po co |
|---|---|---|
| `PasswordAuthentication` | `no` | tylko klucze: ataki zgadujące hasła przestają mieć sens |
| `PermitRootLogin` | `no` albo `prohibit-password` (wartość domyślna) | bez logowania na roota hasłem; pracujesz na swoim koncie i używasz `sudo` |
| `PubkeyAuthentication` | `yes` (wartość domyślna) | logowanie kluczem |

Przed przeładowaniem usługi **sprawdź składnię**: `sudo sshd -t`. Błąd w konfiguracji może odciąć Cię od
serwera, więc po zmianie nie zamykaj bieżącej sesji, dopóki w drugim oknie nie potwierdzisz, że nowe logowanie działa.

Gdy logowanie nie działa, uruchom klienta z `-v`:

```bash
ssh -v uzytkownik@serwer
```

Zobaczysz, które klucze klient proponuje (`Offering public key`), jakie metody serwer dopuszcza
(`Authentications that can continue`) i w którym miejscu proces się zatrzymuje. Typowe przyczyny
`Permission denied (publickey)`: klucz publiczny nie jest w `authorized_keys` **tego** użytkownika, złe
uprawnienia plików na serwerze, zły użytkownik albo klient proponuje inny klucz, niż myślisz.

:::quiz_multi{id=permission-denied}
question: "`ssh deploy@serwer` kończy się `Permission denied (publickey)`. Które przyczyny są możliwe?"
options:
  - {text: "Twój klucz publiczny nie jest w `authorized_keys` użytkownika deploy", correct: true}
  - {text: "Katalog `~/.ssh` użytkownika deploy na serwerze jest zapisywalny dla innych użytkowników", correct: true}
  - {text: "Klient proponuje inny klucz niż ten, który jest wpisany na serwerze", correct: true}
  - {text: "Klucz hosta serwera zmienił się od ostatniego połączenia", correct: false, why: "Wtedy połączenie zostałoby przerwane wcześniej, z ostrzeżeniem REMOTE HOST IDENTIFICATION HAS CHANGED."}
explanation: "`ssh -v` pokaże, które klucze są proponowane. Po stronie serwera przyczynę podadzą logi sshd, np. `journalctl -u ssh`."
:::

## Ćwiczenia w terminalu (na komputerze)
Potrzebujesz Linuksa z klientem i serwerem SSH. Na własnym Ubuntu zainstaluj serwer przez
`sudo apt install openssh-server`. Możesz też użyć terminala w przeglądarce z zasobów modułu. Ćwiczenia łączą
się z `localhost`, więc niczego nie zepsujesz na prawdziwych serwerach.

**a) Nowa para kluczy tylko do ćwiczeń (bez passphrase):**
```bash
ssh-keygen -t ed25519 -f ~/.ssh/cw_ed25519 -N "" -C "cwiczenie"
```
```bash
ls -l ~/.ssh/cw_ed25519 ~/.ssh/cw_ed25519.pub
```
Plik prywatny ma prawa `-rw-------` (600), a publiczny `-rw-r--r--`.

**b) Odcisk klucza:**
```bash
ssh-keygen -l -f ~/.ssh/cw_ed25519.pub
```
Wypisze długość klucza (256), odcisk `SHA256:...`, komentarz i typ `(ED25519)`.

**c) Autoryzacja klucza na własnym koncie i logowanie:**
```bash
cat ~/.ssh/cw_ed25519.pub >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys
```
```bash
ssh -i ~/.ssh/cw_ed25519 localhost hostname
```
Przy pierwszym połączeniu potwierdź klucz hosta (`yes`). Komenda wypisze nazwę maszyny bez pytania o hasło.

**d) Wpis w config:**
```bash
cat >> ~/.ssh/config <<'EOF'

Host cw
    HostName localhost
    IdentityFile ~/.ssh/cw_ed25519
    IdentitiesOnly yes
EOF
```
```bash
ssh cw hostname
```
```bash
ssh -G cw | grep -E '^(hostname|identityfile|identitiesonly) '
```
`ssh -G` wypisuje ostateczną konfigurację dla aliasu bez łączenia się. Zobaczysz `hostname localhost` i ścieżkę klucza.

**e) Co się dzieje przy logowaniu:**
```bash
ssh -v cw true 2>&1 | grep -E 'Offering public key|Authenticated to|Server host key'
```
Linie pokazują klucz hosta serwera, klucz zaproponowany przez klienta i udane uwierzytelnienie metodą `publickey`.

**f) Zbyt szerokie uprawnienia klucza:**
```bash
chmod 644 ~/.ssh/cw_ed25519; ssh cw hostname
```
Zobaczysz `UNPROTECTED PRIVATE KEY FILE`, a klucz zostanie pominięty: `ssh` zapyta o hasło albo odmówi dostępu (przerwij przez Ctrl+C). Napraw:
```bash
chmod 600 ~/.ssh/cw_ed25519
```

**g) Agent:**
```bash
eval "$(ssh-agent -s)"
```
```bash
ssh-add ~/.ssh/cw_ed25519 && ssh-add -l
```
Lista zawiera jeden klucz z komentarzem `cwiczenie`.

**h) Tunel lokalny.** Uruchom serwer HTTP dostępny tylko na loopbacku i tunel do niego:
```bash
python3 -m http.server 8090 --bind 127.0.0.1 > /dev/null 2>&1 &
```
```bash
ssh -f -N -L 9000:127.0.0.1:8090 cw
```
```bash
curl -sI http://127.0.0.1:9000 | head -1
```
```bash
ss -tlnp | grep -E ':(8090|9000) '
```
`curl` na port 9000 dostaje odpowiedź `200` od serwera z portu 8090. W `ss` port 9000 należy do procesu `ssh`.

**i) Sprzątanie:**
```bash
pkill -f 'ssh -f -N -L 9000'; kill %1
```
```bash
sed -i '/ cwiczenie$/d' ~/.ssh/authorized_keys; rm ~/.ssh/cw_ed25519 ~/.ssh/cw_ed25519.pub
```
Wpis `Host cw` usuń z `~/.ssh/config` w edytorze.

## Sprawdź się

:::match{id=pliki-ssh}
question: "Dopasuj plik do zawartości"
pairs:
  - {left: "~/.ssh/id_ed25519", right: "mój klucz prywatny"}
  - {left: "~/.ssh/authorized_keys (na serwerze)", right: "klucze publiczne osób, które mogą logować się na to konto"}
  - {left: "~/.ssh/known_hosts", right: "zapamiętane klucze hostów, z którymi się łączyłem"}
  - {left: "~/.ssh/config", right: "aliasy i opcje połączeń klienta"}
  - {left: "/etc/ssh/sshd_config", right: "konfiguracja serwera SSH"}
explanation: "authorized_keys działa po stronie serwera, a known_hosts i config po stronie klienta."
:::

:::cloze{id=keygen}
text: "Nową parę kluczy typu Ed25519 z komentarzem tworzy komenda: ssh-keygen {{c1::-t}} ed25519 {{c2::-C}} \"dawid@laptop\""
explanation: "-t wybiera typ klucza, a -C ustawia komentarz zapisywany na końcu klucza publicznego."
:::

:::quiz_single{id=tofu}
question: "Co zapisuje klient SSH po odpowiedzi `yes` na pytanie o autentyczność hosta przy pierwszym połączeniu?"
options:
  - {text: "Klucz publiczny hosta w `~/.ssh/known_hosts`, żeby wykryć jego zmianę przy kolejnych połączeniach", correct: true}
  - {text: "Swój klucz publiczny w `authorized_keys` na serwerze", correct: false, why: "Do tego służy `ssh-copy-id` albo ręczne dopisanie. Pytanie o autentyczność dotyczy tożsamości serwera."}
  - {text: "Hasło użytkownika, żeby nie pytać o nie ponownie", correct: false, why: "SSH nie zapisuje haseł."}
explanation: "To model TOFU: zaufanie przy pierwszym użyciu, a potem wykrywanie każdej zmiany klucza hosta."
:::

:::flashcard{id=jump-vs-agent}
front: "ProxyJump (-J) czy przekazywanie agenta (-A): co wybrać i dlaczego?"
back: "ProxyJump. Bastion tylko przekazuje zaszyfrowany ruch, a uwierzytelnianie do celu odbywa się na Twoim komputerze. Przy -A root na bastionie może w czasie sesji używać Twojego agenta do logowania się na inne serwery."
:::
