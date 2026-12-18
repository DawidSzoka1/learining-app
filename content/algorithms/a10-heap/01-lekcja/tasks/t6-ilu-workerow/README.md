# Ilu workerów potrzeba

Masz listę zadań. Każde to krotka `(start, koniec)` z `start < koniec`. Worker robi jedno zadanie naraz.
Worker, który kończy zadanie w chwili `t`, może w tej samej chwili `t` zacząć następne. Zwróć najmniejszą
liczbę workerów, przy której każde zadanie rusza dokładnie o swoim czasie `start`. Lista nie jest
posortowana. Pusta lista → `0`.
- `[(0, 30), (5, 10), (15, 20)]` → `2`
- `[(1, 5), (5, 9)]` → `1`
- `[(1, 10), (2, 9), (3, 8)]` → `3`

Docelowo O(n log n) czasu.
