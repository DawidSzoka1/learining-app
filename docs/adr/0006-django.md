# ADR-0006: Django + DRF + Channels + Celery jako backend

**Status:** przyjęty

## Kontekst
Backend musi szybko dać: modele i migracje, auth, panel do podglądu danych, REST, WebSockety, zadania w tle.
Budujesz go sam, po godzinach. Python jest też częścią programu nauki (od podstaw do zaawansowanego).

## Decyzja
Django 5 + DRF (REST, OpenAPI przez drf-spectacular), Channels (WebSockety), Celery + Redis (zadania),
PostgreSQL. Część asynchroniczna (klient Ollamy, terminal, rozmowa) pisana z `asyncio`, co pokrywa temat
asyncio z programu Pythona.

## Konsekwencje
- ✅ znasz ten stack z KinderManage, więc MVP zajmie tygodnie, nie miesiące.
- ✅ admin Django za darmo do podglądu prób, kart i logów.
- ❌ mniej nauki nowych frameworków. Rekompensata: FastAPI pojawia się w module Pythona jako ćwiczenie,
  a CLI i lab-agent to czysty Python z Typerem i asyncio.

## Odrzucone
- **FastAPI:** świetne API, ale auth, migracje (Alembic), admin i WebSockety z kolejką trzeba składać samemu.
- **Go:** wartościowy dla SRE, ale nauka języka i budowa platformy naraz opóźniłyby MVP o miesiące.
