"""Tests for the side motor pins. Run: uv run pytest -q tests/test_actuator.py"""
import pytest
from gpiozero.pins.mock import MockFactory

from parts.motor import pins
from parts.motor.actuator import SideMotors, make_motor


def pin_states(pin_factory: MockFactory, in1: int, in2: int) -> tuple[float, float]:
    """Return the (IN1, IN2) pin states, each 0..1."""
    return pin_factory.pin(in1).state, pin_factory.pin(in2).state


@pytest.mark.parametrize("value, expected", [
    (0.5, (0.5, 0)),
    (-0.5, (0, 0.5)),
    (0, (0, 0)),
])
def test_value_drives_in1_in2_of_both_left_wheels(
    mock_pins: MockFactory, value: float, expected: tuple[float, float]
) -> None:
    """Forward PWMs IN1, backward PWMs IN2, 0 leaves both low (brake), on front and rear wheel."""
    motor: SideMotors = make_motor("left", False, 1000)
    motor.value = value
    assert pin_states(mock_pins, pins.FRONT_LEFT_IN1, pins.FRONT_LEFT_IN2) == pytest.approx(expected)
    assert pin_states(mock_pins, pins.REAR_LEFT_IN1, pins.REAR_LEFT_IN2) == pytest.approx(expected)


def test_right_side_uses_both_right_wheels(mock_pins: MockFactory) -> None:
    """The right side drives the front and rear right wheel, which have no PWM pin."""
    motor: SideMotors = make_motor("right", False, 1000)
    motor.value = 0.5
    assert pin_states(mock_pins, pins.FRONT_RIGHT_IN1, pins.FRONT_RIGHT_IN2) == pytest.approx((0.5, 0))
    assert pin_states(mock_pins, pins.REAR_RIGHT_IN1, pins.REAR_RIGHT_IN2) == pytest.approx((0.5, 0))


def test_inverted_side_swaps_pins(mock_pins: MockFactory) -> None:
    """An inverted side PWMs IN2 for forward, so the mirrored motor still drives forward."""
    motor: SideMotors = make_motor("left", True, 1000)
    motor.value = 0.5
    assert pin_states(mock_pins, pins.FRONT_LEFT_IN1, pins.FRONT_LEFT_IN2) == pytest.approx((0, 0.5))
    assert pin_states(mock_pins, pins.REAR_LEFT_IN1, pins.REAR_LEFT_IN2) == pytest.approx((0, 0.5))


def test_pwm_frequency_is_set() -> None:
    """Every wheel's direction pins use the given PWM frequency."""
    motor: SideMotors = make_motor("right", False, 2000)
    for wheel in motor.motors:
        assert wheel.forward_device.frequency == 2000
        assert wheel.backward_device.frequency == 2000


def test_close_frees_the_pins() -> None:
    """After close the same side can be made again (its pins are free)."""
    make_motor("left", False, 1000).close()
    make_motor("left", False, 1000).close()


def test_unknown_side_is_refused() -> None:
    """A side other than left/right raises an error."""
    with pytest.raises(ValueError, match="middle"):
        make_motor("middle", False, 1000)
