"""Tests for the side motor pins. Run: uv run pytest -q tests/test_actuator.py"""
import pytest
from gpiozero import Motor
from gpiozero.pins.mock import MockFactory

from parts.motor import pins
from parts.motor.actuator import make_motor


def pin_states(pin_factory: MockFactory, in1: int, in2: int) -> tuple[float, float]:
    """Return the (IN1, IN2) pin states, each 0..1."""
    return pin_factory.pin(in1).state, pin_factory.pin(in2).state


@pytest.mark.parametrize("value, expected", [
    (0.5, (0.5, 0)),
    (-0.5, (0, 0.5)),
    (0, (0, 0)),
])
def test_value_drives_in1_in2(
    mock_pins: MockFactory, value: float, expected: tuple[float, float]
) -> None:
    """Forward PWMs IN1, backward PWMs IN2, 0 leaves both low (brake)."""
    motor: Motor = make_motor("left", False, 1000)
    motor.value = value
    assert pin_states(mock_pins, pins.LEFT_IN1, pins.LEFT_IN2) == pytest.approx(expected)


def test_right_side_uses_right_pins(mock_pins: MockFactory) -> None:
    """The right side drives the right driver's pins."""
    motor: Motor = make_motor("right", False, 1000)
    motor.value = 0.5
    assert pin_states(mock_pins, pins.RIGHT_IN1, pins.RIGHT_IN2) == pytest.approx((0.5, 0))


def test_inverted_side_swaps_pins(mock_pins: MockFactory) -> None:
    """An inverted side PWMs IN2 for forward, so the mirrored motor still drives forward."""
    motor: Motor = make_motor("left", True, 1000)
    motor.value = 0.5
    assert pin_states(mock_pins, pins.LEFT_IN1, pins.LEFT_IN2) == pytest.approx((0, 0.5))


def test_pwm_frequency_is_set() -> None:
    """Both direction pins use the given PWM frequency."""
    motor: Motor = make_motor("left", False, 2000)
    assert motor.forward_device.frequency == 2000
    assert motor.backward_device.frequency == 2000


def test_unknown_side_is_refused() -> None:
    """A side other than left/right raises an error."""
    with pytest.raises(ValueError, match="middle"):
        make_motor("middle", False, 1000)
