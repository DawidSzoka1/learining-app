# 10. Plan nauki na 24 miesiące (styczeń 2027 – grudzień 2028)

Plan łączy trzy rzeczy, które już istnieją: obecną kolejność tematów z `devopsLearning/postep.md`,
roadmapę do big techu (`materialy/roadmap-big-tech.md`) i wymagania tej platformy. Liczby w kolumnie
„Kamień milowy” są tymi, które platforma śledzi (prognoza 🟢/🟡/🔴).

Uczciwie: zatrudnienie w Big Tech na stanowisku DevOps/SRE w 2 lata od poziomu juniora jest ambitne.
Realna ścieżka to: pierwsza praca w IT (2027) → większa firma lub dobry staż (2027–2028) → rozmowy w Big Tech
(2028–2029). Plan celuje w **gotowość do rozmów Big Tech pod koniec 2028**, a platforma pokazuje, czy jesteś na kursie.

**Docelowe role** (odpowiedź z 17.12: „cokolwiek przybliża do dużej firmy”): główna ścieżka to
DevOps / SRE / Platform Engineer, a równolegle utrzymujesz profil **backend Python**, z którym już aplikujesz.
Dzięki temu każda praca po drodze (backend, DevOps, wsparcie, dane) przybliża do celu. Gotowość w platformie
liczona jest osobno dla ról: SRE, DevOps/Platform i Backend (Python). Algorytmy i system design są wspólne
dla wszystkich trzech, dlatego mają stałe miejsce w każdym tygodniu.

Tygodniowy rytm (bez zmian): Pn/Śr algorytmy, Wt lekcja DevOps, Czw Python (w 2028 także backend),
Pt praktyka/projekty/platforma, Sob powtórka + zadanie na czas, codziennie 5–15 min powtórek na telefonie.
Budowa platformy mieści się w piątkach (ok. 1/3 czasu) i **zaczyna się w maju 2027**, po lekcjach Linuxa,
sieci i początku Dockera.

**Szczegóły tydzień po tygodniu:** [12-cele-2027.md](12-cele-2027.md) i [13-cele-2028.md](13-cele-2028.md).
**Darmowe źródła** (roadmap.sh, NeetCode, LeetCode, SadServers, Killercoda, SRE Book, system-design-primer i inne):
[14-zrodla.md](14-zrodla.md). Cały NeetCode 150 jest rozpisany na konkretne tygodnie (każde zadanie raz).

## Rok 1 (2027): fundamenty i pierwsza praca

| Miesiąc | DevOps (lekcje) | Python | Algorytmy | Projekt / platforma | Kamień milowy (licznik) |
|---|---|---|---|---|---|
| XII 2026 | L3 systemd, logi | – | A01 + trening | – | 15 |
| 1 (I) | L4 pamięć, dysk, wydajność; L5 Bash | typowanie, dataclasses, pathlib | A02, A03 | „napisz sam”: mini-shell | 30 |
| 2 (II) 🎓 | L6 Bash 2, L7 grep/awk/sed | pytest | A04 | „napisz sam”: własny ps/top | 38 |
| 3 (III) | L8 jq/regex, L9 OSI/TCP, L10 IP/routing, L11 DNS | CLI (Typer), logging, konfiguracja | A05, A06, powtórka A | SadServers ×3 | **55**, Linux + Bash ✅ |
| 4 (IV) | L12 HTTP, L13 TLS, L14 SSH, L15 Nginx | httpx, subprocess | A07, A08 | „napisz sam”: serwer HTTP | 70 |
| 5 (V) | L16 LB/proxy, L17 firewall, L18 Git, L19–L20 Docker | asyncio wstęp, OOP, generatory | A09, A10, powtórka B | **platforma etap 0**, mini-kontener | 85 |
| 6 (VI) 🎓 | L21–L23 Docker, L24 GitHub Actions | packaging | A11 | **projekt 1 start** | **95**, 3 projekty „napisz sam”, sieć ✅ |
| 7 (VII) | L25 Actions 2, L26–L28 Kubernetes | Pydantic | A12, powtórka C, start NC | **projekt 1 ✅**, platforma etap 1 | 112 |
| 8 (VIII) | L29–L33 K8s: config, storage, sondy, Helm, troubleshooting | asyncio w praktyce | NC: okna, stos | **MVP platformy ✅**, projekt 2 start | 130 |
| 9 (IX) | L34–L35 Terraform, L36 Ansible, L37 AWS (LocalStack) | boto3 | NC: binary search, linked list | platforma etap 2; **aplikacje na staże 2028** | 145 |
| 10 (X) | L38 AWS 2, L39–L41 Prometheus/Grafana/Loki, L42 SLO | metryki w Pythonie | NC: linked list, drzewa; pierwszy contest | platforma etap 3 | 160 |
| 11 (XI) | L43 tracing, L44 sekrety, L45 security, L46 ArgoCD | współbieżność, GIL | NC: drzewa, trie | **projekt 2 ✅**, platforma etap 4 | 175 |
| 12 (XII) | L47 Kafka, L48 GitLab CI | „napisz sam”: kolejka z offsetami | NC: heap | powtórka roku | **185**, Docker + K8s ✅ |

## Rok 2 (2028): głębia SRE, system design, rozmowy

| Miesiąc | DevOps / SRE (lekcje) | Python / backend | Algorytmy | Projekt / przygotowanie | Kamień milowy (licznik) |
|---|---|---|---|---|---|
| 13 (I) 🎓 | L49 incydenty, L50 capacity planning | profilowanie | NC: heap, backtracking | platforma etap 4 ✅ | 195 |
| 14 (II) | L51–L53 system design: podstawy | PostgreSQL, Redis | NC: backtracking, grafy | platforma etap 5, **projekt 3 start** | 205 |
| 15 (III) | L54–L56 system design: dane, odporność | ORM, Celery | NC: grafy | **projekt 3 ✅** (platforma na k3s), projekt 4 start | 215 |
| 16 (IV) | L57 AWS sieć ⚠️, L58 IAM, L59 Terraform zaawansowany | API: paginacja, idempotencja | NC: grafy, zaawansowane grafy | projekt 4 | 225 |
| 17 (V) | L60 wydajność Linuksa, L61 troubleshooting sieci | profilowanie zapytań | NC: 1-D DP | **rozmowa próbna 1**, SadServers co tydzień | 237 |
| 18 (VI) 🎓 | L62 wzorce chmurowe, L63–L64 mesh i serverless | – | NC: 1-D DP, intervals | **projekt 4 ✅** | **245** |
| 19 (VII) | L65 error budget, chaos engineering | – | NC: intervals, greedy | bank STAR 10/10, **rozmowy próbne 2–3** | 257 |
| 20 (VIII) | L66–L68 Linux od środka | – | NC: 2-D DP | rozmowy próbne 2/mies. | 268 |
| 21 (IX) | L69 „co się dzieje, gdy wpiszesz URL” | – | NC: bit, math | **aplikacje: sezon jesienny** | 279, gotowość ≥ 70% |
| 22 (X) | słabe obszary ×2, NALSD | pytania o Pythona | **NC 150 ✅**, Grind 75 na czas | rozmowy próbne co tydzień | 288 |
| 23 (XI) | przygotowanie pod konkretne firmy | – | Grind 75 na czas | rozmowy prawdziwe + postmortemy | 296 |
| 24 (XII) | utrzymanie, retrospektywa | – | Grind 75 ✅ | plan na 2029 | **305**, gotowość ≥ 80% |

## Certyfikaty (opcjonalne, płatne, nie wymagane przez system)

| Certyfikat | Kiedy ma sens | Uwaga |
|---|---|---|
| CKA (Certified Kubernetes Administrator) | po miesiącu 8–12 | ok. 400 USD (bywają promocje); laby `k8s` w platformie przygotowują do formatu egzaminu |
| AWS Cloud Practitioner / Solutions Architect Associate | po miesiącu 16 | płatne; Practitioner bywa dostępny z voucherem w programach dla studentów |
| Terraform Associate | po miesiącu 15 | płatne |

W platformie certyfikat to opcjonalny kamień milowy (tabela `CERTIFICATE`), który nie wpływa na % gotowości.

## Projekty portfolio (kryteria w `content/projects/*/project.yaml`)

| Nr | Projekt | Kryteria ukończenia (skrót) |
|---|---|---|
| 1 | Pipeline CI/CD dla aplikacji Python | testy + pokrycie ≥ 80%, lint, build i skan obrazu (trivy), wdrożenie po merge, README z diagramem |
| 2 | Klaster K8s z monitoringiem (k3d) | Helm chart aplikacji, Ingress, HPA, Prometheus + Grafana + Loki, alert z runbookiem, 1 opisany incydent |
| 3 | **Ta platforma na Kubernetesie** (GitOps) | ArgoCD, SLO z dashboardem, backup i ćwiczony restore, postmortem z prawdziwej awarii |
| 4 | Infrastruktura w Terraformie | moduły, środowiska dev/prod, stan zdalny (MinIO/S3), `terraform plan` w CI, polityka tagów i sprzątanie |

Każdy projekt ma checklistę jakości: README z diagramem, pre-commit, brak sekretów (gitleaks), CI zielone,
licencja, krótki opis decyzji (mini-ADR).
