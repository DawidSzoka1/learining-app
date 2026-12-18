# Decyzje architektoniczne (ADR)

| Nr | Decyzja | Status |
|---|---|---|
| [0001](0001-modularny-monolit.md) | Modularny monolit zamiast mikroserwisów | przyjęty |
| [0002](0002-content-as-code.md) | Treść jako kod (Markdown + YAML w git) z walidatorem | przyjęty |
| [0003](0003-sandbox.md) | Dwupoziomowa izolacja: gVisor dla kodu, VM Incus dla labów | przyjęty |
| [0004](0004-pwa-offline-first.md) | PWA offline-first z logiem zdarzeń powtórek | przyjęty |
| [0005](0005-anki-eksport.md) | Anki tylko jako eksport | przyjęty |
| [0007](0007-lokalny-llm.md) | Lokalny LLM jako asystent oceny, nie jedyny sędzia | przyjęty |
| [0006](0006-django.md) | Django + DRF + Channels + Celery jako backend | odłożony, patrz 0009 |
| [0008](0008-dostep-vpn.md) | Dostęp tylko przez VPN, bez portów w internecie | odłożony, patrz 0009 |
| [0009](0009-statyczna-pwa-gist.md) | Statyczna PWA na GitHub Pages + synchronizacja przez prywatny Gist (0 zł) | przyjęty |

Format: Kontekst → Decyzja → Konsekwencje → Odrzucone alternatywy. Zmiana decyzji = nowy ADR, który
„zastępuje” stary (stary dostaje status `zastąpiony przez ADR-XXXX`).
