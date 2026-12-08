import pytest

from parts.motor.actuator import IN1, IN2, make_motor


def pin_states(factory):
    return factory.pin(IN1).state, factory.pin(IN2).state


@pytest.mark.parametrize("value, expected", [
    (0.5, (0.5, 0)),
    (-0.5, (0, 0.5)),
    (0, (0, 0)),
])
def test_value_drives_in1_in2(mock_pins, value, expected):
    motor = make_motor()
    motor.value = value
    assert pin_states(mock_pins) == pytest.approx(expected)


def test_close_releases_pins(mock_pins):
    motor = make_motor()
    motor.close()
    assert motor.closed
    make_motor().close()  # pins free again -> no GPIOPinInUse
