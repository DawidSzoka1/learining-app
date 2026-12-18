# Lista bez końca

Przez błąd w kodzie ostatni węzeł listy mógł zostać podpięty z powrotem do któregoś wcześniejszego węzła.
Wtedy przejście `while wezel is not None` nigdy się nie kończy. Sprawdź, czy lista ma pętlę. Zwróć `True`
albo `False`.
- `[1, 2, 3]` → `False`
- `[1, 2, 3, 4]`, ostatni węzeł wskazuje z powrotem na węzeł `2` → `True`
- `[1]`, jedyny węzeł wskazuje sam na siebie → `True`

Zasady: pusta lista i jeden węzeł bez pętli → `False`. Wartości mogą się powtarzać, więc nie da się rozpoznać pętli po wartościach:
`[4, 4, 4]` bez pętli → `False`. Nie zmieniaj listy (nie przepinaj węzłów i nie dopisuj im pól).

Najpierw dowolna działająca wersja, potem cel: O(1) dodatkowej pamięci.
