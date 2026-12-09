"""Tests for the drive motor pins. Run: uv run pytest -q tests/test_actuator.py"""
import pytest
from gpiozero import Motor
from gpiozero.pins.mock import MockFactory

from parts.motor.actuator import IN1, IN2, make_motor


def pin_states(pin_factory: MockFactory) -> tuple[float, float]:
    """Return the (IN1, IN2) pin states, each 0..1."""
    return pin_factory.pin(IN1).state, pin_factory.pin(IN2).state


@pytest.mark.parametrize("value, expected", [
    (0.5, (0.5, 0)),
    (-0.5, (0, 0.5)),
    (0, (0, 0)),
])
def test_value_drives_in1_in2(
    mock_pins: MockFactory, value: float, expected: tuple[float, float]
) -> None:
    """Forward PWMs IN1, backward PWMs IN2, 0 leaves both low."""
    motor: Motor = make_motor()
    motor.value = value
    assert pin_states(mock_pins) == pytest.approx(expected)
