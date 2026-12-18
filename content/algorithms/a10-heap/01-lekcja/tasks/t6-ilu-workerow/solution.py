"""Rozwiązanie wzorcowe: Ilu workerów potrzeba."""


import heapq


def ilu_workerow(zadania):
    # Zadania według startu. W kopcu czasy zakończenia zajętych workerów. Jeśli najwcześniej kończący
    # worker jest już wolny, przejmuje zadanie; w przeciwnym razie potrzebny jest kolejny.
    # Czas O(n log n), pamięć O(n).
    konce = []
    for start, koniec in sorted(zadania):
        if konce and konce[0] <= start:
            heapq.heapreplace(konce, koniec)
        else:
            heapq.heappush(konce, koniec)
    return len(konce)
