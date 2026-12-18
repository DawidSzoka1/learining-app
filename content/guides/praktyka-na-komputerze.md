# Praktyka na komputerze

Zadania z kodem i projekty robisz na komputerze, w swoim edytorze. Narzędzie `learn` pobiera zadanie, uruchamia testy i zapisuje zaliczenie.

## Instalacja (raz)

Potrzebujesz Pythona 3.11 lub nowszego i Gita.

```bash
git clone https://github.com/DawidSzoka1/learining-app.git ~/learining-app
cd ~/learining-app
python3 -m pip install --user pipx && python3 -m pipx ensurepath
pipx install ./cli
```

Po instalacji otwórz nowe okno terminala. Jeśli `learn` dalej nie jest znajdowane, uruchom `pipx ensurepath` i otwórz terminal ponownie. Na Ubuntu/Debianie `pipx` zainstalujesz też przez `sudo apt install pipx`.

Jeśli uruchamiasz `learn` spoza folderu repo, ustaw raz w `~/.bashrc`:

```bash
export LEARN_REPO=~/learining-app
```

Po `git pull` (nowe zadania) nic nie trzeba reinstalować, bo treść jest czytana z repo. Gdy zmieni się kod w `cli/`, wykonaj `pipx install --force ./cli`.

## Codzienna praca

```bash
learn task list                 # lista zadań, ✓ = zaliczone
learn task get <id>             # tworzy ~/nauka/<id>/rozwiazanie.py i pokazuje treść
learn task test <id>            # testy jawne (szybkie, możesz puszczać często)
learn task submit <id>          # testy ukryte: losowe dane, czas i pamięć
learn task hint <id>            # kolejna podpowiedź (liczba użytych jest zapisywana)
learn task solution <id>        # wzorcowe rozwiązanie, dopiero po zaliczeniu
```

Id zadania skopiujesz z aplikacji na telefonie (przycisk przy zadaniu) albo z `learn task list`.

## Co sprawdza `submit`

- **Poprawność**: setki losowych przypadków porównanych z prostym, pewnym rozwiązaniem, plus przypadki brzegowe.
- **Czas**: duże dane z limitem czasu. Rozwiązanie o złej złożoności (np. O(n²) zamiast O(n)) nie mieści się w limicie, nawet jeśli wynik jest dobry.
- **Pamięć**: tam, gdzie zadanie wymaga O(1) dodatkowej pamięci, test mierzy szczyt zużycia pamięci (`tracemalloc`). Kopia listy czy pomocniczy słownik oblewają test.

Limity są ustawione z dużym zapasem dla dobrej złożoności, więc wolniejszy komputer nie powinien oblewać poprawnego rozwiązania. Jeśli tak się stanie, to błąd w zadaniu, nie w Twoim kodzie.

## Kiedy się zablokujesz

1. 20–30 minut samodzielnie, z kartką: przykład, przypadki brzegowe, pomysł na złożoność.
2. Potem `learn task hint`, po jednej podpowiedzi.
3. Jeśli dalej nic, `learn task solution --force`, przepisz rozwiązanie z pamięci następnego dnia. Zadanie wraca do powtórki za 3 i 7 dni.
