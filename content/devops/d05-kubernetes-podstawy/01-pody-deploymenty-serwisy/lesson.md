---
id: d05-kubernetes-podstawy.l01
title: "Architektura, Pod, Deployment i Service"
estimated_minutes: 45
objectives:
  - "Rozumiem model deklaratywny: stan docelowy w API i pętle kontrolerów, które go doganiają"
  - "Znam komponenty klastra: API server, etcd, scheduler, controller manager, kubelet"
  - "Wiem, czym jest Pod i dlaczego tworzy się Deployment, a nie pojedyncze Pody"
  - "Umiem wystawić Pody przez Service i odwołać się do niego po nazwie DNS"
sources:
  - title: "Kubernetes Docs: Kubernetes Components"
    url: "https://kubernetes.io/docs/concepts/overview/components/"
    kind: docs
  - title: "Kubernetes Docs: Pods"
    url: "https://kubernetes.io/docs/concepts/workloads/pods/"
    kind: docs
  - title: "Kubernetes Docs: Deployments"
    url: "https://kubernetes.io/docs/concepts/workloads/controllers/deployment/"
    kind: docs
  - title: "Kubernetes Docs: Service"
    url: "https://kubernetes.io/docs/concepts/services-networking/service/"
    kind: docs
---
## Stan docelowy i pętla kontrolera
Docker Compose uruchamia kontenery na **jednej** maszynie. Kubernetes (w skrócie K8s) robi to na **klastrze**
wielu maszyn i, co ważniejsze, **pilnuje**, żeby stan się utrzymywał: gdy maszyna padnie, jej kontenery
wstają gdzie indziej.

Podstawowa idea jest **deklaratywna**. Nie mówisz „uruchom trzy kontenery”, tylko zapisujesz w API obiekt
„mają działać trzy repliki tego obrazu”. Potem działają **kontrolery** (controllers): każdy w pętli porównuje
stan docelowy (spec) z rzeczywistym (status) i wykonuje kroki, które zmniejszają różnicę. Ta pętla nazywa się
pętlą uzgadniania (reconciliation loop).

Skutek: nie naprawiasz klastra ręcznie. Gdy Pod zniknie, kontroler zauważy, że jest 2 zamiast 3, i utworzy
nowy. Dlatego w Kubernetesie zmieniasz plik YAML i robisz `kubectl apply`, a nie wydajesz serię poleceń.

:::quiz_single{id=deklaratywnie}
question: "Deployment ma replicas: 3. Ktoś ręcznie usuwa jeden z Podów. Co się stanie?"
options:
  - {text: "Kontroler zauważy różnicę między stanem docelowym a rzeczywistym i utworzy nowy Pod", correct: true}
  - {text: "Zostaną 2 Pody, dopóki ktoś nie uruchomi `kubectl apply` ponownie", correct: false, why: "Stan docelowy jest zapisany w API; kontroler sam go przywraca bez ponownego apply."}
  - {text: "Usunięcie się nie uda, bo Pody Deploymentu są chronione", correct: false, why: "Usunięcie Poda jest dozwolone i często używane jako szybki restart; po prostu powstanie nowy."}
explanation: "To najważniejsza właściwość Kubernetesa: samonaprawianie wynika z pętli kontrolerów, a nie z jednorazowego polecenia."
:::

## Architektura klastra
Klaster ma **warstwę sterowania** (control plane) i **węzły robocze** (nodes).

Warstwa sterowania:

- **kube-apiserver**: jedyne wejście do klastra. `kubectl`, kontrolery i węzły rozmawiają tylko z nim.
- **etcd**: rozproszona baza klucz-wartość, w której API server zapisuje cały stan klastra.
- **kube-scheduler**: wybiera węzeł dla każdego nowego Poda (patrzy m.in. na wolne zasoby).
- **kube-controller-manager**: uruchamia wbudowane kontrolery (np. Deploymentów i ReplicaSetów).

Na każdym węźle:

- **kubelet**: agent, który dostaje od API listę Podów dla swojego węzła i uruchamia je przez **container
  runtime** (np. containerd). Wykonuje też sondy zdrowia.
- **kube-proxy** (opcjonalny): programuje reguły sieciowe, dzięki którym działa adres Service. Niektóre wtyczki
  sieciowe przejmują jego rolę.

:::match{id=komponenty}
question: "Dopasuj komponent do zadania"
pairs:
  - {left: "kube-apiserver", right: "przyjmuje i weryfikuje wszystkie zapytania do klastra"}
  - {left: "etcd", right: "przechowuje stan klastra"}
  - {left: "kube-scheduler", right: "przydziela nowy Pod do węzła"}
  - {left: "kubelet", right: "uruchamia kontenery Podów na swoim węźle"}
  - {left: "kube-controller-manager", right: "uruchamia pętle kontrolerów, np. ReplicaSet"}
explanation: "Typowe pytanie: co się dzieje po `kubectl apply`? API server zapisuje obiekt w etcd, kontroler tworzy Pody, scheduler przypisuje je do węzłów, kubelet je uruchamia."
:::

## Pod: najmniejsza jednostka
**Pod** to grupa jednego lub kilku kontenerów, które zawsze działają razem na jednym węźle. Kontenery w Podzie
dzielą **przestrzeń nazw sieci** (jeden adres IP, mogą rozmawiać przez `localhost`) i mogą dzielić wolumeny.
Najczęściej Pod ma jeden kontener aplikacji; dodatkowe to pomocnicy, np. zbieracz logów (sidecar).

Pody są **efemeryczne** (ulotne): po usunięciu nie wracają, a nowy Pod ma nową nazwę i nowy adres IP. Dlatego:

- nie tworzy się pojedynczych Podów ręcznie, tylko obiekt, który nimi zarządza (Deployment);
- nie łączy się z Podem po jego IP, tylko przez Service.

Każdy obiekt ma **etykiety** (labels), czyli pary klucz-wartość, np. `app: web`. **Selektor** (selector) wybiera
obiekty po etykietach. Na etykietach i selektorach opiera się całe łączenie obiektów w Kubernetesie.

:::true_false{id=pod-ip}
statement: "Gdy Pod zostanie zastąpiony nowym, nowy Pod ma ten sam adres IP, więc inne aplikacje mogą łączyć się z nim po IP."
answer: false
why: "Nowy Pod dostaje nową nazwę i zwykle nowy adres IP. Stały adres i nazwę DNS daje Service."
:::

## Deployment i ReplicaSet
**Deployment** opisuje aplikację bezstanową: obraz, liczbę replik i strategię aktualizacji.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  replicas: 3
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
        - name: nginx
          image: nginx:1.29
          ports:
            - containerPort: 80
```

- `apiVersion: apps/v1` i `kind` mówią, jakiego typu jest obiekt. Service, ConfigMap i Pod są w `v1`.
- `template` to szablon Poda. `selector.matchLabels` musi pasować do etykiet szablonu.
- Deployment nie tworzy Podów sam. Tworzy **ReplicaSet**, który pilnuje liczby Podów. Przy zmianie szablonu
  (np. obrazu) powstaje nowy ReplicaSet, a stary jest stopniowo zmniejszany. Tak działa rolling update.

Nazwy pokazują tę hierarchię: Deployment `web`, ReplicaSet `web-<hash szablonu>`, Pod `web-<hash>-<losowy sufiks>`.

:::quiz_single{id=selector-label}
question: "W działającym Deploymencie zmieniasz etykietę jednego Poda z app=web na app=debug. Co zrobi ReplicaSet?"
options:
  - {text: "Przestanie uznawać ten Pod za swój i utworzy nowy, żeby znowu mieć 3 pasujące Pody", correct: true}
  - {text: "Przywróci etykietę app=web", correct: false, why: "Kontroler nie poprawia etykiet; liczy tylko Pody, które pasują do selektora."}
  - {text: "Nic, bo Pod nadal ma tę samą nazwę", correct: false, why: "Przynależność wynika z etykiet i selektora, a nie z nazwy Poda."}
explanation: "Tak odłącza się Pod do debugowania: przestaje dostawać ruch z Service i nie jest liczony do replik, ale dalej działa."
:::

## Service: stały adres dla zmiennych Podów
**Service** daje grupie Podów stały adres IP i nazwę DNS oraz rozkłada ruch między nimi:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: web
spec:
  selector:
    app: web
  ports:
    - port: 80
      targetPort: 80
```

- `selector` wybiera Pody po etykietach. Lista ich adresów jest w obiektach **EndpointSlice** i aktualizuje się
  sama, gdy Pody wstają i znikają.
- `port` to port Service, a `targetPort` to port kontenera.
- Nazwa DNS: w tej samej przestrzeni nazw (namespace) wystarczy `web`; pełna nazwa to
  `web.<namespace>.svc.cluster.local`.

Typy Service:

| Typ | Dostęp |
|---|---|
| `ClusterIP` (domyślny) | tylko z wnętrza klastra |
| `NodePort` | dodatkowo port na każdym węźle, domyślnie z zakresu 30000–32767 |
| `LoadBalancer` | dodatkowo zewnętrzny load balancer od dostawcy chmury |

Do ruchu HTTP z zewnątrz z regułami po domenach i ścieżkach służy Ingress, a nowszy zalecany standard to
**Gateway API**; API Ingress jest zamrożone.

:::quiz_single{id=dns-service}
question: "Pod w namespace shop chce połączyć się z Service o nazwie api w namespace payments. Jakiej nazwy użyć?"
options:
  - {text: "api.payments (albo pełnej api.payments.svc.cluster.local)", correct: true}
  - {text: "api", correct: false, why: "Krótka nazwa działa tylko w tym samym namespace; w shop nazwa api wskazywałaby Service w shop."}
  - {text: "Adresu IP Poda z api, bo DNS nie działa między namespace'ami", correct: false, why: "DNS klastra działa między namespace'ami; trzeba tylko dopisać nazwę namespace'u."}
explanation: "Plik resolv.conf w Podzie ma domeny wyszukiwania `<namespace>.svc.cluster.local`, `svc.cluster.local` i `cluster.local`, więc `api.payments` się rozwinie."
:::

## Ćwiczenia w terminalu: klaster i Deployment
Potrzebujesz Dockera, `kubectl` i `kind` (instalacja: link Quick Start w materiałach modułu). Klaster kind to
kontener Dockera udający węzeł.

**a) Klaster:**
```bash
kind create cluster --name lab
```
Na końcu zobaczysz `Set kubectl context to "kind-lab"`.
```bash
kubectl get nodes
```
Jeden węzeł `lab-control-plane` ze statusem `Ready` (może potrzebować kilkunastu sekund).
```bash
kubectl get pods -n kube-system
```
Zobaczysz Pody warstwy sterowania: `etcd-lab-control-plane`, `kube-apiserver-...`, `kube-scheduler-...`,
`kube-controller-manager-...`, a także `coredns-...` (DNS klastra) i `kube-proxy-...`.

**b) Deployment:** zapisz manifest z kroku o Deploymencie jako `deployment.yaml`.
```bash
kubectl apply -f deployment.yaml
```
Wypisze `deployment.apps/web created`.
```bash
kubectl get deploy,rs,pods -l app=web
```
Deployment `web` z `READY 3/3`, jeden ReplicaSet `web-<hash>` i trzy Pody `web-<hash>-<sufiks>`. Gdy Pody mają
`ContainerCreating`, obraz się pobiera; odczekaj chwilę.

**c) Samonaprawianie:** skopiuj nazwę jednego Poda i usuń go:
```bash
kubectl delete pod <nazwa-poda>
```
```bash
kubectl get pods -l app=web
```
Znowu trzy Pody; jeden ma nową nazwę i `AGE` rzędu kilku sekund.

**d) Skalowanie:**
```bash
kubectl scale deployment web --replicas=5 && kubectl get pods -l app=web
```
Pięć Podów. W praktyce zmieniłbyś `replicas` w pliku i zrobił `kubectl apply`, żeby plik był źródłem prawdy.

## Ćwiczenia w terminalu: Service i DNS
**a) Service:** zapisz manifest z kroku o Service jako `service.yaml`.
```bash
kubectl apply -f service.yaml && kubectl get svc web
```
Typ `ClusterIP`, adres z puli usług klastra i port `80/TCP`.
```bash
kubectl get endpointslices -l kubernetes.io/service-name=web
```
W kolumnie ENDPOINTS są adresy IP Podów `app=web`.

**b) DNS z wnętrza klastra:**
```bash
kubectl run tmp --rm -it --image=busybox:1.37 --restart=Never -- wget -qO- http://web
```
Wypisze HTML strony powitalnej nginx z tekstem `Welcome to nginx!`. Pod `tmp` sam się usunie.

**c) Dostęp z Twojego komputera:**
```bash
kubectl port-forward svc/web 8080:80
```
W drugim terminalu `curl -I localhost:8080` pokaże nagłówek `Server: nginx/1.29...`. Zakończ Ctrl+C.

**d) Odłączenie Poda etykietą:**
```bash
kubectl label pod <nazwa-poda> app=debug --overwrite
```
```bash
kubectl get pods --show-labels
```
Pod z `app=debug` dalej działa, a Deployment utworzył zamiennik, więc `app=web` znowu ma 5 Podów. Usuń
odłączony Pod: `kubectl delete pod <nazwa-poda>`.

Klaster zostaw na lekcję 2; usuniesz go komendą `kind delete cluster --name lab`.

## Sprawdź się

:::order{id=apply-przeplyw}
question: "Ułóż, co dzieje się po `kubectl apply -f deployment.yaml` dla nowego Deploymentu."
steps:
  - "API server weryfikuje obiekt i zapisuje go w etcd"
  - "Kontroler Deploymentów tworzy ReplicaSet"
  - "Kontroler ReplicaSetów tworzy obiekty Pod bez przypisanego węzła"
  - "Scheduler przypisuje każdy Pod do węzła"
  - "Kubelet na węźle uruchamia kontenery przez container runtime"
explanation: "Każdy krok to inny komponent reagujący na zmiany w API; żaden nie wywołuje bezpośrednio następnego."
:::

:::quiz_single{id=clusterip-z-zewnatrz}
question: "Service typu ClusterIP działa, ale `curl <CLUSTER-IP>` z Twojego laptopa nie odpowiada. Dlaczego?"
options:
  - {text: "Adres ClusterIP jest osiągalny tylko z wnętrza klastra", correct: true}
  - {text: "Service nie ma jeszcze żadnych Podów", correct: false, why: "To też możliwe, ale nawet z Podami adres ClusterIP nie jest widoczny spoza klastra."}
  - {text: "Trzeba użyć portu targetPort zamiast port", correct: false, why: "Port nie ma znaczenia; sam adres jest dostępny tylko w sieci klastra."}
explanation: "Do testów z laptopa służy `kubectl port-forward`, a do ruchu produkcyjnego z zewnątrz NodePort, LoadBalancer, Ingress albo Gateway."
:::

:::cloze{id=deployment-rs}
text: "Deployment nie tworzy Podów bezpośrednio. Tworzy obiekt {{c1::ReplicaSet}}, który utrzymuje zadaną liczbę Podów pasujących do {{c2::selektora}}."
accept:
  c1: ["ReplicaSet", "replicaset", "replica set"]
  c2: ["selektora", "selector", "selektor", "etykiet"]
explanation: "Przy zmianie szablonu Poda Deployment tworzy nowy ReplicaSet i przenosi repliki ze starego na nowy."
:::

:::flashcard{id=fiszka-architektura}
front: "Komponenty klastra Kubernetes i ich role"
back: "Control plane: kube-apiserver (jedyne wejście, weryfikacja), etcd (stan klastra), kube-scheduler (wybór węzła dla Poda), kube-controller-manager (pętle kontrolerów). Węzeł: kubelet (uruchamia Pody przez container runtime, sondy), kube-proxy (reguły dla Service, opcjonalny)."
:::

:::flashcard{id=fiszka-service}
front: "Po co Service, skoro Pody mają adresy IP?"
back: "Pody są ulotne: nowy Pod ma nową nazwę i IP. Service daje stały adres i nazwę DNS (`nazwa.namespace.svc.cluster.local`), wybiera Pody selektorem po etykietach i rozkłada między nie ruch. Typy: ClusterIP (domyślny, wewnątrz), NodePort, LoadBalancer."
:::
