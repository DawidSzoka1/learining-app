---
id: d05-kubernetes-podstawy.l02
title: "ConfigMap i Secret, sondy, zasoby i rolling update"
estimated_minutes: 45
objectives:
  - "Przekazuję konfigurację przez ConfigMap i Secret i wiem, że base64 to nie szyfrowanie"
  - "Odróżniam liveness, readiness i startup probe oraz skutki ich porażki"
  - "Rozumiem requests i limits: planowanie, dławienie CPU, OOMKilled i klasy QoS"
  - "Przeprowadzam rolling update i rollback oraz diagnozuję typowe stany Podów"
sources:
  - title: "Kubernetes Docs: ConfigMaps"
    url: "https://kubernetes.io/docs/concepts/configuration/configmap/"
    kind: docs
  - title: "Kubernetes Docs: Secrets"
    url: "https://kubernetes.io/docs/concepts/configuration/secret/"
    kind: docs
  - title: "Kubernetes Docs: Liveness, Readiness, and Startup Probes"
    url: "https://kubernetes.io/docs/concepts/workloads/pods/probes/"
    kind: docs
  - title: "Kubernetes Docs: Resource Management for Pods and Containers"
    url: "https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/"
    kind: docs
  - title: "Kubernetes Docs: Pod Lifecycle"
    url: "https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/"
    kind: docs
---
## ConfigMap i Secret
Obraz ma być ten sam na każdym środowisku, a różnić się konfiguracją. W Kubernetesie służą do tego dwa obiekty:

- **ConfigMap**: niejawne ustawienia (tryb, adresy, cały plik konfiguracyjny).
- **Secret**: hasła, tokeny, klucze.

Pod może je dostać na dwa sposoby i to ma znaczenie:

| Sposób | Po zmianie ConfigMap/Secret |
|---|---|
| jako zmienne środowiskowe (`env` z `valueFrom`) | **nic się nie zmienia**, trzeba zrestartować Pody |
| jako pliki z wolumenu (`volumes` + `volumeMounts`) | pliki aktualizują się same, z opóźnieniem rzędu minuty |

Wyjątek: plik zamontowany przez `subPath` nie dostaje aktualizacji.

Najważniejsza pułapka: wartości w Secret są zapisane w **base64**, a to tylko kodowanie, nie szyfrowanie. Domyślnie
Secrety leżą w etcd **niezaszyfrowane**. Bezpieczeństwo zapewniają: szyfrowanie etcd (encryption at rest),
uprawnienia RBAC (kto może czytać Secrety) i często zewnętrzny menedżer sekretów. Pole `stringData` pozwala wpisać
wartość jawnym tekstem; Kubernetes sam ją zakoduje.

:::true_false{id=base64}
statement: "Wartość w Secret zapisana jako base64 jest zaszyfrowana i nie da się jej odczytać bez klucza."
answer: false
why: "base64 to odwracalne kodowanie: `echo dGFqbmUxMjM= | base64 -d` wypisuje `tajne123`. Kto może czytać Secret w API, zna wartość."
:::

:::quiz_single{id=configmap-env}
question: "Aplikacja czyta TRYB ze zmiennej środowiskowej ustawionej z ConfigMap. Zmieniasz wartość w ConfigMap. Kiedy aplikacja zobaczy nową wartość?"
options:
  - {text: "Dopiero po restarcie Podów, np. `kubectl rollout restart deployment web`", correct: true}
  - {text: "Po około minucie, gdy kubelet zsynchronizuje zmiany", correct: false, why: "Tak dzieje się z plikami z wolumenu. Zmienne środowiskowe są ustawiane tylko przy starcie kontenera."}
  - {text: "Natychmiast, bo ConfigMap jest czytana przy każdym odwołaniu do zmiennej", correct: false, why: "Środowisko procesu jest ustalane raz, przy uruchomieniu; system nie podmienia go w trakcie."}
explanation: "Częsta przyczyna zdziwienia na produkcji: zmiana konfiguracji „nie działa”, bo nikt nie zrestartował Podów."
:::

## Sondy: liveness, readiness, startup
Kubelet sprawdza kontenery **sondami** (probes): zapytaniem HTTP (`httpGet`), połączeniem TCP, gRPC albo komendą
(`exec`). Są trzy rodzaje i każdy ma inny skutek porażki:

- **readinessProbe**: czy kontener jest gotowy na ruch. Porażka **wyłącza Pod z Service** (znika z EndpointSlice),
  ale kontenera **nie restartuje**. Typowo: aplikacja się rozgrzewa albo chwilowo jest przeciążona.
- **livenessProbe**: czy kontener żyje. Po porażkach kubelet **restartuje kontener**. Typowo: zakleszczenie.
- **startupProbe**: dla wolno startujących aplikacji. Dopóki się nie powiedzie, pozostałe sondy nie ruszają.

Domyślne wartości: `periodSeconds` 10, `timeoutSeconds` 1, `failureThreshold` 3, `successThreshold` 1,
`initialDelaySeconds` 0.

Klasyczny błąd: liveness, która sprawdza bazę danych. Gdy baza ma chwilową awarię, kubelet restartuje **wszystkie**
Pody aplikacji, choć restart niczego nie naprawi. Liveness ma sprawdzać tylko sam proces; zależności to sprawa
readiness albo samej aplikacji.

:::match{id=sondy}
question: "Dopasuj sondę do skutku jej porażki"
pairs:
  - {left: "readinessProbe", right: "Pod przestaje dostawać ruch z Service, kontener działa dalej"}
  - {left: "livenessProbe", right: "kubelet restartuje kontener"}
  - {left: "startupProbe", right: "dopóki się nie powiedzie, liveness i readiness nie są wykonywane"}
explanation: "Przy domyślnych ustawieniach liveness potrzebuje 3 porażek co 10 s, czyli około 30 s, zanim nastąpi restart."
:::

:::quiz_single{id=liveness-baza}
question: "Liveness probe aplikacji odpytuje /health, który sprawdza połączenie z bazą. Baza jest niedostępna przez 2 minuty. Co się stanie?"
options:
  - {text: "Kubelet będzie restartował kontenery wszystkich Podów aplikacji, choć restart nie pomoże", correct: true}
  - {text: "Pody zostaną tylko wyłączone z ruchu, bez restartów", correct: false, why: "Tak działa readiness. Porażka liveness oznacza restart kontenera."}
  - {text: "Nic, bo sondy sprawdzają tylko, czy port jest otwarty", correct: false, why: "httpGet sprawdza kod odpowiedzi HTTP; 5xx z /health to porażka sondy."}
explanation: "Restarty dokładają obciążenia w chwili awarii i mogą wywołać kaskadę. Rozdziel endpointy: /livez tylko dla procesu, /readyz może uwzględniać zależności."
:::

## Requests i limits
Każdy kontener może mieć `resources`:

```yaml
resources:
  requests:
    cpu: 100m
    memory: 128Mi
  limits:
    memory: 256Mi
```

- **requests** to ile zasobów kontener ma zarezerwowane. Na ich podstawie **scheduler** wybiera węzeł: Pod trafi
  tylko tam, gdzie suma requestów się zmieści. Za duży request daje Pod w stanie `Pending`.
- **limits** to górna granica, egzekwowana przez cgroups (jak w module o Dockerze):
  - przekroczenie **CPU** powoduje **dławienie** (throttling): proces działa wolniej, ale żyje;
  - przekroczenie **pamięci** kończy się zabiciem przez OOM killer: status `OOMKilled`, kod wyjścia 137.
- Jednostki: `100m` CPU to 0,1 rdzenia. `128Mi` to mebibajty. Uwaga na wielkość liter: `400m` przy pamięci
  oznacza 0,4 bajta, a nie 400 MiB.
- Gdy podasz tylko limit, request przyjmuje tę samą wartość.

Z requests i limits wynika **klasa QoS** Poda. `Guaranteed`: każdy kontener ma request równy limitowi dla CPU
i pamięci. `Burstable`: coś jest ustawione, ale nie spełnia warunków Guaranteed. `BestEffort`: nic nie ustawiono.
Gdy na węźle brakuje pamięci, kubelet najpierw usuwa Pody BestEffort, potem Burstable, na końcu Guaranteed.

:::quiz_single{id=cpu-vs-mem}
question: "Kontener przekracza limit CPU, a inny kontener limit pamięci. Co dzieje się z każdym z nich?"
options:
  - {text: "Pierwszy jest dławiony i działa wolniej; drugi może zostać zabity (OOMKilled) i zrestartowany", correct: true}
  - {text: "Obaj zostają zabici i zrestartowani", correct: false, why: "CPU jest zasobem, który da się ograniczyć bez zabijania procesu; jądro po prostu daje mu mniej czasu procesora."}
  - {text: "Obaj są dławieni", correct: false, why: "Pamięci nie da się „dławić” jak CPU; po przekroczeniu limitu jądro zabija proces."}
explanation: "Na rozmowach SRE często pada pytanie o wzrost opóźnień bez błędów: jedną z przyczyn jest dławienie CPU przez limit."
:::

:::quiz_single{id=qos}
question: "Pod ma jeden kontener z requests cpu 500m i memory 256Mi oraz limits cpu 500m i memory 256Mi. Jaką ma klasę QoS?"
options:
  - {text: "Guaranteed", correct: true}
  - {text: "Burstable", correct: false, why: "Burstable byłby, gdyby request był różny od limitu albo brakowało któregoś z nich."}
  - {text: "BestEffort", correct: false, why: "BestEffort oznacza brak jakichkolwiek requestów i limitów CPU oraz pamięci."}
explanation: "Guaranteed wymaga, żeby każdy kontener miał request równy limitowi zarówno dla CPU, jak i pamięci."
:::

## Rolling update i rollback
Zmiana szablonu Poda w Deploymencie (np. obrazu) uruchamia **rolling update**: nowy ReplicaSet rośnie, stary maleje.
Tempo ustalają dwa pola `spec.strategy.rollingUpdate`:

- `maxSurge`: ile Podów **ponad** `replicas` może istnieć w trakcie (domyślnie 25%, zaokrąglane w górę);
- `maxUnavailable`: ile Podów może być **niedostępnych** (domyślnie 25%, zaokrąglane w dół).

Przy `replicas: 4` i domyślnych wartościach w trakcie aktualizacji jest najwyżej 5 Podów, a co najmniej 3 gotowe.
Ustawienie `maxUnavailable: 0` i `maxSurge: 1` oznacza: najpierw nowy Pod musi być gotowy (readiness), dopiero
potem znika stary. Bez readiness probe „gotowy” znaczy tylko „kontener wystartował”, więc rolling update może
przepuścić niedziałającą wersję.

Komendy:

- `kubectl rollout status deployment/web`: czeka na koniec wdrożenia;
- `kubectl rollout history deployment/web`: lista rewizji (domyślnie przechowywanych jest 10 starych ReplicaSetów);
- `kubectl rollout undo deployment/web`: powrót do poprzedniej rewizji.

Alternatywą jest strategia `Recreate`: najpierw usuwa wszystkie stare Pody, potem tworzy nowe, czyli z przerwą.

:::quiz_single{id=surge}
question: "Deployment ma replicas: 4 i domyślną strategię. Ile Podów może istnieć jednocześnie w trakcie rolling update?"
options:
  - {text: "Najwyżej 5", correct: true}
  - {text: "Najwyżej 8", correct: false, why: "Tak byłoby, gdyby nowy ReplicaSet startował w całości przed usuwaniem starego; maxSurge 25% z 4 to 1."}
  - {text: "Dokładnie 4", correct: false, why: "Domyślny maxSurge 25% pozwala na jeden dodatkowy Pod ponad replicas."}
explanation: "25% z 4 to 1. maxSurge zaokrągla w górę, maxUnavailable w dół, więc tu: najwyżej 5 Podów, co najmniej 3 dostępne."
:::

## Diagnoza: stany Podów i komendy
| Stan | Typowa przyczyna | Pierwsza komenda |
|---|---|---|
| `Pending` | brak węzła z wolnymi zasobami (requests) | `kubectl describe pod`, sekcja Events |
| `ErrImagePull`, `ImagePullBackOff` | literówka w tagu, brak dostępu do rejestru | `kubectl describe pod` |
| `CrashLoopBackOff` | proces kończy się zaraz po starcie | `kubectl logs <pod> --previous` |
| `OOMKilled` | przekroczony limit pamięci | `kubectl describe pod` (Last State) |
| `Running`, ale `READY 0/1` | readiness probe nie przechodzi | `kubectl describe pod`, potem logi |

`CrashLoopBackOff` to nie przyczyna, tylko objaw: kubelet restartuje kontener z rosnącym opóźnieniem 10 s, 20 s,
40 s i tak dalej, aż do 5 minut. Po 10 minutach bezawaryjnej pracy licznik się zeruje. `--previous` pokazuje logi
**poprzedniego**, martwego kontenera, bo bieżący jeszcze nic nie zdążył wypisać.

:::find_bug{id=bug-pamiec}
question: "Pod z tym fragmentem jest zabijany z powodu pamięci zaraz po starcie, choć aplikacja potrzebuje około 300 MiB. Która linia jest błędna?"
language: yaml
code: |
  resources:
    requests:
      cpu: 250m
      memory: 300Mi
    limits:
      cpu: "1"
      memory: 400m
bug_lines: [7]
fix: "memory: 400Mi"
why: "Przy pamięci małe m to mili, czyli 400m to 0,4 bajta, a nie 400 MiB. Jednostka pamięci to Mi albo M; małe m ma sens tylko przy CPU."
:::

## Ćwiczenia w terminalu: konfiguracja i sondy
Kontynuujesz na klastrze `lab` z lekcji 1. Zapisz jako `config.yaml`:
```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: strona
data:
  TRYB: produkcja
  index.html: |
    <h1>Wersja z ConfigMap</h1>
---
apiVersion: v1
kind: Secret
metadata:
  name: api-klucz
type: Opaque
stringData:
  KLUCZ: tajne123
```
W `deployment.yaml` dodaj do kontenera `nginx`:
```yaml
          env:
            - name: TRYB
              valueFrom:
                configMapKeyRef: {name: strona, key: TRYB}
            - name: KLUCZ
              valueFrom:
                secretKeyRef: {name: api-klucz, key: KLUCZ}
          volumeMounts:
            - {name: html, mountPath: /usr/share/nginx/html}
          readinessProbe:
            httpGet: {path: /, port: 80}
            periodSeconds: 5
          resources:
            requests: {cpu: 50m, memory: 64Mi}
            limits: {memory: 128Mi}
```
a na poziomie `spec` szablonu (obok `containers`):
```yaml
      volumes:
        - name: html
          configMap: {name: strona}
```
**a) Wdrożenie:**
```bash
kubectl apply -f config.yaml -f deployment.yaml && kubectl rollout status deployment/web
```
Na końcu: `deployment "web" successfully rolled out`.
```bash
kubectl exec deploy/web -- printenv TRYB KLUCZ
```
Wypisze `produkcja` i `tajne123`.
```bash
kubectl get secret api-klucz -o jsonpath='{.data.KLUCZ}' | base64 -d
```
Wypisze `tajne123`: każdy z prawem odczytu Secretów zna wartość.

**b) Plik z ConfigMap:** uruchom `kubectl port-forward svc/web 8080:80` i w drugim terminalu `curl localhost:8080`;
zobaczysz `<h1>Wersja z ConfigMap</h1>`. Zmień w `config.yaml` treść nagłówka i wartość `TRYB`, zrób
`kubectl apply -f config.yaml`. Po chwili (może to potrwać około minuty) `curl` pokaże nowy nagłówek, ale `printenv TRYB` dalej starą
wartość. Dopiero `kubectl rollout restart deployment/web` zmienia zmienną.

## Ćwiczenia w terminalu: wdrożenia i awarie
**a) Rolling update i historia:**
```bash
kubectl set image deployment/web nginx=nginx:1.30 && kubectl rollout status deployment/web
```
```bash
kubectl rollout history deployment/web
```
Lista kilku rewizji (po jednej na każdą zmianę szablonu, w tym restart).

**b) Zły obraz i rollback:**
```bash
kubectl set image deployment/web nginx=nginx:1.299
```
```bash
kubectl get pods -l app=web
```
Nowy Pod ma `ErrImagePull` albo `ImagePullBackOff`, a stare dalej są `Running`: domyślny maxUnavailable 25%
z 3 replik to 0 (zaokrąglenie w dół), więc żaden działający Pod nie został usunięty.
```bash
kubectl rollout undo deployment/web && kubectl rollout status deployment/web
```
Deployment wraca do `nginx:1.30`.

**c) CrashLoopBackOff:**
```bash
kubectl run crash --image=busybox:1.37 -- sh -c "echo start; exit 1"
```
Po minucie `kubectl get pod crash` pokazuje `CrashLoopBackOff` i rosnącą kolumnę `RESTARTS`.
```bash
kubectl logs crash --previous
```
Wypisze `start`. Posprzątaj: `kubectl delete pod crash`.

**d) Pending:** `kubectl run duzy --image=nginx:1.30 --overrides='{"spec":{"containers":[{"name":"duzy","image":"nginx:1.30","resources":{"requests":{"cpu":"100"}}}]}}'`,
potem `kubectl describe pod duzy`: w Events jest `FailedScheduling` z `Insufficient cpu`. Usuń Pod, a na koniec
cały klaster: `kind delete cluster --name lab`.

## Sprawdź się

:::quiz_single{id=pending}
question: "Nowy Pod od 10 minut jest w stanie Pending. Gdzie najpierw szukać przyczyny?"
options:
  - {text: "W sekcji Events w `kubectl describe pod`, np. FailedScheduling z Insufficient cpu albo memory", correct: true}
  - {text: "W `kubectl logs`, bo aplikacja pewnie zgłasza błąd", correct: false, why: "Pod w Pending nie ma jeszcze uruchomionego kontenera, więc nie ma też logów aplikacji."}
  - {text: "W logach kubeleta na losowym węźle", correct: false, why: "Pending zwykle oznacza, że Pod nie został jeszcze przypisany do żadnego węzła; decyzję opisuje event schedulera."}
explanation: "Pending to problem planowania: za duże requests, brak pasującego węzła albo niespełniony warunek (np. wolumen)."
:::

:::cloze{id=previous}
text: "Logi poprzedniej, zakończonej instancji kontenera w Podzie w stanie CrashLoopBackOff pokazuje kubectl logs z flagą {{c1::--previous}}."
accept:
  c1: ["--previous", "-p", "previous"]
explanation: "Bieżąca instancja dopiero wystartowała albo czeka na restart, więc często nie ma jeszcze żadnych logów."
:::

:::flashcard{id=fiszka-sondy}
front: "Liveness, readiness, startup: czym się różnią?"
back: "Readiness: porażka wyłącza Pod z Service, bez restartu. Liveness: porażka (domyślnie 3 razy co 10 s) restartuje kontener. Startup: wstrzymuje pozostałe sondy do udanego startu wolnej aplikacji. Liveness nie powinna sprawdzać zależności, np. bazy."
:::

:::flashcard{id=fiszka-zasoby}
front: "Requests a limits w Kubernetesie"
back: "Requests: rezerwacja, na jej podstawie scheduler wybiera węzeł (za duża: Pending). Limits: granica w cgroups; CPU ponad limit jest dławione, pamięć ponad limit kończy się OOMKilled (kod 137). QoS: Guaranteed (request = limit), Burstable, BestEffort (nic); przy braku pamięci na węźle najpierw usuwane są Pody BestEffort, potem Burstable, na końcu Guaranteed."
:::
