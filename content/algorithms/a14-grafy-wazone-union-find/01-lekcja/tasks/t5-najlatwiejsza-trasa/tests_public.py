"""Testy publiczne (te same, które widzisz w treści)."""


from rozwiazanie import *  # noqa: F403


def test_min_wysilek():
    assert min_wysilek([[1, 2, 2], [3, 8, 2], [5, 3, 5]]) == 2
    assert min_wysilek([[1, 2, 3], [3, 8, 4], [5, 3, 5]]) == 1
    assert min_wysilek([[7]]) == 0
    assert min_wysilek([[1, 10]]) == 9
    assert min_wysilek([[4], [4], [6]]) == 2
    # Kręta trasa dookoła jest lepsza niż krótka przez środek.
    assert min_wysilek([[1, 2, 1, 1, 1], [1, 2, 1, 2, 1], [1, 2, 1, 2, 1], [1, 2, 1, 2, 1], [1, 1, 1, 2, 1]]) == 0
    assert min_wysilek([[0, 5], [5, 0]]) == 5
