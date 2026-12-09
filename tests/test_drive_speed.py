"""Tests for the speed ramp. Run: uv run pytest -q tests/test_drive_speed.py"""
import pytest

from logic.drive import BACKWARD, FORWARD, speed


@pytest.mark.parametrize("held_time, expected", [(0, 0), (0.5, 0.4), (2, 0.8)])
def test_forward_ramp(held_time: float, expected: float) -> None:
    """Speed ramps from 0 to 80 % in 1 s, then stays there."""
    assert speed(FORWARD, held_time) == pytest.approx(expected)


def test_backward_is_negative() -> None:
    """Backward gives the same speed with a minus sign."""
    assert speed(BACKWARD, 0.5) == pytest.approx(-0.4)
