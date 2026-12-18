"""Rozwiązanie wzorcowe: Dobór maszyn."""


def dobor_maszyn(moce, cel):
    # Moce posortowane rosnąco; kolejna maszyna nie może być mniejsza od poprzedniej (indeks od `start`),
    # dzięki temu każdy zestaw powstaje raz i od razu jest rosnący. Gdy moc przekracza resztę, dalsze
    # (większe) moce też przekroczą, więc pętla się kończy (przycinanie).
    # Czas wykładniczy względem cel / min(moce), pamięć O(cel / min(moce)) poza wynikiem.
    moce = sorted(moce)
    wynik = []
    zestaw = []

    def idz(start, reszta):
        if reszta == 0:
            wynik.append(list(zestaw))
            return
        for i in range(start, len(moce)):
            if moce[i] > reszta:
                break
            zestaw.append(moce[i])
            idz(i, reszta - moce[i])   # i, a nie i + 1: ten sam typ można wziąć znowu
            zestaw.pop()

    idz(0, cel)
    return wynik
