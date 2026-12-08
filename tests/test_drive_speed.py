import pytest

from logic.drive import speed


@pytest.mark.parametrize("held, expected", [(0, 0), (0.5, 0.4), (2, 0.8)])
def test_forward_ramp(held, expected):
    assert speed(1, held) == pytest.approx(expected)


def test_backward_is_negative():
    assert speed(-1, 0.5) == pytest.approx(-0.4)
