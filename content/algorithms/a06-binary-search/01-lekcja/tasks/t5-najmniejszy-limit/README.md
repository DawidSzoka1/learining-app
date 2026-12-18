# Limit tokenów na paczkę

Masz listę dokumentów do wysłania do modelu językowego. Dla każdego znasz liczbę tokenów. Dokumenty trzeba
podzielić na najwyżej `k` paczek. Każda paczka to **ciągły** fragment listy (kolejność dokumentów zostaje),
a dokumentu nie wolno dzielić. Rozmiar paczki to suma tokenów jej dokumentów. Zwróć najmniejszy możliwy
limit, czyli najmniejszą wartość, przy której da się tak podzielić dokumenty, żeby żadna paczka go nie
przekroczyła.
- `[7, 2, 5, 10, 8]`, `k = 2` → `18` (paczki `[7, 2, 5]` i `[10, 8]`)
- `[1, 2, 3, 4, 5]`, `k = 5` → `5`
- `[1, 2, 3, 4, 5]`, `k = 1` → `15`

Zasady: `k >= 1`. Liczby tokenów są dodatnie. Paczek może być mniej niż `k`, nie może być pustych.
Pusta lista dokumentów → `0`.

Docelowo O(n · log S) czasu, gdzie S to suma tokenów.
