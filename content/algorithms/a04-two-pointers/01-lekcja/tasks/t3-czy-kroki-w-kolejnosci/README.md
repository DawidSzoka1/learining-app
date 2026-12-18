# Kroki w logu

Masz listę `kroki` (np. etapy zamówienia) i listę `log` ze zdarzeniami w kolejności, w jakiej wystąpiły.
Sprawdź, czy wszystkie kroki pojawiają się w logu w tej samej kolejności. Między nimi mogą być inne
zdarzenia. Zwróć `True` albo `False`.
- kroki `["login", "pay"]`, log `["login", "view", "pay", "logout"]` → `True`
- kroki `["pay", "login"]`, ten sam log → `False`
- kroki `["view", "view"]`, ten sam log → `False`

Zasady: każde zdarzenie z logu może pokryć najwyżej jeden krok. Pusta lista kroków → `True`. Pusty log przy
niepustych krokach → `False`.

Wymagana złożoność: O(długość logu) czasu i O(1) dodatkowej pamięci.
