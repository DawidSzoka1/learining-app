# Na ile sposobów wejść po schodach

Schody mają `n` stopni (`n >= 0`). Jednym ruchem możesz wejść o tyle stopni, ile wynosi jedna z liczb
z listy `kroki` (różne liczby dodatnie). Zwróć liczbę różnych sposobów wejścia dokładnie na stopień `n`.
Kolejność ruchów ma znaczenie: `1 + 2` i `2 + 1` to dwa różne sposoby. Dla `n = 0` jest jeden sposób
(nie robisz żadnego ruchu). Nie zmieniaj listy `kroki`.
- `ile_sposobow(4, [1, 2])` → `5` (1+1+1+1, 1+1+2, 1+2+1, 2+1+1, 2+2)
- `ile_sposobow(5, [2])` → `0` (krokami po 2 nie da się stanąć na stopniu 5)
- `ile_sposobow(4, [1, 3, 4])` → `4`

Wynik może być bardzo dużą liczbą, Python sobie z tym poradzi (nie licz reszty z dzielenia).

Docelowo O(n · k) dodawań, gdzie k to liczba dozwolonych kroków. Rekurencja bez zapamiętywania wyników
jest wykładnicza i nie zmieści się w limicie czasu. W testach `n` sięga 5000, więc rekurencja o głębokości n
przekroczy domyślny limit Pythona (1000 ramek): licz pętlą od najmniejszych stopni.
