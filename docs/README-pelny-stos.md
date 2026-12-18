# learn-platform

Prywatna platforma do nauki DevOps / SRE / algorytmów: lekcje, quizy, fiszki FSRS, zadania z kodem, laby,
plan na 24 miesiące. Działa na Twoim komputerze, a telefon używa jej jako aplikacji (PWA) także offline.
Projekt i decyzje: [docs/](docs/README.md).

## Hosting: 0 zł

- **Serwer:** Twój komputer (Docker Compose). Nic nie jest wystawione do internetu.
- **Telefon:** przez **Tailscale** (darmowy plan): `https://<komputer>.<tailnet>.ts.net`, z prawdziwym HTTPS.
  W Chrome na Androidzie: menu → „Dodaj do ekranu głównego”. Aplikacja instaluje się jak zwykła i działa offline;
  wyniki synchronizują się, gdy komputer jest włączony.
- To nie jest publiczna strona: bez Tailscale (albo bez bycia w domowej sieci) nikt jej nie otworzy.

## Wymagania na komputerze (etap 0)

1. **Docker Engine** (nie Docker Desktop: Desktop na Linuksie nie daje GPU kontenerom) + `docker compose`.
2. Do LLM (później): sterownik NVIDIA dla RTX 5080 i `nvidia-container-toolkit`.
3. **Tailscale** na komputerze i na telefonie (to samo konto).
4. Python 3.12 i `pipx` (do CLI `learn`), Node 20+ tylko jeśli rozwijasz frontend lokalnie.

`learn doctor` sprawdza te punkty i mówi, czego brakuje.

## Uruchomienie

```bash
cp .env.example .env          # potem uzupełnij hasła w .env
make up                       # buduje i uruchamia: caddy, api, worker, beat, postgres, redis
make logs                     # podgląd logów
```

Na komputerze: http://localhost:8080 . Dostęp z telefonu (jednorazowo):

```bash
sudo tailscale serve --bg 8080
```

Potem na telefonie otwórz adres `https://…ts.net`, który wypisze `tailscale serve status`.

Inne polecenia: `make down`, `make test`, `make lint`, `make shell` (Django shell), `make llm` (profil z Ollamą),
`make obs` (monitoring). CLI: `pipx install ./cli`, potem `learn doctor` i `learn status`.

## Stan

Etap 0 z [docs/09-roadmapa-budowy.md](docs/09-roadmapa-budowy.md): szkielet usług, endpoint `/api/v1/health`,
pusta PWA z ekranem stanu, CLI `learn doctor`. Kolejne etapy według planu.
