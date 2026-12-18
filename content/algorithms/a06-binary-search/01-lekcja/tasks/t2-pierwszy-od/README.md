# Logi od danej chwili

Masz posortowaną rosnąco listę znaczników czasu z logów. Ten sam znacznik może wystąpić wiele razy.
Zwróć indeks pierwszego wpisu, którego czas jest większy lub równy podanej chwili `t`. Jeśli takiego wpisu
nie ma, zwróć długość listy (czyli „wszystko było wcześniej”).
- `[10, 20, 20, 30]`, `t = 20` → `1`
- `[10, 20, 20, 30]`, `t = 25` → `3`
- `[10, 20, 20, 30]`, `t = 31` → `4`

Zasady: pusta lista → `0`. Przy powtórzeniach zwracasz pierwsze wystąpienie, nie dowolne.

Wymagana złożoność: O(log n) czasu, także gdy cała lista to ta sama wartość.
