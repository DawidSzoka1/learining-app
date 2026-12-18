# 14. Darmowe źródła i jak z nich korzystać

Zasada: **nie piszemy od zera tego, co dobrze istnieje za darmo.** Własne lekcje i zadania (`devopsLearning/`,
później `content/`) to rdzeń po polsku. Zewnętrzne źródła dają strukturę (roadmap.sh), dużą liczbę zadań
(NeetCode, LeetCode) i realistyczne scenariusze (SadServers, Killercoda). Platforma importuje lub linkuje je
w modułach, a postęp w nich zaznaczasz w planie tygodniowym.

Wszystkie poniższe źródła są darmowe. Jeśli coś ma płatną wersję, korzystamy tylko z darmowej części.

## 14.1 Struktura nauki (co i w jakiej kolejności)

| Źródło | Adres | Do czego |
|---|---|---|
| **roadmap.sh: DevOps** | roadmap.sh/devops | główna mapa tematów; importowana do platformy (`learn roadmap sync`), liczy % pokrycia |
| roadmap.sh: Linux, Docker, Kubernetes, AWS, Python, Backend, System Design | roadmap.sh/linux itd. | szczegóły do lekcji; każda lekcja ma sekcję „Źródła” z tematami roadmapy |
| roadmap.sh: pytania z rozmów | roadmap.sh/questions | szybkie quizy (DevOps, Docker, Kubernetes, Linux) jako rozgrzewka |

## 14.2 Algorytmy i struktury danych

| Źródło | Adres | Do czego | Kiedy |
|---|---|---|---|
| **Własne lekcje 01–12 + powtórki A–C + trening** | `devopsLearning/algorytmy` | teoria po polsku + 106 zadań z testami | grudzień 2026 – czerwiec 2027 |
| **NeetCode 150** | neetcode.io/practice | główna lista zadań w 18 kategoriach; darmowe filmy z wyjaśnieniami; zadania zablokowane na LeetCode (Premium) są za darmo na neetcode.io | soboty od stycznia 2027, główna lista od lipca 2027 |
| **LeetCode** (darmowe konto) | leetcode.com | rozwiązywanie zadań z NeetCode, historia zgłoszeń, kalendarz aktywności | jak wyżej |
| **Grind 75** (Tech Interview Handbook) | techinterviewhandbook.org/grind75 | lista do powtórki na czas przed rozmowami | lipiec – grudzień 2028 |
| **LeetCode Weekly Contest** (darmowy) | leetcode.com/contest | zadania na czas, w stresie jak na rozmowie | raz w miesiącu od października 2027 |
| Tech Interview Handbook | techinterviewhandbook.org | jak rozmawiać przy kodowaniu, ściągi do wzorców | od lipca 2027 |

Zadanie z LeetCode liczy się do licznika, gdy rozwiązujesz je **samodzielnie**, w ≤ 25 min (easy) lub ≤ 40 min
(medium), i umiesz powiedzieć złożoność. Rozwiązanie po obejrzeniu filmu wraca do powtórki po 3 i 7 dniach.

## 14.3 Linux, sieć, DevOps

| Źródło | Adres | Do czego |
|---|---|---|
| **The Linux Command Line** (W. Shotts, darmowy PDF) | linuxcommand.org/tlcl.php | podręcznik do lekcji Linuxa i Basha |
| **Linux Journey** | linuxjourney.com | krótkie lekcje i quizy, uzupełnienie |
| **OverTheWire: Bandit** | overthewire.org/wargames/bandit | gra w terminalu: poziomy 0–20 przez pierwsze miesiące |
| **SadServers** | sadservers.com | darmowe scenariusze break-fix (zepsuty serwer do naprawy), dokładnie jak na rozmowach SRE |
| **Killercoda** | killercoda.com | Linux, Docker, Kubernetes (scenariusze pod CKA), Terraform w przeglądarce |
| **devops-exercises** (GitHub, bregman-arie) | github.com/bregman-arie/devops-exercises | tysiące pytań i ćwiczeń z rozmów DevOps: źródło fiszek |
| Beej's Guide to Network Programming | beej.us/guide/bgnet | sockety; do projektu „serwer HTTP na socketach” |
| **Pro Git** (darmowa książka) | git-scm.com/book | Git zaawansowany |
| Dokumentacja Dockera | docs.docker.com/get-started | Docker, Compose |
| **Kubernetes: oficjalne tutoriale** | kubernetes.io/docs/tutorials | podstawy K8s |
| Introduction to Kubernetes (LFS158, Linux Foundation) | training.linuxfoundation.org | darmowy kurs teorii K8s |
| **Terraform: tutoriale HashiCorp** | developer.hashicorp.com/terraform/tutorials | Terraform krok po kroku (działa z LocalStack) |
| Ansible: dokumentacja „Getting started” | docs.ansible.com | Ansible |
| **AWS Skill Builder** (darmowe kursy) | skillbuilder.aws | teoria AWS (Cloud Practitioner Essentials za darmo) |
| LocalStack: dokumentacja | docs.localstack.cloud | ćwiczenia AWS bez kosztów |
| Prometheus, Grafana, Loki: dokumentacja | prometheus.io/docs, grafana.com/docs | observability |
| Argo CD: dokumentacja | argo-cd.readthedocs.io | GitOps |

## 14.4 SRE i system design

| Źródło | Adres | Do czego |
|---|---|---|
| **Google SRE Book** i **SRE Workbook** | sre.google/books | SLO/SLI, error budget, incydenty, postmortemy, on-call |
| **system-design-primer** (GitHub, donnemartin) | github.com/donnemartin/system-design-primer | teoria + zadania z rozwiązaniami |
| ByteByteGo: darmowe filmy i newsletter | youtube.com/@ByteByteGo, blog.bytebytego.com | krótkie wyjaśnienia (cache, kolejki, CDN, sharding) |
| Hello Interview: darmowe przewodniki | hellointerview.com/learn/system-design | jak prowadzić rozmowę system design, przykładowe zadania |
| High Scalability (archiwum) | highscalability.com | opisy architektury prawdziwych firm |
| Blogi inżynierskie firm (Netflix, Cloudflare, Google Cloud) | netflixtechblog.com, blog.cloudflare.com | postmortemy i case studies do rozmów |

## 14.5 Python

| Źródło | Adres | Do czego |
|---|---|---|
| Oficjalny tutorial Pythona | docs.python.org/3/tutorial | podstawy, typy, moduły |
| **Exercism: ścieżka Python** (darmowa, z mentorami) | exercism.org/tracks/python | zadania z testami i opcjonalną recenzją kodu |
| Dokumentacja pytest, Typer, asyncio, boto3 | docs.pytest.org, typer.tiangolo.com, docs.python.org/3/library/asyncio.html, boto3.amazonaws.com | moduły Pythona dla DevOps |

## 14.6 Rozmowy behawioralne i aplikowanie

| Źródło | Adres | Do czego |
|---|---|---|
| Amazon Leadership Principles | amazon.jobs/content/en/our-workplace/leadership-principles | pytania behawioralne, bank historii STAR |
| Tech Interview Handbook: Behavioral | techinterviewhandbook.org/behavioral-interview | metoda STAR, przykładowe pytania |
| Strony kariery Big Tech (Google, Microsoft, Amazon, Meta, Nvidia, Snowflake, Revolut) | careers.* | terminy staży i programów graduate |
| Pramp (darmowe rozmowy próbne z innymi kandydatami) | pramp.com | rozmowy próbne z człowiekiem od 2028 |

## 14.7 Jak to trafia do platformy

- **roadmap.sh**: import struktury i pokrycia (patrz [04-format-tresci.md](04-format-tresci.md), sekcja 4.6).
- **NeetCode / LeetCode / Grind 75**: moduły algorytmów mają pole `external:` z listą zadań (nazwa, link,
  kategoria NeetCode). Zaliczenie zaznaczasz w platformie (link do zgłoszenia na LeetCode), a zadanie wchodzi do
  licznika i do powtórek po 3 i 7 dniach. Własne zadania z testami zostają w platformie.
- **SadServers, Killercoda, Bandit**: zadania typu `external_lab` z linkiem i krótkim postmortemem (oceniany rubryką).
- **devops-exercises, roadmap.sh/questions**: źródło pytań do quizów i fiszek; licencja repozytorium pozwala na
  prywatne użycie, nie publikujemy kopii.
- **SRE Book, system-design-primer**: rozdziały przypisane do lekcji jako lektura, a pytania do nich piszemy sami.
