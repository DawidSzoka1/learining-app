# Synchronizacja telefonu z komputerem

Postęp z telefonu i z komputera można łączyć przez **prywatny GitHub Gist**. To darmowe i nie wymaga żadnego serwera ani włączonego komputera.

## Krok 1: token (raz)

1. Na github.com wejdź w **Settings → Developer settings → Personal access tokens → Tokens (classic)**.
2. **Generate new token (classic)**, nazwa np. `nauka`, zaznacz tylko uprawnienie **gist**, ustaw datę wygaśnięcia (np. 1 rok).
3. Skopiuj token. GitHub pokaże go tylko raz.

Token z samym uprawnieniem `gist` nie daje dostępu do Twoich repozytoriów.

## Krok 2: komputer

Najpierw zainstaluj narzędzie `learn` (raz). Opis jest w poradniku „Praktyka na komputerze”, w skrócie:

```bash
git clone https://github.com/DawidSzoka1/learining-app.git ~/learining-app
cd ~/learining-app
python3 -m pip install --user pipx && python3 -m pipx ensurepath
pipx install ./cli
```

Otwórz nowe okno terminala i uruchom:

```bash
learn sync setup
```

Wklej token, a ID gista zostaw puste. Narzędzie utworzy prywatny gist i wypisze jego ID. Token zapisuje się w `~/.learn/config.json` z prawami tylko dla Ciebie.

## Krok 3: telefon

W aplikacji: **Więcej → Ustawienia → Synchronizacja**. Wklej ten sam token i **ID gista z kroku 2**, zapisz.

## Jak to działa

- Telefon synchronizuje się sam przy otwarciu aplikacji i po odzyskaniu internetu.
- Na komputerze `learn sync` (zalecane po `submit`).
- Postęp to lista zdarzeń, które się sumują, więc nic się nie nadpisuje, nawet gdy uczysz się na obu urządzeniach bez internetu.

Gist jest prywatny (niewidoczny na profilu i w wyszukiwarce), ale każdy, kto zna jego adres, może go otworzyć. Nie ma w nim nic poza Twoimi wynikami nauki.
