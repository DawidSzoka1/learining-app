"""Testy ukryte: wszystkie możliwe progi dla małych n, liczba wywołań czy_zepsute dla miliona wydań."""
import random

from rozwiazanie import pierwszy_zepsuty


def test_male_n_wszystkie_progi():
    for n in range(0, 40):
        for prog in range(0, n + 1):  # prog == n: nic nie jest zepsute
            def czy_zepsute(i, n=n, prog=prog):
                assert 0 <= i < n, f"czy_zepsute({i}) poza zakresem 0..{n - 1}"
                return i >= prog

            assert pierwszy_zepsuty(n, czy_zepsute) == (prog if prog < n else -1), (n, prog)


def test_wydajnosc():
    rng = random.Random(64)
    n = 1_000_000
    for prog in [0, 1, n - 1, n, n // 2] + [rng.randrange(n) for _ in range(50)]:
        wywolania = []

        def czy_zepsute(i, prog=prog):
            assert 0 <= i < n, f"czy_zepsute({i}) poza zakresem"
            wywolania.append(i)
            return i >= prog

        assert pierwszy_zepsuty(n, czy_zepsute) == (prog if prog < n else -1), prog
        assert len(wywolania) <= 25, f"{len(wywolania)} wywołań czy_zepsute, dozwolone najwyżej 25"
