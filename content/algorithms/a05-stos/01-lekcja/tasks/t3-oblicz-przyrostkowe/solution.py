"""Rozwiązanie wzorcowe: Wyrażenie z operatorem na końcu."""


def oblicz_przyrostkowe(tokeny):
    # Liczby kładziemy na stos. Operator zdejmuje dwie ostatnie (najpierw prawą!) i kładzie wynik.
    # Czas O(n), pamięć O(n).
    stos = []
    for token in tokeny:
        if token in ("+", "-", "*", "/"):
            prawa = stos.pop()
            lewa = stos.pop()
            if token == "+":
                stos.append(lewa + prawa)
            elif token == "-":
                stos.append(lewa - prawa)
            elif token == "*":
                stos.append(lewa * prawa)
            else:
                stos.append(int(lewa / prawa))  # obcięcie w stronę zera; // zaokrągla w dół
        else:
            stos.append(int(token))
    return stos[-1]
