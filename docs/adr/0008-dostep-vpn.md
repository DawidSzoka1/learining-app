# ADR-0008: Dostęp tylko przez VPN, żadnych portów w internecie

**Status:** przyjęty (17.12.2026: potwierdzona zgoda na darmowe konto Tailscale)

## Kontekst
Platforma wykonuje kod i uruchamia VM z rootem. Wystawienie jej do internetu byłoby poważnym ryzykiem.
Telefon potrzebuje jednak synchronizacji poza domem, a PWA wymaga HTTPS.

## Decyzja
- Caddy nasłuchuje tylko na `127.0.0.1` i interfejsach VPN.
- **Tailscale** (darmowy plan) jako domyślny VPN: `tailscale serve` daje HTTPS z certyfikatem dla `*.ts.net`,
  ACL ogranicza dostęp do jednego telefonu.
- **Bez Tailscale:** WireGuard na komputerze, lokalne CA (`mkcert`) zainstalowane na telefonie; tylko w LAN
  lub przez tunel. Platforma nie zależy od Tailscale.
- Logowanie hasłem (Argon2) + tokeny urządzeń (hash w bazie, odwoływalne, kod QR do parowania telefonu).

## Konsekwencje
- ✅ brak powierzchni ataku z internetu; brak potrzeby DDNS i przekierowania portów na routerze.
- ❌ synchronizacja poza domem wymaga włączonego komputera i aplikacji VPN na telefonie.
- ❌ Tailscale to zewnętrzna usługa (koordynacja), choć ruch idzie bezpośrednio między urządzeniami.

## Odrzucone
- **Otwarty port + Let's Encrypt + DDNS:** sprzeczne z wymaganiami bezpieczeństwa.
- **Cloudflare Tunnel:** wygodny (znasz go z KinderManage), ale wystawia usługę do internetu
  (nawet za Cloudflare Access) i uzależnia od zewnętrznej usługi.
