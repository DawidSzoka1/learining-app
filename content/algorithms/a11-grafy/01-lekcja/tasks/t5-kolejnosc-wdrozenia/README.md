# Kolejność wdrożenia

Dostajesz słownik `zaleznosci`: nazwa usługi → lista usług, które muszą być wdrożone przed nią. Każda usługa
występuje w słowniku jako klucz (usługa bez zależności ma pustą listę). Zwróć listę wszystkich usług
w kolejności, w której można je wdrażać: każda usługa dokładnie raz i dopiero po wszystkich swoich
zależnościach. Jeśli poprawnych kolejności jest kilka, zwróć dowolną z nich (test sprawdza poprawność,
a nie konkretną listę). Jeśli takiej kolejności nie ma, zwróć `[]`. Pusty słownik → `[]`.
- `{"api": ["db", "cache"], "db": [], "cache": ["db"], "web": ["api"]}` → `["db", "cache", "api", "web"]`
- `{"a": [], "b": []}` → `["a", "b"]` albo `["b", "a"]`
- `{"a": ["b"], "b": ["a"]}` → `[]`

Docelowo O(V + E) czasu.
