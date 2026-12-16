"""Tests for the drive settings check. Run: uv run pytest -q tests/test_config.py"""
import pytest

from logic import config


def test_defaults_are_valid() -> None:
    """The shipped settings pass the check."""
    config.check_config()


def test_default_keys() -> None:
    """Default keys are W/S/A/D, Space and Q."""
    assert config.keys == {
        "forward": "w", "backward": "s", "left": "a", "right": "d", "estop": "space", "quit": "q",
    }


@pytest.mark.parametrize("name, value", [
    ("max_speed", 1.5),
    ("max_speed", -0.1),
    ("ramp_time", 0),
    ("ramp_time", -1),
    ("brake_time", 0.05),
    ("watchdog_time", 0),
    ("watchdog_time", -0.5),
])
def test_bad_value_is_refused(monkeypatch: pytest.MonkeyPatch, name: str, value: float) -> None:
    """An out-of-range setting stops the program with an error naming it."""
    monkeypatch.setattr(config, name, value)
    with pytest.raises(ValueError, match=name):
        config.check_config()


def test_same_key_twice_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    """Two roles on one key stop the program with an error naming that key."""
    monkeypatch.setitem(config.keys, "left", "W")
    with pytest.raises(ValueError, match="'w'"):
        config.check_config()


def test_default_controller_mapping() -> None:
    """Left stick drives (axis 1, up = forward) and steers (axis 0); button 1 estop, 7 quit."""
    assert config.controller_throttle_axis == 1
    assert config.controller_throttle_up_is_negative
    assert config.controller_steer_axis == 0
    assert not config.controller_steer_right_is_negative
    assert config.controller_deadzone == 0.15
    assert config.controller_curve_exponent == 2
    assert (config.controller_drive_axis, config.controller_brake_axis) == (5, 2)
    assert config.controller_buttons == {"estop": 1, "quit": 7}


@pytest.mark.parametrize("name, value", [
    ("controller_deadzone", 1),
    ("controller_deadzone", -0.1),
    ("controller_curve_exponent", 0),
    ("controller_trigger_rest", 1),
    ("controller_trigger_threshold", 1),
])
def test_bad_controller_value_is_refused(monkeypatch: pytest.MonkeyPatch, name: str, value: float) -> None:
    """A bad deadzone, curve or trigger setting stops the program with an error naming it."""
    monkeypatch.setattr(config, name, value)
    with pytest.raises(ValueError, match=name):
        config.check_config()


def test_same_button_twice_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    """Two roles on one controller button stop the program with an error naming that button."""
    monkeypatch.setitem(config.controller_buttons, "quit", 1)
    with pytest.raises(ValueError, match="button 1"):
        config.check_config()


def test_no_input_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    """Switching off both keyboard and controller stops the program at start."""
    monkeypatch.setattr(config, "use_keyboard", False)
    monkeypatch.setattr(config, "use_controller", False)
    with pytest.raises(ValueError, match="use_keyboard"):
        config.check_config()
